import numpy as np, wave
import render_L1 as L
from sfx_full import whoosh, tick, pop
SR = 44100; out = np.zeros(int(SR * L.DUR))
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(len(out), i + len(sig))
    if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
for cd in L.CARDS: add(whoosh(0.35), cd['t0'] - 0.05, 0.3); add(whoosh(0.35), cd['t0'] + cd['d'] - 0.3, 0.2)
for ch, sp in L.SPEC.items():
    for sec, ph, s in sp['b']:
        try: add(tick(1200, 0.035), L.cue(sec, ph), 0.12)
        except KeyError: pass
for p in L.PAUSES: add(pop(600), p['t0'] + p['d'], 0.3)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_L1.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', L.DUR)
