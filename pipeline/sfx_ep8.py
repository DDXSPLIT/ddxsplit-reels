import numpy as np, wave
import render_ep8 as E
from sfx_full import whoosh, tick, pop, bell
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
add(pop(420, 0.2), cue('01', 'trick at the end'), 0.35)
for sec, p in (('02', 'reticulocyte count'), ('02', 'If its low'), ('02', 'If its high'), ('03', 'kidney disease'), ('03', 'early anemia of chronic disease'),
               ('04', 'check for hemolysis'), ('04', 'LDH goes up'), ('04', 'haptoglobin drops'), ('04', 'indirect bilirubin rises'),
               ('05', 'if the retic is low'), ('05', 'check the white cells and platelets'), ('05', 'If all three are down'), ('05', 'the marrow itself is failing'), ('05', 'aplastic anemia')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
add(bell(880), cue('05', 'split'), 0.2); add(bell(1318.5), cue('05', 'split') + 0.11, 0.14)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep8.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
