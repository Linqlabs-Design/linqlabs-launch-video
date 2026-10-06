#!/usr/bin/env bash
# render-gate.sh <mp4> <expected_frames> [--gs <out.jpg>] [--alpha]
#
# The check that would have caught 5 overnight how-to renders shipping black past `exit 0`
# (2026-09-21). Run this on every render, every motion format, before it is shown as done.
# An exit code of 0 from the renderer proves nothing on its own.
#
# Checks:
#   1. ffprobe frame count equals <expected_frames> exactly.
#   2. blackdetect=d=0.3:pix_th=0.10 prints nothing (no 0.3s+ black stretch anywhere).
#   3. --gs <out.jpg>: writes a 1-cell-per-second gridsheet for a human glance (optional).
#   4. --alpha: the file must carry an alpha channel and its corner pixels must not be pure
#      white (a keyed-white plate that should have been chroma/alpha). VP9 alpha needs
#      libvpx-vp9 to decode correctly; see the workspace memory note on the vp9 verification
#      trap before trusting a plain ffprobe read of an alpha-carrying VP9/WebM file.
#
# Exit 0 only if every requested check passes. Prints which check failed and why otherwise.

set -uo pipefail

MP4="${1:-}"
EXPECTED="${2:-}"
GS_OUT=""
ALPHA=0
shift 2 2>/dev/null || true
while [ $# -gt 0 ]; do
  case "$1" in
    --gs) GS_OUT="$2"; shift 2 ;;
    --alpha) ALPHA=1; shift ;;
    *) echo "render-gate: unknown arg $1" >&2; exit 2 ;;
  esac
done

if [ -z "$MP4" ] || [ -z "$EXPECTED" ]; then
  echo "usage: render-gate.sh <mp4> <expected_frames> [--gs <out.jpg>] [--alpha]" >&2
  exit 2
fi
if [ ! -f "$MP4" ]; then
  echo "FAIL frame-exists: $MP4 does not exist" >&2
  exit 1
fi

FAIL=0

# 1. Frame count
ACTUAL=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$MP4" 2>/dev/null | head -1 | tr -d ',\r\n')
if [ "$ACTUAL" != "$EXPECTED" ]; then
  echo "FAIL frame-count: got ${ACTUAL:-<none>}, expected $EXPECTED"
  FAIL=1
else
  echo "PASS frame-count: $ACTUAL/$EXPECTED"
fi

# 2. Black detect. Calibrated 2026-09-22: silent on the approved MB-414 render and on 11 of
# the 16 overnight FR clips; reports every one of the 5 that shipped black (416, 417, 423,
# 477, 479). d=0.3 (0.3s minimum run) keeps a single dropped frame from false-failing.
BLACK=$(ffmpeg -nostats -i "$MP4" -vf blackdetect=d=0.3:pix_th=0.10 -an -f null - 2>&1 | grep -o "black_start:[0-9.]*.*black_duration:[0-9.]*")
if [ -n "$BLACK" ]; then
  echo "FAIL blackdetect: $BLACK"
  FAIL=1
else
  echo "PASS blackdetect: no black stretch found"
fi

# 3. Optional gridsheet (1 cell/second, timecode label). Requested via --gs, so per the
# "exit 0 only if every requested check passes" contract above, a gridsheet that silently
# fails to materialize must fail the gate too, not just print a swallowed traceback. Fixed
# 2026-09-27: this block ran a PIL-dependent heredoc with no exit-code check at all, so on a
# machine without Pillow installed it printed a ModuleNotFoundError to stderr and the gate
# still reported PASS/PASS and exited 0; a session had to notice the traceback itself and
# build the gridsheet by hand with ffmpeg instead of the gate ever failing loud. Now it tries
# PIL first (numbered cells), and if that's unavailable, falls back to ffmpeg's own tile
# filter (no python dependency) before actually failing.
if [ -n "$GS_OUT" ]; then
  T=$(mktemp -d)
  # Cell size follows the film's aspect (a 16:9 film was squashed into 9:16 cells until 2026-09-30).
  read -r VW VH < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$MP4" 2>/dev/null | head -1 | tr ',' ' ')
  if [ -n "$VW" ] && [ -n "$VH" ] && [ "$VW" -gt "$VH" ]; then CELL="320:-2"; else CELL="150:267"; fi
  ffmpeg -v error -y -i "$MP4" -vf "fps=1,scale=$CELL" -q:v 3 "$T/f%04d.jpg" 2>/dev/null
  GS_ERR=$(python3 - "$T" "$GS_OUT" <<'PYEOF' 2>&1
import sys, os, glob
from PIL import Image, ImageDraw
t, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(t + "/f*.jpg"))
cols = 10
cw, ch = Image.open(fs[0]).size if fs else (150, 267)
rows = (len(fs) + cols - 1) // cols
im = Image.new("RGB", (cols * (cw + 4), rows * (ch + 4)), (30, 30, 30))
d = ImageDraw.Draw(im)
for i, f in enumerate(fs):
    x = (i % cols) * (cw + 4)
    y = (i // cols) * (ch + 4)
    im.paste(Image.open(f), (x, y))
    d.rectangle([x, y, x + cw * 0.4, y + 14], fill=(0, 0, 0))
    d.text((x + 2, y + 1), f"{i}s", fill=(255, 255, 0))
im.save(out, quality=80)
print(f"gridsheet: {out} ({len(fs)} cells)")
PYEOF
)
  GS_STATUS=$?
  if [ "$GS_STATUS" -eq 0 ]; then
    echo "PASS gridsheet: $GS_ERR"
  else
    N=$(ls "$T"/f*.jpg 2>/dev/null | wc -l | tr -d ' ')
    COLS=10
    ROWS=$(( (N + COLS - 1) / COLS ))
    if [ "$N" -gt 0 ] && ffmpeg -v error -y -i "$MP4" -vf "fps=1,scale=$CELL,tile=${COLS}x${ROWS}" -frames:v 1 -q:v 3 "$GS_OUT" 2>/dev/null && [ -f "$GS_OUT" ]; then
      echo "PASS gridsheet (ffmpeg fallback, no timecode labels; PIL unavailable): $GS_OUT ($N cells)"
    else
      echo "FAIL gridsheet: PIL heredoc failed ($GS_ERR) and ffmpeg tile fallback also failed"
      FAIL=1
    fi
  fi
  rm -rf "$T"
fi

# 4. Optional alpha check
# VP9/WebM alpha is stored as a side channel: ffprobe and ffmpeg's native decoder report
# yuv420p and drop it. Detect it via the alpha_mode tag and decode with libvpx-vp9 (2026-09-25 fix:
# the check used to fail every genuine VP9 alpha plate).
if [ "$ALPHA" = "1" ]; then
  PIXFMT=$(ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0 "$MP4" 2>/dev/null)
  AMODE=$(ffprobe -v error -select_streams v:0 -show_entries stream_tags=alpha_mode -of csv=p=0 "$MP4" 2>/dev/null | tr -d ',\r\n')
  DEC=""
  HAS_ALPHA=0
  case "$PIXFMT" in
    *a*) HAS_ALPHA=1 ;;  # yuva*, rgba, etc
  esac
  if [ "$HAS_ALPHA" = "0" ] && [ "$AMODE" = "1" ]; then HAS_ALPHA=1; DEC="-c:v libvpx-vp9"; fi
  if [ -z "$PIXFMT" ]; then
    echo "FAIL alpha: could not read pix_fmt"; FAIL=1
  elif [ "$HAS_ALPHA" = "0" ]; then
    echo "FAIL alpha: pix_fmt=$PIXFMT carries no alpha channel"; FAIL=1
  else
    # Corner check on RGBA: a keyed-white plate is opaque pure white at the corner. A real alpha
    # plate has a transparent corner (alpha 0) or a non-white one.
    CORNER=$(ffmpeg -v error $DEC -i "$MP4" -vf "format=rgba,crop=1:1:0:0" -frames:v 1 -f rawvideo - 2>/dev/null | xxd -p | head -c 8)
    if [ -z "$CORNER" ]; then
      echo "FAIL alpha: could not decode the corner pixel"
      FAIL=1
    elif [ "$CORNER" = "ffffffff" ]; then
      echo "FAIL alpha: top-left corner is opaque pure white, looks keyed from a white plate, not alpha/chroma"
      FAIL=1
    else
      echo "PASS alpha: pix_fmt=$PIXFMT alpha_mode=${AMODE:-none}, corner rgba=$CORNER (not opaque white)"
    fi
  fi
fi

exit $FAIL
