"""DDx Split ep4 - how the vignettes ask PSGN vs IgA + practice question."""
import json
import script_v3 as S
SECTIONS = [
 ("01", "Now, how does the exam actually ask about PSGN and IgA nephropathy?"),
 ("02", "If the stem has a child with a sore throat or a skin infection a few weeks ago, now with cola-colored urine, puffy eyes, and high blood pressure, that's PSGN."),
 ("03", "If it's a young man with red urine just a day or two after a cold, and it's happened before, that's IgA nephropathy."),
 ("04", "The labs decide it. Low C3 and a high ASO point to PSGN. Normal C3 points to IgA."),
 ("06", "Your turn. A 20-year-old has red urine one day after a sore throat. His blood pressure is normal, and so is his C3. Which one is it? Comment your answer."),
]
if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.65; S.LEAD = 0.4
    S.SPOKEN_EXTRA.update({'PSGN': 0.5, 'PSGN,': 0.5, 'PSGN.': 0.5, 'IgA': 0.25, 'IgA.': 0.25, 'IgA,': 0.25, 'C3': 0.15, 'C3.': 0.15, 'ASO': 0.3, 'HSP,': 0.4, '20-year-old': 0.4})
    words, secs, T = S.build()
    F = 0.88
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    json.dump(dict(words=words, secs=secs, total=T * F), open('timing_ep4.json', 'w'))
    for s in secs: print(s['sec'], s['t0'], s['t1'])
    print('total', round(T * F, 1), 'words', len(words))
