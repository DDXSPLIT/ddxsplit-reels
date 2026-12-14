import numpy as np, wave
import render_ep2 as E
from sfx_full import whoosh, tick, pop, bell
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
for w in ('SIADH', 'DI', 'primary'): add(pop(600), cue('01', w), 0.22)
for sec, p in (('02', 'smoker'), ('02', 'SSRI'), ('02', 'head injury'), ('02', 'sodium is low'), ('03', 'lithium'), ('03', 'high calcium'),
               ('03', 'pituitary surgery'), ('03', 'litres'), ('04', 'psychiatric history'), ('04', 'schizophrenia'), ('04', 'cant stop'), ('05', 'water deprivation test'),
               ('05', 'concentrates'), ('05', 'stays dilute'), ('05', 'give desmopressin'), ('05', 'its central'), ('05', 'nephrogenic'),
               ('06', 'lithium'), ('06', 'five litres'), ('06', 'after water deprivation'), ('06', 'after desmopressin')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
for sec, p in (('02', 'thats SIADH'), ('03', 'thats DI'), ('04', 'Thats primary polydipsia')): add(pop(420, 0.2), cue(sec, p), 0.4)
add(bell(880), cue('06', 'Which one'), 0.18); add(bell(1318.5), cue('06', 'Which one') + 0.11, 0.12)
add(bell(880, 2.0), E.T_END + 0.1, 0.12); add(bell(1318.5, 2.0), E.T_END + 0.21, 0.08)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep2.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
