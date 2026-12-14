"""Full DDx Split script (display text) + estimated narration timing per word."""
import json, re

SECTIONS = [
 ("01", "SIADH, DI, and primary polydipsia. They show up on every exam, and they're really easy to mix up. So let's sort them out, once and for all."),
 ("02", "All three come down to one thing: how the collecting duct handles water. ADH tells the duct to put in water channels, aquaporin-2, so water gets pulled back into the blood. Each of these conditions breaks that system in a different way."),
 ("03", "Let's start with SIADH. Here, there's too much ADH, and it won't switch off. So the gate is stuck open, and the kidney keeps reabsorbing water it doesn't need. That dilutes the blood, so you get a low sodium and a low serum osmolality. But look at the urine: it's inappropriately concentrated, usually above 100, and the urine sodium is often above 30. And the patient looks euvolemic. No edema, no dehydration."),
 ("04", "Now flip it. In DI, ADH either isn't being made, and that's central DI, or the kidney ignores it, and that's nephrogenic. Either way, the gate is stuck shut. Water pours out, so the patient makes litres of dilute urine, usually under 300. As long as they can keep up with drinking, their sodium sits in the high-normal range. Take their water away, and it climbs."),
 ("05", "Primary polydipsia is the sneaky one. The gate works perfectly. The problem is the patient: they're simply drinking too much. ADH switches off, exactly as it should, so they also make lots of dilute urine. The difference is in the blood. Their sodium drifts low-normal, because they're the ones flooding the system."),
 ("06", "So: gate stuck open, gate stuck shut, or a working gate with the tap left on. That's the split. And here's a trick: read the urine, predict the blood. In SIADH and DI, urine and blood move in opposite directions. Primary polydipsia breaks that rule: both are dilute."),
 ("07", "Now, the exam loves asking how you'd tell DI from primary polydipsia, because both make dilute urine. The answer is a water deprivation test. Take away their water and watch the urine. In primary polydipsia, it concentrates. In DI, it stays dilute. Then give desmopressin. If the urine finally concentrates, the kidney was just waiting for the signal: that's central DI. If nothing changes, the kidney can't respond: that's nephrogenic."),
 ("08", "In the question, the stem usually gives the cause away. For SIADH, you'll see a smoker with small cell lung cancer, someone who just started an SSRI or carbamazepine, or a patient after a head injury or with pneumonia. For DI, look for someone on long-term lithium, a patient with high calcium, or someone who just had pituitary surgery. And for primary polydipsia, it's often a patient with schizophrenia, or someone who just can't stop drinking water."),
 ("09", "Then they'll ask for the next step. For SIADH, start with fluid restriction. If the patient is seizing or severely symptomatic, give hypertonic saline, but correct the sodium slowly, because going too fast can cause osmotic demyelination. For central DI, give desmopressin. For nephrogenic DI, use a thiazide and treat the cause, like amiloride for lithium. And for primary polydipsia, cut back the water, and avoid desmopressin, because it can drop the sodium dangerously."),
 ("10", "Okay, your turn. A patient with schizophrenia is making 6 litres of urine a day. Urine osmolality is 90, and sodium is 133. After a water deprivation test, the urine osmolality climbs to 600. So which one is it? Drop your answer in the comments, and I'll pin the explanation."),
]
# words that are spoken longer than their spelling suggests
SPOKEN_EXTRA = {'SIADH': 0.55, 'SIADH,': 0.55, 'SIADH.': 0.55, 'DI': 0.2, 'DI,': 0.2, 'DI.': 0.2, 'DI:': 0.2, 'ADH': 0.25, 'SSRI': 0.35,
                '100,': 0.15, '30.': 0.1, '300.': 0.25, '133.': 0.45, '600.': 0.2, '90,': 0.1, '6': 0.0, 'aquaporin-2,': 0.25}
LEAD = 0.6
GAP = 0.75

def build():
    words = []; t = LEAD; secs = []
    for sid, txt in SECTIONS:
        s0 = t
        for w in txt.split(' '):
            core = re.sub(r'[^A-Za-z0-9-]', '', w)
            d = 0.17 + 0.034 * len(core)
            d = max(0.24, min(d, 0.62)) + SPOKEN_EXTRA.get(w, 0)
            words.append(dict(sec=sid, w=w, t0=round(t, 3), t1=round(t + d, 3)))
            t += d
            if w.endswith((',', ';')): t += 0.16
            elif w.endswith((':',)): t += 0.24
            elif w.endswith(('.', '?', '!')): t += 0.36
        secs.append(dict(sec=sid, t0=round(s0, 3), t1=round(t, 3)))
        t += GAP
    return words, secs, t

if __name__ == '__main__':
    words, secs, T = build()
    json.dump(dict(words=words, secs=secs, total=T), open('timing_v3.json', 'w'))
    for s in secs: print(s['sec'], round(s['t0'], 1), round(s['t1'], 1), round(s['t1'] - s['t0'], 1))
    print('total', round(T, 1), 'words', len(words))
