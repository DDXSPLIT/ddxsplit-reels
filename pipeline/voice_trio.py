import wave, json, numpy as np
from piper import PiperVoice, SynthesisConfig
v = PiperVoice.load('voices/en-us-ryan-high.onnx')
cfg = SynthesisConfig(length_scale=1.06, noise_scale=0.6, noise_w_scale=0.7)
SIADH, DI, ADH = 'ess eye eh dee aitch', 'dee eye', 'eh dee aitch'

# (segment, phrase id, spoken text, caption text, pause after)
P = [
 ('hook', 'h1', 'Three patients.', 'Three patients.', 0.15),
 ('hook', 'h2', 'One water gate.', 'One water gate.', 0.25),
 ('hook', 'h3', f"Here's how the exam tells {SIADH}, {DI}, and primary polydipsia apart.", "Here's how the exam tells SIADH, DI and primary polydipsia apart.", 0.35),
 ('adh', 'a1', f'{ADH} opens water gates in the collecting duct,', 'ADH opens water gates in the collecting duct,', 0.08),
 ('adh', 'a2', 'pulling water back into the blood.', 'pulling water back into the blood.', 0.35),
 ('siadh', 's1', f'In {SIADH}, the gate is stuck open.', 'In SIADH, the gate is stuck open.', 0.12),
 ('siadh', 's2', 'Water floods back in.', 'Water floods back in.', 0.12),
 ('siadh', 's3', 'Concentrated urine. Diluted blood.', 'Concentrated urine. Diluted blood.', 0.1),
 ('siadh', 's4', 'Sodium falls.', 'Sodium falls.', 0.35),
 ('di', 'd1', f'In {DI}, the gate is stuck shut.', 'In DI, the gate is stuck shut.', 0.12),
 ('di', 'd2', 'Water pours out.', 'Water pours out.', 0.1),
 ('di', 'd3', 'Dilute urine, litres of it.', 'Dilute urine, litres of it.', 0.1),
 ('di', 'd4', "Sodium rises if they can't drink.", "Sodium rises if they can't drink.", 0.35),
 ('pp', 'p1', 'In primary polydipsia, the gate works.', 'In primary polydipsia, the gate works.', 0.12),
 ('pp', 'p2', 'The patient just drinks too much.', 'The patient just drinks too much.', 0.1),
 ('pp', 'p3', f'{ADH} switches off, so dilute urine pours out,', 'ADH switches off, so dilute urine pours out,', 0.08),
 ('pp', 'p4', 'and sodium drifts low-normal.', 'and sodium drifts low-normal.', 0.45),
 ('split', 'x1', 'Stuck open. Stuck shut. Or a working gate with the tap left on.', 'Stuck open. Stuck shut. Or a working gate with the tap left on.', 0.1),
 ('split', 'x2', 'That is the splitpoint.', "That's the splitpoint.", 1.0),
 ('mirror', 'm1', 'Read the urine, predict the blood.', 'Read the urine, predict the blood.', 0.15),
 ('mirror', 'm2', f'{SIADH} and {DI} are mirror images.', 'SIADH and DI are mirror images.', 0.12),
 ('mirror', 'm3', 'Primary polydipsia breaks the mirror:', 'Primary polydipsia breaks the mirror:', 0.05),
 ('mirror', 'm4', 'urine and blood are both dilute.', 'urine and blood are both dilute.', 0.5),
 ('test', 'w1', f'To separate {DI} from polydipsia, the exam uses water deprivation.', 'To separate DI from polydipsia, the exam uses water deprivation.', 0.15),
 ('test', 'w2', 'Polydipsia concentrates.', 'Polydipsia concentrates.', 0.1),
 ('test', 'w3', f'{DI} stays dilute.', 'DI stays dilute.', 0.2),
 ('test', 'w4', 'Then desmopressin.', 'Then desmopressin.', 0.1),
 ('test', 'w5', 'Urine concentrates? Central.', 'Urine concentrates? Central.', 0.1),
 ('test', 'w6', "Doesn't? Nephrogenic.", "Doesn't? Nephrogenic.", 0.5),
 ('stems', 't1', 'Stem clues.', 'Stem clues.', 0.15),
 ('stems', 't2', f'{SIADH}:', 'SIADH:', 0.05),
 ('stems', 't3', 'small cell lung cancer, ess ess are eyes, carba mazza peen, head injury.', 'small cell lung cancer, SSRIs, carbamazepine, head injury.', 0.2),
 ('stems', 't4', f'{DI}:', 'DI:', 0.05),
 ('stems', 't5', 'lithium, high calcium, pituitary surgery.', 'lithium, high calcium, pituitary surgery.', 0.2),
 ('stems', 't6', 'Polydipsia:', 'Polydipsia:', 0.05),
 ('stems', 't7', 'psychiatric illness and compulsive water drinking.', 'psychiatric illness and compulsive water drinking.', 0.5),
 ('next', 'n1', 'Next-step answers.', 'Next-step answers.', 0.15),
 ('next', 'n2', f'{SIADH}: fluid restriction.', 'SIADH: fluid restriction.', 0.08),
 ('next', 'n3', 'If seizing, hypertonic saline, corrected slowly.', 'If seizing: hypertonic saline, corrected slowly.', 0.25),
 ('next', 'n4', f'Central {DI}: desmopressin.', 'Central DI: desmopressin.', 0.08),
 ('next', 'n5', 'Nephrogenic: a thiazide, and treat the cause.', 'Nephrogenic: a thiazide, and treat the cause.', 0.25),
 ('next', 'n6', 'Polydipsia: cut the water intake.', 'Polydipsia: cut the water intake.', 0.5),
 ('q', 'q1', 'Your turn.', 'Your turn.', 0.15),
 ('q', 'q2', 'Schizophrenia.', 'Schizophrenia.', 0.1),
 ('q', 'q3', 'Six litres of urine a day.', '6 litres of urine a day.', 0.1),
 ('q', 'q4', 'Urine osmolality, ninety.', 'Urine osmolality 90.', 0.1),
 ('q', 'q5', 'Sodium, one thirty three.', 'Sodium 133.', 0.15),
 ('q', 'q6', 'After water deprivation, urine osmolality climbs to six hundred.', 'After water deprivation, urine osmolality climbs to 600.', 0.2),
 ('q', 'q7', 'Which one? Answer below.', 'Which one? Answer below.', 0.0),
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
with wave.open('vo_trio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio.tobytes())
json.dump(rows, open('timing_trio.json', 'w'), indent=1)
for r in rows: print(f"{r['t0']:6.2f}-{r['t1']:6.2f} {r['seg']:6} {r['cap']}")
print('total', round(len(audio) / sr, 2))
