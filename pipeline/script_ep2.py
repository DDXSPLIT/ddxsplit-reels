"""DDx Split ep2 - how the vignettes ask + how to tell them apart + practice question."""
import json
import script_v3 as S
SECTIONS = [
 ("01", "Now, how does the exam actually ask about SIADH, DI, and primary polydipsia?"),
 ("02", "If the stem has a smoker with small cell lung cancer, a new SSRI, or a head injury, and the sodium is low, that's SIADH."),
 ("03", "If it's someone on lithium, with high calcium, or after pituitary surgery, making litres of dilute urine, that's DI."),
 ("04", "And a patient with a psychiatric history, like schizophrenia, who can't stop drinking water? That's primary polydipsia."),
 ("05", "To tell DI from primary polydipsia, they'll use a water deprivation test. In primary polydipsia, the urine concentrates. In DI, it stays dilute. Then give desmopressin. If the urine concentrates, it's central. If not, it's nephrogenic."),
 ("06", "Your turn. A man on lithium for years makes five litres of urine a day. His urine stays dilute after water deprivation and after desmopressin. Which one is it? Comment your answer."),
]
if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.65; S.LEAD = 0.4
    words, secs, T = S.build()
    F = 0.88
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    json.dump(dict(words=words, secs=secs, total=T * F), open('timing_ep2.json', 'w'))
    for s in secs: print(s['sec'], s['t0'], s['t1'])
    print('total', round(T * F, 1), 'words', len(words))
