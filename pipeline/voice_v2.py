import wave, json, numpy as np
from piper import PiperVoice, SynthesisConfig
v = PiperVoice.load('voices/en-us-ryan-high.onnx')
cfg = SynthesisConfig(length_scale=1.0, noise_scale=0.6, noise_w_scale=0.7)
SIADH, DI, ADH = 'ess eye eh dee aitch', 'dee eye', 'eh dee aitch'

# (segment, phrase id, spoken text, caption text, pause after)
P = [
 ('kid', 'k1', 'Every kidney has about a million nephrons.', 'Every kidney has about a million nephrons.', 0.2),
 ('kid', 'k2', 'Zoom in to the collecting duct.', 'Zoom in to the collecting duct.', 0.15),
 ('kid', 'k3', f'Here, {ADH} opens water gates, pulling water back into the blood.', 'Here, ADH opens water gates, pulling water back into the blood.', 0.3),
 ('lane', 'l1', 'Now, three patients.', 'Now, three patients.', 0.15),
 ('lane', 'l2', f'{SIADH}: gate stuck open.', 'SIADH: gate stuck open.', 0.12),
 ('lane', 'l3', f'{DI}: gate stuck shut.', 'DI: gate stuck shut.', 0.12),
 ('lane', 'l4', 'Primary polydipsia: the gate works, but the tap is left on.', 'Primary polydipsia: the gate works, but the tap is left on.', 0.3),
 ('lane', 'r1', f'{SIADH}: concentrated urine, low sodium.', 'SIADH: concentrated urine, low sodium.', 0.12),
 ('lane', 'r2', f'{DI} and polydipsia: dilute urine.', 'DI and polydipsia: dilute urine.', 0.1),
 ('lane', 'r3', f'But sodium runs high in {DI}, low-normal in polydipsia.', 'But sodium runs high in DI, low-normal in polydipsia.', 0.2),
 ('lane', 'x1', 'That is the splitpoint.', "That's the splitpoint.", 0.9),
 ('test', 'w1', f'Deprive water: polydipsia concentrates. {DI} does not.', "Deprive water: polydipsia concentrates. DI doesn't.", 0.15),
 ('test', 'w2', 'Then desmopressin: central responds, nephrogenic does not.', "Then desmopressin: central responds, nephrogenic doesn't.", 0.4),
 ('cheat', 's1', 'Stem clues: small cell lung cancer, lithium, schizophrenia.', 'Stem clues: small cell lung cancer, lithium, schizophrenia.', 0.15),
 ('cheat', 'n1', 'First steps: fluid restriction, desmopressin or a thiazide, and less water.', 'First steps: fluid restriction, desmopressin or a thiazide, and less water.', 0.4),
 ('q', 'q1', 'Your turn.', 'Your turn.', 0.1),
 ('q', 'q2', 'Schizophrenia. Six litres a day.', 'Schizophrenia. 6 litres a day.', 0.1),
 ('q', 'q3', 'Urine osmolality, ninety. Sodium, one thirty three.', 'Urine osmolality 90. Sodium 133.', 0.15),
 ('q', 'q4', 'Which one? Comment below.', 'Which one? Comment below.', 0.0),
]
sr = v.config.sample_rate
lead = 0.35
out = [np.zeros(int(sr * lead), dtype=np.int16)]
t = lead; rows = []
for seg, pid, spoken, cap, gap in P:
    a = np.concatenate([c.audio_int16_array for c in v.synthesize(spoken, syn_config=cfg)])
    # trim synthesizer's own leading/trailing near-silence so our gaps control pacing
    thr = 300
    nz = np.where(np.abs(a) > thr)[0]
    if len(nz): a = a[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.06 * sr)]
    d = len(a) / sr
    rows.append(dict(seg=seg, id=pid, t0=round(t, 3), t1=round(t + d, 3), cap=cap))
    out.append(a); t += d
    out.append(np.zeros(int(sr * gap), dtype=np.int16)); t += gap
audio = np.concatenate(out)
with wave.open('vo_v2.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio.tobytes())
json.dump(rows, open('timing_v2.json', 'w'), indent=1)
for r in rows: print(f"{r['t0']:6.2f}-{r['t1']:6.2f} {r['seg']:6} {r['cap']}")
print('total', round(len(audio) / sr, 2))
