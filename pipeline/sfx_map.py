"""Generic SFX bed for mapkit reels: whoosh on page turns, ticks on given cues, pops on given cues."""
import numpy as np, wave
from sfx_full import whoosh, tick, pop
def build(E, ticks=(), pops=(), out_path=None):
    K = E.K; SR = 44100; out = np.zeros(int(SR * K.DUR))
    def add(sig, t, g=1.0):
        i = int(t * SR); j = min(len(out), i + len(sig))
        if 0 <= i < len(out): out[i:j] += g * sig[:j - i]
    for name, a, b, fn in K.PAGES[1:]: add(whoosh(0.35), a - 0.05, 0.28)
    for t in ticks: add(tick(1200, 0.035), t, 0.14)
    for t in pops: add(pop(600), t, 0.3)
    out = out / max(1e-9, np.max(np.abs(out))) * 0.8
    with wave.open(out_path or f'sfx_ep{K.EP}.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    print('sfx ok', K.DUR)
