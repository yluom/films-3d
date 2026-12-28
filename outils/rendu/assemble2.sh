#!/bin/bash
# assemble2.sh : joins the 1080p parts, each cut to its exact frames (source file start, from, to), with the sound
cd "${ARBRE:?dossier du clone de bloodshot}/target/hd"
s=("000_026 0 26" "026_052 26 52" "052_078 52 78" "000_110 78 110" "110_225 110 225" "225_330 225 330" "330_378 330 378" "378_455 378 426" "426_465 426 465" "455_528 465 498" "498_522 498 522" "522_547 522 547" "528_567 547 567" "567_588 567 588" "588_648 588 603" "603_625 603 625" "625_648 625 648" "648_672 648 672" "672_696 672 696" "696_746 696 746")
in=(); fc=""; l=""; i=0
for x in "${s[@]}"; do set -- $x; b=$(tr '\r' '\n' < p_$1.log | grep -oE '\[[0-9]+\.\.[0-9]+\)' | tail -1 | tr -dc '0-9.' | sed 's/\.\..*//'); in+=(-i p_$1.mp4); fc="$fc[$i:v]trim=start_frame=$(( $2-b )):end_frame=$(( $3-b )),setpts=PTS-STARTPTS[v$i];"; l="$l[v$i]"; i=$((i+1)); done
ffmpeg -v error -y "${in[@]}" -i son.wav -filter_complex "$fc${l}concat=n=$i:v=1[v]" -map "[v]" -map $i:a -r 30 -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac_at -b:a 256k -movflags +faststart final.mp4
ffprobe -v error -show_entries stream=codec_type,width,nb_frames,duration -of csv final.mp4; ls -la final.mp4 | awk '{print $5}'
