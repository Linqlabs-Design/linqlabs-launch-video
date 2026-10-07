#!/bin/sh
# master_wip_4k.sh: the WIP film at native 4K (Alex, A106, 2026-10-07: "make the video 4K, it's not looking sharp enough").
# Picture: S1+S2 from code at 2x density (SCALE=2 seek_render, 3840x2160 FFV1) + S3/S3b from the AE copy
# ae/build/linqlabs-launch-4k.aep, comp MAIN_4K (MAIN at 200 % with collapsed vector precomps; aerender Lossless).
# Same edit as master_wip.sh: hold the last built frame 0.5 s, fade 1.0 s to PAPER. Sound: the 1080 master's mix (same
# timeline, -14.5 LUFS). H.264 High 5.1, CRF 14, yuv420p, BT.709, +faststart, AAC 320k 48 kHz.
set -eu
D=renders/master-4k; A=renders/master-2026-10-07/mix-master-vol80.wav   # Alex, A108: 20 % quieter (x0.8, -16.4 LUFS)
OUT=${1:-$HOME/Downloads/linqlabs-launch-film-wip-2026-10-07-4k.mp4}
HOLD=15; FADE=30
ffmpeg -v error -y -i $D/s1s2-code-4k.mkv -i $D/ae-s3-s3b-4k.mov -filter_complex \
 "[0:v]fps=30,format=gbrp,setsar=1[a];[1:v]fps=30,format=gbrp,setsar=1[b];[a][b]concat=n=2:v=1:a=0,tpad=stop_mode=clone:stop=$((HOLD+FADE)),fade=t=out:st=$(python3 -c "print((850+$HOLD)/30)"):d=1.0:color=0xFBFCFD[v]" \
 -map "[v]" -c:v ffv1 -level 3 -pix_fmt bgr0 $D/picture-4k.mkv
ffmpeg -v error -y -i $D/picture-4k.mkv -i $A -map 0:v -map 1:a -c:v libx264 -profile:v high -level 5.1 -preset slow -crf 14 \
 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf "scale=out_color_matrix=bt709:out_range=tv" \
 -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$OUT"
echo "$OUT"
