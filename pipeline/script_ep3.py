"""DDx Split ep3 - PSGN vs IgA nephropathy."""
import json
import script_v3 as S
SECTIONS = [
 ("01", "PSGN and IgA nephropathy both turn the urine red after an infection. Here's how to tell them apart in 60 seconds."),
 ("02", "PSGN shows up one to three weeks after strep throat, usually in a child. Think cola-colored urine, puffy eyes, and high blood pressure. C3 is low, and the ASO titer is up."),
 ("03", "IgA nephropathy hits just one to three days after an infection, usually in a young adult. The red urine keeps coming back, and C3 is normal."),
 ("04", "On immunofluorescence, PSGN looks lumpy-bumpy: granular IgG and C3, like a starry sky. IgA nephropathy lights up the mesangium with IgA."),
 ("05", "On electron microscopy, PSGN has subepithelial humps. IgA has mesangial deposits."),
 ("06", "So if it's weeks after the infection and C3 is low, it's PSGN. If it's days after and C3 is normal, it's IgA. That's the split."),
]
if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.65; S.LEAD = 0.4
    S.SPOKEN_EXTRA.update({'PSGN': 0.5, 'PSGN,': 0.5, 'PSGN.': 0.5, 'IgA': 0.25, 'IgA.': 0.25, 'IgA,': 0.25, 'C3': 0.15, 'ASO': 0.3, 'IgG': 0.25})
    words, secs, T = S.build()
    F = 0.88
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    json.dump(dict(words=words, secs=secs, total=T * F), open('timing_ep3.json', 'w'))
    for s in secs: print(s['sec'], s['t0'], s['t1'])
    print('total', round(T * F, 1), 'words', len(words))
