"""DDx Split - 60-second Short script (same section ids / cue phrases as the long version)."""
import json
import script_v3 as S

SECTIONS = [
 ("01", "SIADH, DI, and primary polydipsia are easy to mix up. Let's sort them out in 60 seconds."),
 ("02", "In the collecting duct, ADH adds water channels, so water gets pulled back into the blood."),
 ("03", "In SIADH, too much ADH means the gate is stuck open. Sodium is low, but the urine is concentrated, above 100, with urine sodium over 30. The patient is euvolemic."),
 ("04", "In DI, the gate is stuck shut. ADH is either missing, that's central, or ignored, that's nephrogenic. The urine is dilute, under 300, and sodium is high-normal."),
 ("05", "In primary polydipsia, the gate works fine. The patient just drinks too much, so ADH shuts off. The urine is dilute, but sodium is low-normal."),
 ("06", "So the gate is stuck open, stuck shut, or the tap is left on. That's the split. Here's a trick: in SIADH and DI, urine and blood move in opposite directions. In primary polydipsia, both are dilute."),
]

if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.65; S.LEAD = 0.4
    words, secs, T = S.build()
    F = 0.88  # steady, unhurried delivery
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    T *= F
    json.dump(dict(words=words, secs=secs, total=T), open('timing_short.json', 'w'))
    for s in secs: print(s['sec'], round(s['t0'], 1), round(s['t1'], 1), round(s['t1'] - s['t0'], 1))
    print('total', round(T, 1), 'words', len(words))
