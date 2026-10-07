#!/bin/sh
# master_wip.sh: the WIP film master (card B, 2026-10-07, Alex's A104 via his ORCH). Joins the lossless code render
# (S1+S2, f0-f414) and the lossless AE render (S3+S3b, f415-f849), holds the last built frame 0.5 s and fades to PAPER
# (#FBFCFD) over 1.0 s (no new content, no black at the end), mixes the full sound (mix_preview.py, SFX only, no music
# chosen yet), loudness to about -14 LUFS under -1 dBTP (gain + oversampled limiter, see below), H.264 High CRF 14 yuv420p +faststart, AAC 320k 48 kHz.
set -eu
D=renders/master-2026-10-07; OUT=${1:-$HOME/Downloads/linqlabs-launch-film-wip-2026-10-07.mp4}
HOLD=15; FADE=30; N=$((850 + HOLD + FADE)); SEC=$(python3 -c "print($N/30)")
ffmpeg -v error -y -i $D/s1s2-code.mkv -i $D/ae-s3-s3b.mov -filter_complex \
 "[0:v]fps=30,format=gbrp,setsar=1[a];[1:v]fps=30,format=gbrp,setsar=1[b];[a][b]concat=n=2:v=1:a=0,tpad=stop_mode=clone:stop=$((HOLD+FADE)),fade=t=out:st=$(python3 -c "print((850+$HOLD)/30)"):d=1.0:color=0xFBFCFD[v]" \
 -map "[v]" -c:v ffv1 -level 3 -pix_fmt bgr0 $D/picture.mkv
# sound: the mix to 28.333 s, padded to the film length, faded with the picture, then two-pass loudnorm
ffmpeg -v error -y -i $D/mix-full.wav -af "apad=whole_dur=$SEC,afade=t=out:st=$(python3 -c "print((850+$HOLD)/30)"):d=1.0" -ar 48000 $D/mix-padded.wav
# loudness: two-pass loudnorm landed at -15.6 LUFS (transient SFX, the TP ceiling held the linear gain back), so: gain
# into a 4x-oversampled limiter at -2.0 dBFS (AAC overshoots about 0.6 dB). Measured on the MP4: -14.5 LUFS, -1.2 dBTP.
ffmpeg -v error -y -i $D/mix-padded.wav -af "volume=14.6dB,aresample=192000,alimiter=limit=0.79:attack=1:release=60:level=false,aresample=48000" -ar 48000 $D/mix-master.wav
ffmpeg -v error -y -i $D/picture.mkv -i $D/mix-master.wav -map 0:v -map 1:a -c:v libx264 -profile:v high -preset slow -crf 14 \
 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf "scale=out_color_matrix=bt709:out_range=tv" \
 -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$OUT"
echo "$OUT ($N frames)"
