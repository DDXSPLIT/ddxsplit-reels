import numpy as np, wave
import render_ep27 as E
from sfx_full import whoosh, tick, pop
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
add(pop(420, 0.2), cue('01', 'the step most people skip'), 0.3)
for sec, p in (('02', '7.35'), ('02', '7.45'), ('02', 'acidosis,'), ('02', 'alkalosis.'), ('02', 'CO2 acts'), ('02', 'bicarb as'), ('02', 'Whichever one'),
               ('03', 'the anion gap'), ('03', 'A high gap'), ('03', 'lactate'), ('03', 'ketones'), ('03', 'aspirin'), ('03', 'A normal gap'),
               ('03', 'diarrhea'), ('03', 'chloride rises'), ('04', 'the one people skip'), ('04', 'If the real')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
add(pop(600), cue('04', 'Expected CO2'), 0.25); add(pop(420, 0.2), cue('04', 'a second disorder'), 0.35)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep27.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
