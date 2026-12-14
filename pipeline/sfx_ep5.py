import numpy as np, wave
import render_ep5 as E
from sfx_full import whoosh, tick, pop, bell
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
add(pop(600), cue('01', 'Iron deficiency'), 0.22); add(pop(600), cue('01', 'thalassemia trait'), 0.22); add(pop(420, 0.2), cue('01', '60 seconds'), 0.35)
for sec, p in (('01', 'small pale red cells'), ('02', 'In iron deficiency'), ('02', 'ferritin is low'), ('02', 'TIBC is high'), ('02', 'In thalassemia trait'),
               ('02', 'both are normal'), ('03', 'vary in size'), ('03', 'RDW is high'), ('03', 'uniformly small'), ('03', 'RDW is normal'),
               ('04', 'low in iron deficiency'), ('04', 'normal or high in thalassemia'), ('04', 'Divide MCV by RBCs'), ('04', 'over 13'), ('04', 'under 13'),
               ('05', 'pencil cells'), ('05', 'target cells'), ('5b', 'normal in iron deficiency'), ('5b', 'raised in beta thal trait'), ('06', 'low ferritin'), ('06', 'high RDW'), ('06', 'Normal ferritin'), ('06', 'high RBC count')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
for p in ('mean iron deficiency', 'means thalassemia'): add(pop(420, 0.2), cue('06', p), 0.4)
add(bell(880), cue('06', 'split'), 0.2); add(bell(1318.5), cue('06', 'split') + 0.11, 0.14)
add(bell(880, 2.0), E.T_END + 0.1, 0.12); add(bell(1318.5, 2.0), E.T_END + 0.21, 0.08)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep5.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
