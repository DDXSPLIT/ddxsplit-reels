import numpy as np, wave
import render_ep3 as E
from sfx_full import whoosh, tick, pop, bell
SR = 44100; out = np.zeros(int(SR * E.DUR)); cue = E.cue
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for name, a, b in E.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
add(pop(600), cue('01', 'PSGN'), 0.22); add(pop(600), cue('01', 'IgA nephropathy'), 0.22); add(pop(420, 0.2), cue('01', '60 seconds'), 0.35)
for sec, p in (('01', 'turn the urine red'), ('02', 'strep throat'), ('02', 'one to three weeks'), ('02', 'child'), ('02', 'cola-colored urine'),
               ('02', 'puffy eyes'), ('02', 'high blood pressure'), ('02', 'C3 is low'), ('02', 'ASO titer'), ('03', 'one to three days'),
               ('03', 'young adult'), ('03', 'keeps coming back'), ('03', 'C3 is normal'), ('04', 'PSGN looks lumpy-bumpy'), ('04', 'starry sky'),
               ('04', 'IgA nephropathy lights up'), ('05', 'subepithelial humps'), ('05', 'mesangial deposits'), ('06', 'weeks after the infection'),
               ('06', 'its PSGN'), ('06', 'days after'), ('06', 'its IgA')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
add(bell(880), cue('06', 'split'), 0.2); add(bell(1318.5), cue('06', 'split') + 0.11, 0.14)
add(bell(880, 2.0), E.T_END + 0.1, 0.12); add(bell(1318.5, 2.0), E.T_END + 0.21, 0.08)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_ep3.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', E.DUR)
