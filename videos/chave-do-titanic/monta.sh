#!/bin/bash
# Junta os blocos com o som: bash monta.sh <pasta dos blocos> <mix.wav> <saida.mp4>
set -e; d=$(realpath "$1"); ls "$d"/b_*.mp4 | sed "s/.*/file '&'/" > "$d/lista.txt"
# volume final em -14 LUFS (padrão de Reels e Shorts), com limitador em -2 dB medido a 192 kHz
g=$(ffmpeg -hide_banner -nostats -i "$2" -af ebur128=framelog=quiet -f null - 2>&1 | awk '/^ +I:/ {print -14 - $2 + 0.3}')
ffmpeg -v error -y -f concat -safe 0 -i "$d/lista.txt" -i "$2" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 -maxrate 28M -bufsize 40M -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 60 -af "volume=${g}dB,aresample=192000,alimiter=limit=0.79:level=false:attack=3:release=80,aresample=48000" -c:a aac -b:a 256k -movflags +faststart -shortest "$3"
ffprobe -v error -show_entries format=duration,size,bit_rate:stream=codec_name,width,height,r_frame_rate,nb_frames -of default=nw=1 "$3"
