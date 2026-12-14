"""DDx Split ep9 - lead poisoning (TAILS: L)."""
import json
import script_v3 as S
SECTIONS = [
 ("01", "Belly pain, wrist drop, and dots in the red cells? That's lead poisoning. Stay to the end for the mnemonic that locks it in."),
 ("02", "Think old paint, pipes, or batteries. Kids get belly pain and learning problems. Adults get headaches and wrist or foot drop."),
 ("03", "On the smear, look for basophilic stippling in a microcytic anemia. Lead blocks heme synthesis, so protoporphyrin and ALA build up."),
 ("04", "Now the mnemonic, LEAD: lead lines, encephalopathy, abdominal colic, and drops. Treatment's in the caption."),
]
if __name__ == '__main__':
    S.SECTIONS = SECTIONS; S.GAP = 0.55; S.LEAD = 0.3
    S.SPOKEN_EXTRA.update({'ALA': 0.3, 'LEAD:': 0.1})
    words, secs, T = S.build()
    F = 0.84
    for w in words: w['t0'] = round(w['t0'] * F, 3); w['t1'] = round(w['t1'] * F, 3)
    for x in secs: x['t0'] = round(x['t0'] * F, 3); x['t1'] = round(x['t1'] * F, 3)
    json.dump(dict(words=words, secs=secs, total=T * F), open('timing_ep9.json', 'w'))
    for s in secs: print(s['sec'], s['t0'], s['t1'])
    print('total', round(T * F, 1), 'words', len(words))
