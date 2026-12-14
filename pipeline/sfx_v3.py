import numpy as np, wave
import render_v3 as M
from sfx_full import env, whoosh, tick, pop, thud, bell, blip  # reuse synth helpers (module runs its own render too)
SR = 44100; DUR = M.DUR; N = int(SR * DUR); out = np.zeros(N)
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += g * sig[:j - i]
cue = M.cue; S0 = M.S0
t = np.arange(N) / SR
# music: soft pad (Am - F - C - G, 4 s each) + gentle pluck on eighth notes at 96 BPM
chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (130.81, 196.0, 261.63), (196.0, 246.94, 293.66)]
pad = np.zeros(N)
for k in range(int(DUR / 4) + 1):
    i0, i1 = int(k * 4 * SR), min(N, int((k + 1) * 4 * SR + 0.5 * SR))
    if i0 >= N: break
    tt = np.arange(i1 - i0) / SR; e = np.minimum(1, tt / 0.8) * np.minimum(1, (len(tt) / SR - tt) / 0.8)
    for f in chords[k % 4]:
        pad[i0:i1] += e * (np.sin(2 * np.pi * f / 2 * tt) * 0.6 + np.sin(2 * np.pi * f * tt) * 0.25)
pluck = np.zeros(N); beat = 60 / 96 / 2
notes = [440, 523.25, 659.25, 523.25, 587.33, 523.25, 440, 392]
for k in range(int(DUR / beat)):
    f = notes[k % len(notes)] * (0.5 if (k // 32) % 2 else 1.0)
    n = int(SR * 0.35); tt = np.arange(n) / SR
    sig = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.09) * (1.0 if k % 2 == 0 else 0.6)
    i = int(k * beat * SR); j = min(N, i + n)
    if i < N: pluck[i:j] += sig[:j - i]
fade = np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)
duck = 1 - 0.6 * np.clip((t - M.T_FREEZE) / 0.3, 0, 1) * np.clip((M.T_MIRROR - t) / 0.3, 0, 1)
if not M.SHORT: out += (0.022 * pad + 0.018 * pluck) * fade * duck   # no music in the Short

add(pop(420, 0.2), 0.15, 0.4)
for w in ('SIADH', 'DI', 'primary'): add(pop(600), cue('01', w), 0.3)
add(tick(1300), cue('01', 'every exam'), 0.2)
add(whoosh(0.7), M.T_LENS - 0.2, 0.45); add(tick(1700), M.T_LENS + 0.4, 0.22)
add(whoosh(0.9), M.T_ZOOM, 0.5); add(pop(520), M.T_ZOOM + 0.6, 0.3)
add(whoosh(0.18, False) * 0.6, M.T_GATE, 0.5); add(tick(900, 0.03), M.T_GATE + 0.15, 0.3)
k = 0; tt_ = M.T_GATE + 0.8
while tt_ < M.T_FREEZE - 0.1:
    if not M.SHORT: add(blip(700 + (k * 53) % 300), tt_, 0.03)   # water drips off in the Short
    tt_ += 0.6; k += 1
add(whoosh(0.6), M.T_SPLIT3, 0.4)
for rows in M.READ:
    for _, tt, *_r in rows: add(tick(1100, 0.04), tt, 0.16)
add(tick(1600), M.T_ADH_ON, 0.2)
add(thud(), M.V.T_SHUT_D, 0.55); add(tick(600, 0.04), M.V.T_SHUT_D, 0.3)
add(pop(380, 0.2), M.V.T_TAP - 0.3, 0.35)
add(whoosh(0.5, False) * 0.5, M.V.T_CLOSE_P, 0.3)
add(thud(60, 0.5), M.T_FREEZE, 0.45)
for p in ('gate stuck open', 'gate stuck shut', 'working gate', 'tap left on'): add(tick(1500), cue('06', p), 0.25)
add(bell(880), M.T_CHIME, 0.22); add(bell(1318.5), M.T_CHIME + 0.11, 0.16)
for s in ('07', '08', '09', '10'):
    if s in M.SECS: add(whoosh(0.45), S0(s) - 0.45, 0.35)
add(whoosh(0.45), M.T_MIRROR - 0.45, 0.35)
for p, sec in (('In SIADH and DI', '06'), ('opposite', '06'), ('breaks', '06'), ('both are dilute', '06'), ('water deprivation test', '07'),
               ('In primary polydipsia it', '07'), ('In DI it stays', '07'), ('Then give desmopressin', '07'), ('thats central', '07'),
               ('thats nephrogenic', '07'), ('small cell', '08'), ('SSRI', '08'), ('carbamazepine', '08'), ('head injury', '08'), ('pneumonia', '08'),
               ('long-term lithium', '08'), ('high calcium', '08'), ('pituitary surgery', '08'), ('schizophrenia', '08'), ('cant stop', '08'),
               ('fluid restriction', '09'), ('hypertonic saline', '09'), ('correct the sodium', '09'), ('For central', '09'), ('use a thiazide', '09'),
               ('amiloride', '09'), ('cut back', '09'), ('avoid desmopressin', '09'), ('which one', '10')):
    if sec in M.SECS: add(pop(600), cue(sec, p), 0.22)
for p in ('schizophrenia', '6 litres', 'Urine osmolality is', 'sodium is', 'climbs'):
    if '10' in M.SECS: add(tick(1300, 0.04), cue('10', p), 0.18)
add(whoosh(0.45), M.T_END, 0.3); add(bell(880, 2.4), M.T_END + 0.1, 0.14); add(bell(1318.5, 2.4), M.T_END + 0.21, 0.10)
out = out / max(1e-9, np.max(np.abs(out))) * 0.8
with wave.open('sfx_short.wav' if M.SHORT else 'sfx_v3.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', DUR)
