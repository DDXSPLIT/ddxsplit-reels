import os, numpy as np, wave
os.environ['DDX_SHORT'] = '1'
import render_notes as N
from sfx_full import whoosh, tick, pop, bell
SR = 44100; DUR = N.DUR; out = np.zeros(int(SR * DUR))
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
cue = N.cue
for name, a, b in N.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)          # page turn
for w in ('SIADH', 'DI', 'primary'): add(pop(600), cue('01', w), 0.25)
add(pop(420, 0.2), cue('01', '60 seconds'), 0.35)
for sec, p in (('02', 'water channels'), ('02', 'pulled back'), ('03', 'too much ADH'), ('03', 'stuck open'), ('03', 'Sodium is low'), ('03', 'concentrated'),
               ('03', 'above 100'), ('03', 'euvolemic'), ('04', 'stuck shut'), ('04', 'missing'), ('04', 'ignored'), ('04', 'urine is dilute'),
               ('04', 'under 300'), ('04', 'high-normal'), ('05', 'works fine'), ('05', 'drinks too much'), ('05', 'ADH shuts off'),
               ('05', 'urine is dilute'), ('05', 'low-normal'), ('06', 'gate is stuck open'), ('06', 'stuck shut'), ('06', 'or the tap'),
               ('06', 'in SIADH and DI'), ('06', 'In primary polydipsia'), ('06', 'opposite'), ('06', 'both are dilute')):
    add(tick(1200, 0.035), cue(sec, p), 0.14)
add(bell(880), N.M.T_CHIME, 0.2); add(bell(1318.5), N.M.T_CHIME + 0.11, 0.14)
add(bell(880, 2.0), N.T_END + 0.1, 0.12); add(bell(1318.5, 2.0), N.T_END + 0.21, 0.08)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_notes.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', DUR)
