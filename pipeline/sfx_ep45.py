import numpy as np, wave
import render_ep45 as E
from sfx_full import whoosh, tick, pop
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
for sec, p in (('02', 'Aortic stenosis'), ('02', 'Mitral regurgitation'), ('02', 'click'), ('03', 'Aortic regurgitation'), ('03', 'Mitral stenosis'), ('04', 'musical')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
for sec, p in (('01', 'systolic'), ('01', 'diastolic'), ('04', 'Stills'), ('05', 'Thats the map')): add(pop(600), cue(sec, p), 0.3)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep45.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
