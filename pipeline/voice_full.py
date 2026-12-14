import wave, json, numpy as np
from piper import PiperVoice, SynthesisConfig
v = PiperVoice.load('voices/en-us-ryan-high.onnx')
cfg = SynthesisConfig(length_scale=1.06, noise_scale=0.6, noise_w_scale=0.7)
SIADH, DI, ADH = 'ess eye eh dee aitch', 'dee eye', 'eh dee aitch'

# (segment, phrase id, spoken text, caption text, pause after)
P = [
 ('hook', 'h1', 'Same hormone.', 'Same hormone.', 0.15),
 ('hook', 'h2', 'Opposite failure.', 'Opposite failure.', 0.25),
 ('hook', 'h3', f"Here's how the exam tests {SIADH} versus {DI}.", "Here's how the exam tests SIADH vs DI.", 0.35),
 ('adh', 'a1', f'{ADH} opens water gates in the collecting duct,', 'ADH opens water gates in the collecting duct,', 0.08),
 ('adh', 'a2', 'pulling water back into the blood.', 'pulling water back into the blood.', 0.35),
 ('siadh', 's1', f'In {SIADH}, the gate is stuck open.', 'In SIADH, the gate is stuck open.', 0.12),
 ('siadh', 's2', 'Water floods back in.', 'Water floods back in.', 0.15),
 ('siadh', 's3', 'Urine: concentrated.', 'Urine: concentrated.', 0.1),
 ('siadh', 's4', 'Blood: diluted.', 'Blood: diluted.', 0.1),
 ('siadh', 's5', 'Sodium falls, and the patient looks euvolemic.', 'Sodium falls, and the patient looks euvolemic.', 0.35),
 ('di', 'd1', f'In {DI}, the gate is stuck shut.', 'In DI, the gate is stuck shut.', 0.12),
 ('di', 'd2', 'Water pours out.', 'Water pours out.', 0.12),
 ('di', 'd3', 'Urine: dilute, litres of it.', 'Urine: dilute, litres of it.', 0.1),
 ('di', 'd4', "Sodium rises if they can't drink.", "Sodium rises if they can't drink.", 0.45),
 ('split', 'x1', 'That gate is the splitpoint.', 'That gate is the splitpoint.', 1.0),
 ('mirror', 'm1', 'Read the urine.', 'Read the urine,', 0.1),
 ('mirror', 'm2', 'Predict the blood.', 'predict the blood.', 0.7),
 ('stems', 't1', 'How the question hides it.', 'How the question hides it.', 0.2),
 ('stems', 't2', f'{SIADH} stems mention', 'SIADH stems mention', 0.05),
 ('stems', 't3', 'small cell lung cancer,', 'small cell lung cancer,', 0.05),
 ('stems', 't4', 'an ess ess are eye,', 'an SSRI,', 0.05),
 ('stems', 't5', 'carba mazza peen,', 'carbamazepine,', 0.05),
 ('stems', 't6', 'or a head injury.', 'or a head injury.', 0.25),
 ('stems', 't7', f'{DI} stems mention', 'DI stems mention', 0.05),
 ('stems', 't8', 'lithium,', 'lithium,', 0.05),
 ('stems', 't9', 'high calcium,', 'high calcium,', 0.05),
 ('stems', 't10', 'or pituitary surgery.', 'or pituitary surgery.', 0.45),
 ('trap', 'p1', 'The classic trap:', 'The classic trap:', 0.05),
 ('trap', 'p2', 'primary polydipsia.', 'primary polydipsia.', 0.2),
 ('trap', 'p3', 'Dilute urine too,', 'Dilute urine too,', 0.08),
 ('trap', 'p4', 'but sodium is low-normal,', 'but sodium is low-normal,', 0.08),
 ('trap', 'p5', 'and water deprivation concentrates it.', 'and water deprivation concentrates it.', 0.45),
 ('next', 'n1', 'Next-step answers.', 'Next-step answers.', 0.2),
 ('next', 'n2', f'{SIADH}: fluid restriction.', 'SIADH: fluid restriction.', 0.1),
 ('next', 'n3', 'If seizing, hypertonic saline, corrected slowly.', 'If seizing: hypertonic saline, corrected slowly.', 0.3),
 ('next', 'n4', f'{DI}: water deprivation, then desmopressin.', 'DI: water deprivation, then desmopressin.', 0.15),
 ('next', 'n5', 'Urine concentrates? Central.', 'Urine concentrates? Central.', 0.12),
 ('next', 'n6', "Doesn't? Nephrogenic.", "Doesn't? Nephrogenic.", 0.5),
 ('q', 'q1', 'On lithium.', 'On lithium.', 0.1),
 ('q', 'q2', 'Eight litres a day.', '8 litres a day.', 0.1),
 ('q', 'q3', 'Urine osmolality, one ten.', 'Urine osmolality 110.', 0.1),
 ('q', 'q4', 'Sodium, one forty seven.', 'Sodium 147.', 0.25),
 ('q', 'q5', 'Which one, and which drug helps?', 'Which one, and which drug helps?', 0.15),
 ('q', 'q6', 'Answer below.', 'Answer below.', 0.0),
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
with wave.open('vo_full.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio.tobytes())
json.dump(rows, open('timing_full.json', 'w'), indent=1)
for r in rows: print(f"{r['t0']:6.2f}-{r['t1']:6.2f} {r['seg']:6} {r['cap']}")
print('total', round(len(audio) / sr, 2))
