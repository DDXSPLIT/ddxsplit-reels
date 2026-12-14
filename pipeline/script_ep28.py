"""DDx Split ep28 - MUDPILES: why the gap opens, the clue for each cause, payoff = osmolal gap."""
import json
import script_v3 as S
SECTIONS = [
 ("01", "Anion gap of 24. Which MUDPILES cause is it? Each one leaves a clue. Stay to the end for the lab most people forget."),
 ("02", "First, why the gap opens: each cause adds an acid the lab doesn't measure. Now the clues. Ketones and high sugar mean DKA. Shock or a seizure means lactate. A high BUN means uremia."),
 ("03", "Ringing ears plus a respiratory alkalosis means aspirin. Blurry, snowstorm vision means methanol. Kidney failure with oxalate crystals means ethylene glycol."),
 ("04", "For treatment, read the caption. Now the lab people forget: the osmolal gap. Methanol and ethylene glycol are small molecules that add osmoles, so a high osmolal gap flags a toxic alcohol early."),
]
if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.6; S.LEAD = 0.3
    S.SPOKEN_EXTRA.update({'24.': 0.3, 'MUDPILES': 0.3, 'DKA.': 0.4, 'BUN': 0.3})
    words, secs, T = S.build()
    F = 0.84
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    json.dump(dict(words=words, secs=secs, total=T * F), open('timing_ep28.json', 'w'))
    for s in secs: print(s['sec'], s['t0'], s['t1'])
    print('total', round(T * F, 1), 'words', len(words))
