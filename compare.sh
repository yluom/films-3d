set -eu
i=$1
ffmpeg -v error -y -i "../film_v3-joueur-personnalise/draft/f$i.png" -i "portrait/f$i.png" -filter_complex "[0:v]scale=736:414[a];[1:v]scale=234:414[b];[a][b]hstack" -frames:v 1 -q:v 2 "compare-$i.jpg"
