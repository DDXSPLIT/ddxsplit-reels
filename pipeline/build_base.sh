#!/bin/bash
# For reels with inserted real-sound clips: render + sfx + voice (vo_shift) -> epN_base.mp4 (clips are mixed in later)
set -e; N=$1; P=$(nproc)
python3 render_ep$N.py x
for k in $(seq 0 $((P-1))); do python3 render_ep$N.py part $k $P & done; wait
ls e${N}_part*.mp4 | sort -V | sed "s/^/file '/;s/$/'/" > parts_ep$N.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i parts_ep$N.txt -c copy video_ep$N.mp4
python3 sfx_ep$N.py
ffmpeg -y -loglevel error -i video_ep$N.mp4 -i vo_shift_ep$N.wav -i sfx_ep$N.wav -filter_complex \
  "[1:a]aformat=channel_layouts=mono,apad[v];[2:a]volume=0.55[s];[v][s]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aformat=channel_layouts=stereo[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 44100 -shortest ep${N}_base.mp4
rm -f e${N}_part*.mp4 parts_ep$N.txt
python3 qa_audio.py ep${N}_base.mp4 timing_ep${N}_voice.json
