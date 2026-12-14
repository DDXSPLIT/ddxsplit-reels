import numpy as np, wave
import render_ep6 as E
from sfx_full import whoosh, tick, pop, bell
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
add(pop(600), cue('01', 'the MCV'), 0.25); add(pop(420, 0.2), cue('01', '60 seconds'), 0.35)
for sec, p in (('02', 'spell TAILS'), ('02', 'thalassemia'), ('02', 'anemia of chronic disease'), ('02', 'iron deficiency'), ('02', 'lead poisoning'), ('02', 'sideroblastic anemia'),
               ('03', 'reticulocyte count'), ('03', 'If its low'), ('03', 'early chronic disease'), ('03', 'kidney disease'), ('03', 'aplastic anemia'),
               ('03', 'If its high'), ('03', 'bleeding'), ('03', 'hemolysis'), ('04', 'If the cells are megaloblastic'), ('04', 'B12'), ('04', 'folate deficiency'),
               ('04', 'If not'), ('04', 'alcohol'), ('04', 'liver disease'), ('04', 'hypothyroidism')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
add(bell(880), cue('05', 'Thats the map'), 0.2); add(bell(1318.5), cue('05', 'Thats the map') + 0.11, 0.14)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep6.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
