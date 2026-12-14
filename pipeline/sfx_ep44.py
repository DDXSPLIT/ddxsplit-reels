import numpy as np, wave
import render_ep44 as E
from sfx_full import whoosh, tick, pop
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
for w in E.WORDS12: add(tick(1400, 0.03), cue('01', w), 0.10)
for sec, p in (('02', 'One'), ('02', 'Two'), ('02', 'eight'), ('03', 'Three'), ('03', 'Four'), ('03', 'Six'), ('03', 'Eleven'), ('03', 'twelve'),
               ('04', 'Five'), ('04', 'Seven'), ('04', 'Nine'), ('04', 'ten')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
for sec, p in (('01', 'sensory'), ('01', 'motor'), ('01', 'both'), ('05', 'Thats the map')): add(pop(600), cue(sec, p), 0.3)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep44.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
