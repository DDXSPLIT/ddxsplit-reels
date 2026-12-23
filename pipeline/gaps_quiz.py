"""Quiz reel timeline: real clip first (hook), voice sec 01, clip replay, voice sec 02 (hint), 2 s countdown pause, voice sec 03+04.
Usage: python3 gaps_quiz.py N   (reads timing_epN_raw.json + vo_tight_epN.wav, writes timing_epN_voice.json + vo_shift_epN.wav)"""
import sys, json, wave, numpy as np
import quiz_eps as Q
N = int(sys.argv[1]); E = Q.EPS[N]
CLIPD = {'pert': 3.8, 'brady': 4.5}.get(E['clip'], 3.5)
HOOK, REPLAY, PAUSE = CLIPD + 0.35, CLIPD + 0.45, 2.2
D = json.load(open(f'timing_ep{N}_raw.json'))
with wave.open(f'vo_tight_ep{N}.wav') as r: SR = r.getframerate(); x = np.frombuffer(r.readframes(r.getnframes()), np.int16)
W = D['words']
end01 = max(w['t1'] for w in W if w['sec'] == '01'); st02 = min(w['t0'] for w in W if w['sec'] == '02')
end02 = max(w['t1'] for w in W if w['sec'] == '02'); st03 = min(w['t0'] for w in W if w['sec'] == '03')
cut1 = (end01 + st02) / 2; cut2 = (end02 + st03) / 2
def shift(t): return t + HOOK + (REPLAY if t >= cut1 else 0) + (PAUSE if t >= cut2 else 0)
out = dict(D)
out['words'] = [dict(w, t0=round(shift(w['t0']), 3), t1=round(shift(w['t1']), 3)) for w in W]
out['secs'] = [dict(s, t0=round(shift(s['t0']), 3), t1=round(shift(s['t1']), 3)) for s in D['secs']] if 'secs' in D else D.get('secs')
out['clips'] = [{'k': 'hook', 't0': 0.05, 'd': CLIPD}, {'k': E['clip'], 't0': round(cut1 + HOOK + 0.2, 3), 'd': CLIPD}]
out['pause'] = {'t0': round(cut2 + HOOK + REPLAY, 3), 'd': PAUSE}
json.dump(out, open(f'timing_ep{N}_voice.json', 'w'))
z = lambda d: np.zeros(int(d * SR), np.int16)
y = np.concatenate([z(HOOK), x[:int(cut1 * SR)], z(REPLAY), x[int(cut1 * SR):int(cut2 * SR)], z(PAUSE), x[int(cut2 * SR):]])
with wave.open(f'vo_shift_ep{N}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
print(N, 'clips', out['clips'], 'pause', out['pause'], 'total', round(len(y) / SR, 2))
