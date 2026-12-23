"""Mix real Commons clips into a quiz base reel.
Usage: python3 mix_clips.py base.mp4 timing.json clipkey segdir out.mp4
'hook' clips use the episode's own clip. Each clip is level-matched to -16 dB RMS with short fades; a limiter keeps peaks under -1 dBFS."""
import sys, json, subprocess, numpy as np
def rms_db(p, d):
    x = np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-t',str(d),'-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32)
    return 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
base, tj, key, segdir, out = sys.argv[1:6]
T = json.load(open(tj)); ins = []; fl = []
for i, c in enumerate(T['clips']):
    k = key if c['k'] == 'hook' else c['k']
    ins += ['-i', f'{segdir}/seg_{k}.wav']; d = c['d']; ms = int(c['t0'] * 1000); g = -16.0 - rms_db(f'{segdir}/seg_{k}.wav', d)
    fl.append(f"[{i+1}:a]atrim=0:{d},volume={g:.2f}dB,afade=t=in:d=0.04,afade=t=out:st={d-0.15}:d=0.15,aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[c{i}]")
n = len(T['clips'])
fl.append('[0:a]' + ''.join(f'[c{i}]' for i in range(n)) + f'amix=inputs={n+1}:duration=first:normalize=0,alimiter=limit=0.7:level=false,volume=-1dB[a]')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', base, *ins, '-filter_complex', ';'.join(fl), '-map', '0:v', '-map', '[a]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', out], check=True)
print('mixed', out)
