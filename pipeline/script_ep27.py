"""DDx Split ep27 - the acid-base map: pH -> who caused it -> anion gap -> Winter's formula (the step people skip)."""
import json
import script_v3 as S
SECTIONS = [
 ("01", "Every acid-base question follows the same four steps. Here's the whole map. Stay to the end for the step most people skip."),
 ("02", "Step one, the pH: under 7.35 is acidosis, over 7.45 is alkalosis. Step two: CO2 acts as an acid, and bicarb as a base. Whichever one pushed the pH that way is the cause."),
 ("03", "Step three, for metabolic acidosis: the anion gap. A high gap means extra acids, like lactate, ketones, or aspirin. A normal gap means bicarb was lost, like in diarrhea, so chloride rises to replace it."),
 ("04", "Step four, the one people skip: Winter's formula. Expected CO2 is 1.5 times bicarb, plus 8. If the real CO2 doesn't match, a second disorder is hiding."),
]
if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.6; S.LEAD = 0.3
    S.SPOKEN_EXTRA.update({'7.35': 0.7, '7.45': 0.7, 'CO2': 0.4, 'pH': 0.2, 'pH:': 0.2, '1.5': 0.5})
    words, secs, T = S.build()
    F = 0.84
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    json.dump(dict(words=words, secs=secs, total=T * F), open('timing_ep27.json', 'w'))
    for s in secs: print(s['sec'], s['t0'], s['t1'])
    print('total', round(T * F, 1), 'words', len(words))
