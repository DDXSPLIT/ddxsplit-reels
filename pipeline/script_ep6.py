"""DDx Split ep6 - the anemia map."""
import json
import script_v3 as S
SECTIONS = [
 ("01", "Every anemia question starts with one number: the MCV. Here's the whole map in 60 seconds."),
 ("02", "When the MCV is under 80, it's microcytic, and the causes spell TAILS: thalassemia, anemia of chronic disease, iron deficiency, lead poisoning, and sideroblastic anemia."),
 ("03", "When the MCV is between 80 and 100, it's normocytic, so check the reticulocyte count. If it's low, the marrow isn't keeping up, so think early chronic disease, kidney disease, or aplastic anemia. If it's high, cells are being lost or destroyed, like in bleeding or hemolysis."),
 ("04", "And when the MCV is over 100, it's macrocytic. If the cells are megaloblastic, the usual causes are B12 or folate deficiency. If not, think about alcohol, liver disease, or hypothyroidism."),
 ("05", "So: MCV first, then the retic for normocytic. That's the map. Follow for a deep dive on each branch."),
]
if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.65; S.LEAD = 0.4
    S.SPOKEN_EXTRA.update({'MCV.': 0.3, 'MCV': 0.3, '80': 0.1, '100': 0.15, 'B12': 0.3})
    words, secs, T = S.build()
    F = 0.88
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    json.dump(dict(words=words, secs=secs, total=T * F), open('timing_ep6.json', 'w'))
    for s in secs: print(s['sec'], s['t0'], s['t1'])
    print('total', round(T * F, 1), 'words', len(words))
