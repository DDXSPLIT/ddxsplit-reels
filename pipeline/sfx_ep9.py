import numpy as np, wave
import render_ep9 as E
from sfx_full import whoosh, tick, pop, bell
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
add(pop(420, 0.2), cue('01', 'Stay to the end'), 0.35)
for sec, p in (('02', 'old paint'), ('02', 'pipes'), ('02', 'batteries'), ('02', 'Kids'), ('02', 'Adults'), ('03', 'basophilic stippling'),
               ('03', 'Lead blocks heme synthesis'), ('03', 'build up'), ('04', 'lead lines'), ('04', 'encephalopathy'), ('04', 'abdominal colic'), ('04', 'drops')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
add(bell(880), cue('04', 'Treatments in the caption'), 0.2); add(bell(1318.5), cue('04', 'Treatments in the caption') + 0.11, 0.14)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep9.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
