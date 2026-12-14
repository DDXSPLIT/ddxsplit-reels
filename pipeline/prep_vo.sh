#!/bin/bash
# align + fit only: ./prep_vo.sh N
set -e; N=$1
ffmpeg -y -loglevel error -i vo_ep$N.mp3 -ar 16000 -ac 1 -f s16le vo16_ep$N.raw
SCRIPT=${SCRIPT:-script_ep$N} RAW=vo16_ep$N.raw ALIGN_OUT=vo_align_ep$N.json python3 align_vo.py > align_ep$N.log
ffmpeg -loglevel info -i vo_ep$N.mp3 -af silencedetect=n=-38dB:d=0.12 -f null - 2>&1 | python3 -c "import sys,re;s=None
for l in sys.stdin:
  m=re.search(r'silence_start: ([\d.]+)',l)
  if m: s=float(m.group(1))
  m=re.search(r'silence_end: ([\d.]+)',l)
  if m and s is not None: print(s, m.group(1)); s=None" > vo_sil_ep$N.txt
VO=vo_ep$N.mp3 ALIGN_OUT=vo_align_ep$N.json SIL=vo_sil_ep$N.txt PRE=vo_pre_ep$N.wav TIGHT=vo_tight_ep$N.wav TIMING_OUT=timing_ep${N}_voice.json python3 fit_vo.py | tail -1
