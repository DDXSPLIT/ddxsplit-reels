"""ep45: 2.4 s of whooping cough before Tyler; croup bark plays in a gap after 'croup.'; the whoop replays after 'air.'"""
import json, wave, numpy as np
OFF = 2.6
D = json.load(open('timing_ep45_raw.json')); ws = D['words']
def cut_after(w, sec):
    i = [j for j, x in enumerate(ws) if x['w'] == w and x['sec'] == sec][0]
    return (ws[i]['t1'] + ws[i + 1]['t0']) / 2
INS = [(cut_after('carotids.', '02'), 'as', 2.2), (cut_after('holosystolic.', '02'), 'vsd', 2.2), (cut_after('prolapse.', '02'), 'mvp', 2.2), (cut_after('murmur.', '04'), 'still', 2.6)]   # (raw time, clip, clip length)
G = [d + 0.25 for _, _, d in INS]
def shift(t): return t + OFF + sum(g for (T, _, _), g in zip(INS, G) if t >= T)
for w in ws: w['t0'], w['t1'] = shift(w['t0']), shift(w['t1'])
for s in D['secs']: s['t0'], s['t1'] = shift(s['t0']), shift(s['t1'] - 1e-6) + 1e-6
clips = [{'k': 'hook', 't0': 0.0, 'd': 2.2}]
for i, (T, k, d) in enumerate(INS): clips.append({'k': k, 't0': round(T + OFF + sum(G[:i]) + 0.1, 3), 'd': d})
D['clips'] = clips
json.dump(D, open('timing_ep45_voice.json', 'w'), indent=1)
with wave.open('vo_tight_ep45.wav') as r: sr = r.getframerate(); x = np.frombuffer(r.readframes(r.getnframes()), np.int16)
parts = [np.zeros(int(OFF * sr), np.int16)]; last = 0
for (T, _, _), g in zip(INS, G):
    i = int(T * sr); parts += [x[last:i], np.zeros(int(g * sr), np.int16)]; last = i
parts.append(x[last:]); y = np.concatenate(parts)
with wave.open('vo_shift_ep45.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())
print('clips', clips); print('secs', [(s['sec'], round(s['t0'], 2), round(s['t1'], 2)) for s in D['secs']]); print('audio', round(len(y) / sr, 2))
