"""Audio QA for a finished reel. Usage: python3 qa_audio.py final.mp4 timing.json
Fails (exit 1) if: audio/video lengths differ, any spoken word is silent in the mix,
or the last word isn't audible. Run on EVERY final before uploading."""
import sys, json, subprocess, numpy as np
mp4, tj = sys.argv[1], sys.argv[2]
def dur(kind):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', kind, '-show_entries', 'stream=duration', '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout.split()
    return float(o[0]) if o else 0.0
dv, da = dur('v:0'), dur('a:0'); bad = []
if abs(dv - da) > 0.15: bad.append(f'audio {da:.2f}s vs video {dv:.2f}s')
SR = 16000
x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', mp4, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
def db(a, b):
    s = x[int(a * SR):int(b * SR)]
    return -120 if len(s) == 0 else 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)
W = json.load(open(tj))['words']
quiet = [(w['w'], round(w['t0'], 2)) for w in W if w['t1'] - w['t0'] > 0.08 and db(w['t0'], w['t1']) < -42]
if quiet: bad.append(f'{len(quiet)} silent words, e.g. {quiet[:5]}')
last = W[-1]
if last['t1'] > da - 0.05: bad.append(f'last word ends {last["t1"]:.2f}s but audio ends {da:.2f}s')
print(f'video {dv:.2f}s audio {da:.2f}s last word {last["w"]} @ {last["t1"]:.2f}s ({db(last["t0"], last["t1"]):.1f} dB)')
if bad: print('QA FAIL:', *bad, sep='\n  '); sys.exit(1)
print('QA PASS')
