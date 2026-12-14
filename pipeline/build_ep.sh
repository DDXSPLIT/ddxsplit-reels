#!/bin/bash
# Usage: ./build_ep.sh N topic [preview]
#   final:   needs vo_epN.mp3. Aligns, fits, renders, adds sfx, mixes -> ddxsplit_epN_<topic>_final.mp4
#   preview: renders with the estimated timing in timing_epN.json, sfx only -> epN_preview.mp4
set -e
N=$1; TOPIC=$2; MODE=${3:-final}
P=$(nproc)
if [ "$MODE" = final ]; then
  [ -f timing_ep${N}_voice.json ] && [ "$SKIP_ALIGN" = 1 ] ||   ffmpeg -y -loglevel error -i vo_ep$N.mp3 -ar 16000 -ac 1 -f s16le vo16_ep$N.raw
  SCRIPT=script_ep$N RAW=vo16_ep$N.raw ALIGN_OUT=vo_align_ep$N.json python3 align_vo.py > /dev/null
  ffmpeg -loglevel info -i vo_ep$N.mp3 -af silencedetect=n=-38dB:d=0.12 -f null - 2>&1 \
    | python3 -c "import sys,re;s=None
for l in sys.stdin:
  m=re.search(r'silence_start: ([\d.]+)',l)
  if m: s=float(m.group(1))
  m=re.search(r'silence_end: ([\d.]+)',l)
  if m and s is not None: print(s, m.group(1)); s=None" > vo_sil_ep$N.txt
  VO=vo_ep$N.mp3 ALIGN_OUT=vo_align_ep$N.json SIL=vo_sil_ep$N.txt PRE=vo_pre_ep$N.wav TIGHT=vo_tight_ep$N.wav TIMING_OUT=timing_ep${N}_voice.json python3 fit_vo.py
  export EP${N}_TIMING=timing_ep${N}_voice.json
fi
python3 render_ep$N.py x
for k in $(seq 0 $((P-1))); do python3 render_ep$N.py part $k $P & done; wait
ls e${N}_part*.mp4 | sort -V | sed "s/^/file '/;s/$/'/" > parts_ep$N.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i parts_ep$N.txt -c copy video_ep$N.mp4
python3 sfx_ep$N.py
if [ "$MODE" = final ]; then
  OUT=ddxsplit_ep${N}_${TOPIC}_final.mp4
  ffmpeg -y -loglevel error -i video_ep$N.mp4 -i vo_tight_ep$N.wav -i sfx_ep$N.wav -filter_complex \
    "[1:a]aformat=channel_layouts=mono,apad[v];[2:a]volume=0.55[s];[v][s]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aformat=channel_layouts=stereo[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 44100 -shortest $OUT
else
  OUT=ep${N}_preview.mp4
  ffmpeg -y -loglevel error -i video_ep$N.mp4 -i sfx_ep$N.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest $OUT
fi
rm -f e${N}_part*.mp4 parts_ep$N.txt
echo "wrote $OUT"
