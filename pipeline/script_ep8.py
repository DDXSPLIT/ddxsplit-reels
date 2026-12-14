"""DDx Split ep8 - normocytic anemia: production vs loss/destruction (retic)."""
import json
import script_v3 as S
SECTIONS = [
 ("01", "One number splits every normocytic anemia, and stick around for the trick at the end so you never mix these up again."),
 ("02", "That number is the reticulocyte count. If it's low, the marrow isn't keeping up. If it's high, it's working overtime."),
 ("03", "When it's low, ask why. In kidney disease, there's not enough EPO. In early anemia of chronic disease, ferritin is high."),
 ("04", "When it's high, cells are being lost or destroyed. If there's no bleeding, check for hemolysis: LDH goes up, haptoglobin drops, and indirect bilirubin rises."),
 ("05", "Now the trick: if the retic is low, check the white cells and platelets. If all three are down, the marrow itself is failing, so think aplastic anemia or infiltration. That's the split."),
]
if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.65; S.LEAD = 0.4
    S.SPOKEN_EXTRA.update({'MCV': 0.3, '80': 0.1, '100,': 0.15, '2': 0.05, 'EPO.': 0.3, 'LDH': 0.35})
    words, secs, T = S.build()
    F = 0.84
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    json.dump(dict(words=words, secs=secs, total=T * F), open('timing_ep8.json', 'w'))
    for s in secs: print(s['sec'], s['t0'], s['t1'])
    print('total', round(T * F, 1), 'words', len(words))
