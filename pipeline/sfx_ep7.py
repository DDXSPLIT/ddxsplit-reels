import numpy as np, wave
import render_ep7 as E
from sfx_full import whoosh, tick, pop, bell
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
for i in range(5): add(pop(560 + i * 40), cue('01', 'TAILS') + 0.15 * i, 0.18)
add(pop(420, 0.2), cue('01', 'how each one is diagnosed'), 0.35)
for sec, p in (('02', 'normal iron studies'), ('02', 'normal RDW'), ('02', 'target cells'), ('02', 'Electrophoresis confirms it'), ('02', 'raised HbA2'),
               ('03', 'inflammation'), ('03', 'Hepcidin locks iron away'), ('03', 'ferritin is high'), ('03', 'TIBC is low'),
               ('04', 'ferritin is low'), ('04', 'TIBC is high'), ('04', 'so is the RDW'), ('04', 'older adult'),
               ('05', 'basophilic stippling'), ('05', 'blood lead level'), ('05', 'lead lines'), ('05', 'encephalopathy'), ('05', 'abdominal colic'), ('05', 'wrist or foot drop'),
               ('06', 'ring sideroblasts'), ('06', 'Prussian blue stain'), ('06', 'alcohol'), ('06', 'isoniazid')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
add(bell(880), cue('07', 'split'), 0.2); add(bell(1318.5), cue('07', 'split') + 0.11, 0.14)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep7.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
