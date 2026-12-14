"""DDx Split ep5 - iron deficiency anemia vs thalassemia trait."""
import json
import script_v3 as S
SECTIONS = [
 ("01", "Iron deficiency and thalassemia trait both give you small, pale red cells. Here's how to tell them apart in 60 seconds."),
 ("02", "Start with iron. In iron deficiency, ferritin is low and TIBC is high. In thalassemia trait, both are normal."),
 ("03", "Next, the RDW. In iron deficiency, the cells vary in size, so RDW is high. In thalassemia, they're uniformly small, so RDW is normal."),
 ("04", "Then the RBC count: low in iron deficiency, normal or high in thalassemia. Divide MCV by RBCs: over 13 suggests iron deficiency, under 13 suggests thal."),
 ("05", "On the smear, iron deficiency shows pencil cells, while thalassemia shows target cells."),
 ("5b", "On electrophoresis, HbA2 is normal in iron deficiency, but raised in beta thal trait."),
 ("06", "So low ferritin and high RDW mean iron deficiency. Normal ferritin with a high RBC count means thalassemia. That's the split."),
]
if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.65; S.LEAD = 0.4
    S.SPOKEN_EXTRA.update({'TIBC': 0.4, 'RDW': 0.3, 'RDW.': 0.3, 'RBC': 0.25, 'RBCs': 0.3, 'RBCs:': 0.3, 'RDW.': 0.3, 'RDW,': 0.3, 'MCV': 0.3, '13': 0.15, 'HbA2': 0.6})
    words, secs, T = S.build()
    F = 0.88
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    json.dump(dict(words=words, secs=secs, total=T * F), open('timing_ep5.json', 'w'))
    for s in secs: print(s['sec'], s['t0'], s['t1'])
    print('total', round(T * F, 1), 'words', len(words))
