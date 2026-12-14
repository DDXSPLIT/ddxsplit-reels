"""DDx Split ep7 - microcytic anemias (TAILS) split by iron studies."""
import json
import script_v3 as S
SECTIONS = [
 ("01", "TAILS gives you five microcytic anemias. Here's how each one is diagnosed."),
 ("02", "Thalassemia has normal iron studies, a normal RDW, and target cells. Electrophoresis confirms it, because beta thal trait has a raised HbA2."),
 ("03", "Anemia of chronic disease comes with inflammation. Hepcidin locks iron away, so ferritin is high but TIBC is low."),
 ("04", "Iron deficiency is the opposite: ferritin is low, TIBC is high, and so is the RDW. In an older adult, always look for a GI bleed."),
 ("05", "Lead poisoning shows basophilic stippling, and a blood lead level confirms it. Remember LEAD: lead lines, encephalopathy, abdominal colic, and wrist or foot drop."),
 ("06", "Sideroblastic anemia shows ring sideroblasts on a Prussian blue stain, often from alcohol or isoniazid."),
 ("07", "That's microcytic, split."),
]
if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.65; S.LEAD = 0.4
    S.SPOKEN_EXTRA.update({'TAILS': 0.1, 'TIBC': 0.4, 'TIBC.': 0.4, 'RDW,': 0.3, 'RDW.': 0.3, 'HbA2.': 0.6, 'LEAD:': 0.1, 'GI': 0.3})
    words, secs, T = S.build()
    F = 0.84
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    json.dump(dict(words=words, secs=secs, total=T * F), open('timing_ep7.json', 'w'))
    for s in secs: print(s['sec'], s['t0'], s['t1'])
    print('total', round(T * F, 1), 'words', len(words))
