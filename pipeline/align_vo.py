import json, re, sys
from pocketsphinx import Decoder
import os, importlib
SECTIONS = importlib.import_module(os.environ.get('SCRIPT', 'script_short')).SECTIONS
CUSTOM = {'xsiadh': 'EH S AY EY D IY EY CH', 'xdi': 'D IY AY', 'xadh': 'EY D IY EY CH', 'xaquaporin': 'AE K W AH P AO R IH N',
          'xpolydipsia': 'P AA L IY D IH P S IY AH', 'xeuvolemic': 'Y UW V OW L IY M IH K', 'xnephrogenic': 'N EH F R OW JH EH N IH K',
          'xssri': 'EH S EH S AA R AY', 'xdesmopressin': 'D EH S M OW P R EH S IH N', 'xlitres': 'L IY T ER Z',
          'xpsgn': 'P IY EH S JH IY EH N', 'xiga': 'AY JH IY EY', 'xigg': 'AY JH IY JH IY', 'xaso': 'EY EH S OW',
          'xmesangium': 'M EH S AE N JH IY AH M', 'xmesangial': 'M EH S AE N JH IY AH L', 'xsubepithelial': 'S AH B EH P IH TH IY L IY AH L',
          'ximmunofluorescence': 'IH M Y UW N OW F L UH R EH S AH N S', 'xnephropathy': 'N AH F R AA P AH TH IY', 'xtiter': 'T AY T ER', 'xhumps': 'HH AH M P S',
          'xtibc': 'T IY AY B IY S IY', 'xrdw': 'AA R D IY D AH B AH L Y UW', 'xrbc': 'AA R B IY S IY', 'xrbcs': 'AA R B IY S IY Z',
          'xmcv': 'EH M S IY V IY', 'xhba': 'EY CH B IY EY T UW', 'xthalassemia': 'TH AE L AH S IY M IY AH', 'xthal': 'TH AE L',
          'xelectrophoresis': 'IH L EH K T R OW F ER IY S IH S', 'xferritin': 'F EH R IH T IH N',
          'xreticulocyte': 'R IH T IH K Y AH L OW S AY T', 'xmicrocytic': 'M AY K R OW S IH T IH K', 'xnormocytic': 'N AO R M OW S IH T IH K',
          'xmacrocytic': 'M AE K R OW S IH T IH K', 'xmegaloblastic': 'M EH G AH L OW B L AE S T IH K', 'xsideroblastic': 'S IH D ER OW B L AE S T IH K',
          'xaplastic': 'AH P L AE S T IH K', 'xhypothyroidism': 'HH AY P OW TH AY R OY D IH Z AH M', 'xhemolysis': 'HH IY M AA L AH S IH S', 'xfolate': 'F OW L EY T', 'xretic': 'R EH T IH K',
          'xhepcidin': 'HH EH P S IH D IH N', 'xisoniazid': 'AY S OW N AY AH Z IH D', 'xprussian': 'P R AH SH AH N',
          'xsideroblasts': 'S IH D ER OW B L AE S T S', 'xstippling': 'S T IH P L IH NG', 'xbasophilic': 'B EY S OW F IH L IH K',
          'xencephalopathy': 'EH N S EH F AH L AA P AH TH IY', 'xglobin': 'G L OW B IH N', 'xgi': 'JH IY AY', 'xcolic': 'K AA L IH K'}
NUM = {'60': ['sixty'], '100,': ['hundred'], '30.': ['thirty'], '300,': ['three', 'hundred'], 'aquaporin-2,': ['xaquaporin', 'two'],
       'high-normal.': ['high', 'normal'], 'low-normal.': ['low', 'normal'], 'C3': ['see', 'three'], 'C3,': ['see', 'three'], 'C3.': ['see', 'three'], '20-year-old': ['twenty', 'year', 'old'], '13': ['thirteen'], '80': ['eighty'], '80,': ['eighty'], '100': ['hundred'], 'B12': ['b', 'twelve'], 'cola-colored': ['cola', 'colored'], 'lumpy-bumpy:': ['lumpy', 'bumpy']}
CUSTOM.update({'xparainfluenza': 'P EH R AH IH N F L UW EH N Z AH', 'xbradykinin': 'B R AE D IY K AY N IH N', 'xbronchiectasis': 'B R AA NG K IY EH K T AH S IH S', 'xpertussis': 'P ER T AH S IH S', 'xsputum': 'S P Y UW T AH M', 'xxray': 'EH K S R EY', 'xcyclic': 'S AY K L IH K', 'xtoddler': 'T AA D L ER'})
NUM.update({'1': ['one'], 'AMP,': ['a', 'm', 'p']})
CUSTOM.update({'xbilirubin': 'B IH L IH R UW B IH N', 'xcriglernajjar': 'K R IH G L ER N AH JH AA R', 'xdubinjohnson': 'D UW B IH N JH AA N S AH N', 'xconjugated': 'K AA N JH AH G EY T IH D'})
NUM.update({'AST': ['a', 's', 't'], 'ALT,': ['a', 'l', 't'], '60': ['sixty']})
CUSTOM.update({'xvagus': 'V EY G AH S', 'xuvula': 'Y UW V Y AH L AH'})
CUSTOM.update({'xprolapse': 'P R OW L AE P S', "xstill's": 'S T IH L Z', 'xcrescendodecrescendo': 'K R AH SH EH N D OW D IY K R AH SH EH N D OW', 'xholosystolic': 'HH OW L OW S IH S T AA L IH K', 'xcarotids': 'K ER AA T IH D Z', 'xvsd': 'V IY EH S D IY', 'xstills': 'S T IH L Z', 'xsystolic': 'S IH S T AA L IH K', 'xdiastolic': 'D AY AH S T AA L IH K', 'xstenosis': 'S T AH N OW S IH S', 'xregurgitation': 'R IY G ER JH IH T EY SH AH N'})
CUSTOM.update({'xatrial': 'EY T R IY AH L', 'xpulmonic': 'P UH L M AA N IH K', 'xseptal': 'S EH P T AH L', 'xafib': 'EY F IH B', 'xoverfilled': 'OW V ER F IH L D',
  'xhcm': 'EY CH S IY EH M', 'xvalsalva': 'V AE L S AE L V AH', 'xfallot': 'F AE L OW', 'xtetralogy': 'T EH T R AE L AH JH IY', 'xtransposition': 'T R AE N S P AH Z IH SH AH N',
  'xtruncus': 'T R AH NG K AH S', 'xarteriosus': 'AA R T IH R IY OW S AH S', 'xatresia': 'AH T R IY ZH AH', 'xbootshaped': 'B UW T SH EY P T', 'xcyanotic': 'S AY AH N AA T IH K',
  'xtees': 'T IY Z', 'xxray': 'EH K S R EY'})
for _s in ('S1', 'S2', 'S3', 'S4'):
    for _p in ('', ',', '.', '?', ':'): NUM[_s + _p] = ['s', {'1': 'one', '2': 'two', '3': 'three', '4': 'four'}[_s[1]]]
NUM.update({'Ts.': ['xtees'], 'X-ray.': ['xxray'], 'X-ray': ['xxray']})
CUSTOM.update({'xcarvedilol': 'K AA R V EH D IH L AA L', 'xmetoprolol': 'M EH T OW P R OW L AA L', 'xsuccinate': 'S AH K S IH N EY T', 'xbisoprolol': 'B IH S OW P R OW L AA L',
  'xarni': 'AA R N IY', 'xsacubitrilvalsartan': 'S AH K Y UW B IH T R IH L V AE L S AA R T AH N', 'xarb': 'AA R B', 'xmineralocorticoid': 'M IH N ER AE L OW K AO R T IH K OY D',
  'xspironolactone': 'S P IH R AH N OW L AE K T OW N', 'xdapagliflozin': 'D AE P AH G L IH F L OW Z IH N', 'xempagliflozin': 'EH M P AH G L IH F L OW Z IH N', 'xfurosemide': 'F Y UH R OW S AH M AY D',
  'xanticoagulation': 'AE N T IY K OW AE G Y AH L EY SH AH N', 'xregurgitation': 'R IY G ER JH IH T EY SH AH N'})
NUM.update({'SGLT2': ['s', 'g', 'l', 't', 'two'], 'P': ['p']})
CUSTOM.update({'xecg': 'IY S IY JH IY', 'xbackwardflowing': 'B AE K W ER D F L OW IH NG', 'xhandgrip': 'HH AE N D G R IH P'})
CUSTOM.update({'xagerelated': 'EY JH R IH L EY T IH D', 'xcalcification': 'K AE L S AH F AH K EY SH AH N', 'xparvus': 'P AA R V AH S', 'xpulsus': 'P AH L S AH S', 'xsternal': 'S T ER N AH L',
  'xsystole': 'S IH S T AH L IY', 'xtardus': 'T AA R D AH S', 'xtavr': 'T AE V ER', 'xaxilla': 'AE K S IH L AH', 'xehlersdanlos': 'EH L ER Z D AE N L OW S', 'xmarfan': 'M AA R F AE N',
  'xmidsystolic': 'M IH D S IH S T AA L IH K', 'xpapillary': 'P AE P AH L EH R IY', 'xpolycystic': 'P AA L IY S IH S T IH K', 'xvsds': 'V IY EH S D IY Z', 'xanticoagulate': 'AE N T IY K OW AE G Y AH L EY T',
  'xbobs': 'B AA B Z', 'xdecrescendo': 'D IY K R AH SH EH N D OW', 'xductus': 'D AH K T AH S', 'xendocarditis': 'EH N D OW K AA R D AY T IH S', 'xindomethacin': 'IH N D OW M EH TH AH S IH N',
  'xmachinelike': 'M AH SH IY N L AY K', 'xseptum': 'S EH P T AH M', 'xvalvotomy': 'V AE L V AA T AH M IY', 'xafterload': 'AE F T ER L OW D', 'xseventyfive': 'S EH V AH N T IY F AY V'})
CUSTOM.update({'xfaints': 'F EY N T S', 'xazithromycin': 'AH Z IH TH R OW M AY S IH N', 'xepiglottitis': 'EH P IH G L AA T AY T IH S', 'xdexamethasone': 'D EH K S AH M EH TH AH S OW N', 'xalbuterol': 'AE L B Y UW T ER AA L', 'xanaphylaxis': 'AE N AH F AH L AE K S IH S', 'xcopd': 'S IY OW P IY D IY', 'xpertussis': 'P ER T AH S IH S', 'xstridor': 'S T R AY D ER', 'xvelcro': 'V EH L K R OW'})
NUM.update({'A,': ['a'], 'B,': ['b'], 'C,': ['c'], 'D.': ['d']})
CUSTOM.update({'xmelittin': 'M EH L IH T IH N', 'xureter': 'Y UH R IY T ER', 'xoxalate': 'AA K S AH L EY T', 'xhoneybee': 'HH AH N IY B IY', 'xepinephrine': 'EH P AH N EH F R IH N', 'xhistamine': 'HH IH S T AH M IY N', 'xoverreacts': 'OW V ER R IY AE K T S', 'xplatelets': 'P L EY T L AH T S'})
CUSTOM.update({'xbruit': 'B R UW IY', 'xlub': 'L AH B', "xnewborn's": 'N UW B AO R N Z', 'xstrangulated': 'S T R AE NG G Y AH L EY T IH D', 'xwhooshing': 'W UH SH IH NG'})
# display word -> list of spoken tokens
disp = []
for sid, txt in SECTIONS:
    for w in txt.split(' '):
        toks = NUM.get(w) or [re.sub(r"[^a-z']", '', w.lower().replace('-', ' '))]
        toks = ['x' + t if 'x' + t in CUSTOM else t for t in toks]
        disp.append((sid, w, [t for t in toks if t]))
spoken = [t for _, _, ts in disp for t in ts]
d = Decoder(samprate=16000, bestpath=False)
for w, ph in CUSTOM.items(): d.add_word(w, ph, False)
d.set_align_text(' '.join(spoken))
raw = open(os.environ.get('RAW', 'vo16.raw'), 'rb').read()
d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
segs = [(s.word, s.start_frame / 100, (s.end_frame + 1) / 100) for s in d.seg() if s.word not in ('<s>', '</s>', '<sil>', '[NOISE]')]
segs = [(re.sub(r'\(\d+\)$', '', w), a, b) for w, a, b in segs]
print(len(segs), len(spoken))
assert [w for w, _, _ in segs] == spoken, list(zip([w for w, _, _ in segs], spoken))
words = []; i = 0
for sid, w, ts in disp:
    a = segs[i][1]; b = segs[i + len(ts) - 1][2]; i += len(ts)
    words.append(dict(sec=sid, w=w, t0=round(a, 3), t1=round(b, 3)))
json.dump(words, open(os.environ.get('ALIGN_OUT', 'vo_align.json'), 'w'))
for x in words: print(x['sec'], f"{x['t0']:6.2f} {x['t1']:6.2f}", x['w'])
