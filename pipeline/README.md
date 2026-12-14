# DDx Split video pipeline

Everything needed to build DDx Split reels in a fresh session (no media; clips come from Wikimedia, voice from ElevenLabs).

Setup: `pip install --break-system-packages skia-python pocketsphinx numpy pillow` and ffmpeg.
Work in this folder (fonts/ and icon_ddx_split.png are relative paths).

## Map reel (render_epN.py using mapkit.py)
1. `script_epN.py` (SECTIONS), voice = ElevenLabs Tyler `rPMkKgdwgIwqv4fXgR6N`, model `eleven_v4`, 1 take → `vo_epN.mp3`
2. `./prep_vo.sh N` (alignment; add unknown words to CUSTOM/NUM in align_vo.py)
3. No real clips: `./build_ep.sh N name final` · With clips: gaps script → `./build_base.sh N`, then mix clips in the Higgsfield sandbox at the clip times
4. ALWAYS `python3 qa_audio.py final.mp4 timing_epN_voice.json` → must print QA PASS before upload

## Name That Sound quiz reel (render_quiz.py, quiz_eps.py, gaps_quiz.py, quiz_captions.py)
Add an entry to quiz_eps.EPS → `python3 quiz_eps.py` → voice → `./prep_vo.sh N` → `cp timing_epN_voice.json timing_epN_raw.json; python3 gaps_quiz.py N`
→ wrapper render_epN.py / sfx_epN.py (see existing 53–59) → `./build_base.sh N` → mix the clip at 0.05 s and at the replay time → QA.

## Long video (render_L1.py, long1_timeline.py)

Hosting: stage files in this repo, sandbox curls raw.githubusercontent, Higgsfield media_upload + PUT + media_confirm.
Posting: TikTok + YouTube via Metricool (blogId 8806152, Asia/Riyadh); Instagram via Windsor create_video_post (account 17841472570199151) from one-shot scheduled tasks.
