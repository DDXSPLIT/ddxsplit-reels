import numpy as np, wave
import render_ep42 as E
from sfx_full import whoosh, tick, pop
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
for sec, p in (('02', 'barking'), ('02', 'parainfluenza'), ('02', 'steeple'), ('03', 'dry'), ('03', 'wet'), ('04', 'Coughing'), ('04', 'toxin'), ('04', 'vaccine')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
for sec, p in (('02', 'croup'), ('03', 'ACE'), ('03', 'bronchiectasis'), ('04', 'pertussis')): add(pop(600), cue(sec, p), 0.3)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep42.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
