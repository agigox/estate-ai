#!/bin/sh
set -eu
cd "$(dirname "$0")"
ffmpeg -y -i estateai-rag-demo-raw.webm -filter_complex \
'[0:v]split=7[a][b][c][d][e][f][g];[a]trim=0:7,setpts=PTS-STARTPTS[v0];[b]trim=10:15,setpts=PTS-STARTPTS[v1];[c]trim=20:42,setpts=PTS-STARTPTS[v2];[d]trim=45:53,setpts=PTS-STARTPTS[v3];[e]trim=60:86,setpts=PTS-STARTPTS[v4];[f]trim=93:100,setpts=PTS-STARTPTS[v5];[g]trim=105:115,setpts=PTS-STARTPTS[v6];[v0][v1][v2][v3][v4][v5][v6]concat=n=7:v=1:a=0[out]' \
-map '[out]' -an -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -movflags +faststart estateai-rag-demo.mp4
