import numpy as np, wave
import render_ep4 as E
from sfx_full import whoosh, tick, pop, bell
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
add(pop(600), cue('01', 'PSGN'), 0.22); add(pop(600), cue('01', 'IgA nephropathy'), 0.22)
for sec, p in (('02', 'child'), ('02', 'sore throat'), ('02', 'a few weeks ago'), ('02', 'cola-colored urine'), ('02', 'puffy eyes'), ('02', 'high blood pressure'),
               ('03', 'young man'), ('03', 'red urine'), ('03', 'a day or two'), ('03', 'its happened before'), ('04', 'Low C3'), ('04', 'high ASO'),
               ('04', 'Normal C3'),
               ('06', '20-year-old'), ('06', 'one day after'), ('06', 'blood pressure is normal'), ('06', 'so is his C3')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
for sec, p in (('02', 'thats PSGN'), ('03', 'thats IgA nephropathy')): add(pop(420, 0.2), cue(sec, p), 0.4)
add(bell(880), cue('06', 'Which one'), 0.18); add(bell(1318.5), cue('06', 'Which one') + 0.11, 0.12)
add(bell(880, 2.0), E.T_END + 0.1, 0.12); add(bell(1318.5, 2.0), E.T_END + 0.21, 0.08)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep4.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
