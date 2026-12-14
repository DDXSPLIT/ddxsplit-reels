"""Visual specs for the lymphoma series. Row kinds (see lymph_engine.draw_row):
 ('ic', cue, icon, [(text, colour)], sub)   icon left, line + sub line right
 ('tag', cue, label, colour)                 centred pill
 ('tl', cue, [(text, colour)])               centred text line
 ('chips', cue, [(label, colour[, 'up'|'down'])])
 ('big', cue, icon, scale)                   centred illustration
 ('two', cue1, (icon, label, colour), cue2, (icon, label, colour))
 ('seq', [(cue, icon, label, colour), ...])  left-to-right steps
 ('ladder', cue, [(label, colour[, cue])])   ranked bars
 ('cols', [(head, colour, [(chip, cue), ...]), ...])  two marker columns
Cues are phrases from that page's section of the script (lymph_scripts.py)."""
INK, NAVY, RED = '#1E2330', '#14213A', '#C8322B'
HOD, NHL = '#7B4BC4', '#2E6FB7'
NS, MC, LR, LD = '#2E6FB7', '#C8322B', '#2E8B57', '#6B6B6B'
BK, DL, FL, MCL, MZ, CL, MF, AT = '#C8322B', '#B5542C', '#2E8B57', '#6A3D9A', '#1F8A8A', '#2E6FB7', '#A23B72', '#C0561A'
OKG, GREY = '#2E8B57', '#8A8F99'

SPECS = {
15: dict(key={'hodgkin': '#C9A2E8', 'non-hodgkin': '#9CC3FF', 'reed-sternberg': '#FFD98A'},
  hook=dict(big=[[('HODGKIN', HOD)], [('vs NON-HODGKIN', NHL)]], sub='a painless lump in the neck, in both', art='neck', col=HOD,
            mystery='THE ONE CELL', banner='THE CELL THAT TELLS THEM APART'),
  **{'02': dict(title='HODGKIN: SPREADS IN ORDER', col=HOD, rows=[
        ('big', 'node to node', 'chain', 1.0),
        ('ic', 'caught early', 'check', [('often caught ', INK), ('early', HOD)], 'contiguous spread, so often localized'),
        ('ic', 'young adults', 'adult', [('peaks in ', INK), ('young adults', HOD)], 'second smaller peak after 50'),
        ('ic', 'fevers and night sweats', 'flame', [('B symptoms', HOD)], 'fever, night sweats, weight loss: cytokines')]),
     '03': dict(title='NON-HODGKIN: SKIPS AROUND', col=NHL, rows=[
        ('big', 'skips around', 'scatter', 1.0),
        ('ic', 'start outside the nodes', 'gut', [('extranodal', NHL), (': gut, skin', INK)], 'can start outside the lymph nodes'),
        ('ic', 'older adults', 'old', [('older adults', NHL)], 'often widespread when found'),
        ('ic', 'in HIV', 'virus', [('HIV', NHL), (', weak immunity', INK)], 'B cells grow unchecked')]),
     '04': dict(title='THE CELL: REED-STERNBERG', col=HOD, rows=[
        ('big', 'Reed-Sternberg', 'rs', 1.45),
        ('tl', 'owl eyes', [('two nuclei = ', INK), ('owl eyes', HOD)]),
        ('chips', 'CD15', [('CD15 +', HOD), ('CD30 +', HOD)]),
        ('tag', 'See it', 'RS CELL = HODGKIN', HOD)])}),

16: dict(key={'sclerosis': '#9CC3FF', 'nodular': '#9CC3FF', 'cellularity': '#FF8A7A', 'mixed': '#FF8A7A', 'lymphocyte-rich': '#8FE3A8', 'lymphocyte-depleted': '#C9C9C9'},
  hook=dict(big=[[('4 TYPES', HOD)], [('OF HODGKIN', INK)]], sub='one most common, one best, one worst', art='four', col=HOD,
            mystery='THE RANK TRICK', banner='THE TRICK TO RANK THEM AT THE END'),
  **{'02': dict(title='NODULAR SCLEROSIS', col=NS, rows=[
        ('ic', 'Nodular sclerosis', 'nodular', [('most common', NS), (' type', INK)], 'of classic Hodgkin lymphoma'),
        ('ic', 'collagen bands', 'nodular', [('collagen bands', NS), (' split the node', INK)], 'into nodules'),
        ('ic', 'lacunar cells', 'lacunar', [('lacunar cells', NS)], 'tumor cell shrinks into a clear space'),
        ('ic', 'young woman', 'woman', [('young woman, ', INK), ('chest mass', NS)], 'mediastinal mass')]),
     '03': dict(title='MIXED CELLULARITY', col=MC, rows=[
        ('ic', 'mixed cellularity', 'eos', [('full of ', INK), ('eosinophils', MC)], 'a mixed crowd of cells'),
        ('ic', 'release IL-5', 'rs', [('tumor cells make ', INK), ('IL-5', MC)], 'IL-5 calls the eosinophils in'),
        ('ic', 'Epstein-Barr virus', 'virus', [('EBV', MC), (' linked', INK)], 'Epstein-Barr virus')]),
     '04': dict(title='THE RANK TRICK', col=RED, rows=[
        ('tl', 'more normal lymphocytes', [('more lymphocytes = ', INK), ('better outlook', LR)]),
        ('ladder', 'Lymphocyte-rich', [('LYMPHOCYTE-RICH: BEST', LR), ('NODULAR SCLEROSIS', NS), ('MIXED CELLULARITY', MC),
                                       ('DEPLETED: WORST', LD, 'Lymphocyte-depleted')]),
        ('tl', 'older patients and HIV', [('depleted: ', INK), ('older patients, HIV', LD)])])}),

17: dict(key={'burkitt': '#FF8A7A', 'myc': '#FFD98A', 'starry': '#FFD98A', 'sky': '#FFD98A'},
  hook=dict(big=[[('DOUBLES IN', INK)], [('ABOUT A DAY', BK)]], sub='a jaw or belly mass in a child', art='kid', col=BK,
            mystery='THE PICTURE', banner="THE PICTURE YOU WON'T FORGET"),
  **{'02': dict(title='BURKITT: MYC STUCK ON', col=BK, rows=[
        ('big', 'eight fourteen translocation', 't814', 1.0),
        ('ic', 'MYC is always on', 'switch', [('MYC', BK), (' always ON', INK)], 'growth gene parked next to the antibody gene'),
        ('ic', 'divide nonstop', 'divide', [('cells divide ', INK), ('nonstop', BK)], 'one of the fastest-growing tumors')]),
     '03': dict(title='TWO FORMS', col=BK, rows=[
        ('two', 'African form', ('kid', 'AFRICAN: JAW', BK), 'sporadic form', ('gut', 'SPORADIC: BELLY', NHL)),
        ('ic', 'Epstein-Barr virus', 'virus', [('African form = ', INK), ('EBV', BK)], 'endemic, Epstein-Barr virus'),
        ('ic', 'end of the small bowel', 'gut', [('sporadic: ', INK), ('ileocecal', NHL)], 'end of the small bowel')]),
     '04': dict(title='THE PICTURE: STARRY SKY', col=BK, rows=[
        ('big', 'starry sky', 'starry', 1.15),
        ('ic', 'sheets of tumor cells', 'sheetcells', [('sky = ', INK), ('tumor cells', BK)], 'dark sheets of B cells'),
        ('ic', 'macrophages', 'macro', [('stars = ', INK), ('macrophages', '#B07A2E')], 'eating the dying tumor cells'),
        ('chips', 'Nearly every cell', [('Ki-67 > 95%', BK)])])}),

18: dict(key={'diffuse': '#FFB08A', 'large': '#FFB08A', 'transformation': '#FFD98A', 'curable': '#8FE3A8', 'ldh': '#FF8A7A'},
  hook=dict(big=[[('WEEKS,', DL)], [('NOT YEARS', INK)]], sub='the most common lymphoma in adults', art='rocket', col=DL,
            mystery='GOOD NEWS?', banner="WHY THAT'S GOOD NEWS: AT THE END"),
  **{'02': dict(title='DIFFUSE LARGE B-CELL', col=DL, rows=[
        ('ic', 'Diffuse, because', 'sheets', [('diffuse: ', INK), ('sheets', DL)], 'the follicles are wiped out'),
        ('ic', 'Large, because', 'bigsmall', [('large: ', INK), ('2x a lymphocyte', DL)], 'about twice the size'),
        ('chips', 'CD20 positive', [('B CELL', DL), ('CD20 +', DL)]),
        ('tag', 'B cells', 'DLBCL: MOST COMMON ADULT LYMPHOMA', DL)]),
     '03': dict(title='NEW OR TRANSFORMED', col=DL, rows=[
        ('ic', 'start on its own', 'cell', [('de novo', DL)], 'most cases start on their own'),
        ('ic', 'like follicular', 'snail', [('follicular', FL), (' can turn into ', INK), ('DLBCL', DL)], 'a slow lymphoma transforms'),
        ('tag', 'suddenly grows fast', 'SLOW NODE GROWS FAST = TRANSFORMATION', DL)]),
     '04': dict(title='THE GOOD NEWS', col=OKG, rows=[
        ('ic', 'chemo kills dividing cells', 'chemo', [('chemo hits ', INK), ('dividing cells', DL)], 'fast growers are easier targets'),
        ('two', 'often curable', ('rocket', 'FAST: CURABLE', OKG), 'slow ones keep', ('snail', 'SLOW: COMES BACK', GREY)),
        ('chips', 'high LDH', [('LDH', RED, 'up'), ('= WORSE OUTLOOK', RED)])])}),

19: dict(key={'follicular': '#8FE3A8', 'bcl2': '#FFD98A', 'apoptosis': '#FFD98A', 'slow': '#8FE3A8'},
  hook=dict(big=[[('GROW, SHRINK,', FL)], [('GROW AGAIN', INK)]], sub='painless lymph nodes, for years', art='wave', col=FL,
            mystery='THE GENE', banner='THE GENE BEHIND IT: AT THE END'),
  **{'02': dict(title='FOLLICULAR LYMPHOMA', col=FL, rows=[
        ('ic', 'most common slow lymphoma', 'snail', [('most common ', INK), ('slow', FL), (' lymphoma', INK)], 'indolent, in adults'),
        ('ic', 'crowded follicles', 'crowded', [('crowded follicles', FL)], 'they look normal, but all tumor'),
        ('ic', 'Patients often feel fine', 'adult', [('often ', INK), ('feels fine', FL)], 'painless nodes that wax and wane')]),
     '03': dict(title='WHY SO SLOW?', col=FL, rows=[
        ('two', "don't divide fast", ('divide', 'NOT FAST', GREY), 'refuse to die', ('immortal', "WON'T DIE", FL)),
        ('ic', 'chemo rarely cures it', 'chemo', [('chemo ', INK), ('rarely cures it', RED)], 'chemo hits dividing cells'),
        ('ic', 'transform into a large', 'rocket', [('can turn into ', INK), ('DLBCL', DL)], 'transformation')]),
     '04': dict(title='THE GENE: BCL2', col=FL, rows=[
        ('big', 'fourteen eighteen translocation', 't1418', 1.0),
        ('ic', 'too much BCL2', 'immortal', [('BCL2', FL), (' blocks apoptosis', INK)], 'cells slowly pile up'),
        ('chips', 'slowly pile up', [('t(14;18)', FL), ('BCL2 +', FL)])])}),

20: dict(key={'mantle': '#C9A2E8', 'cll': '#9CC3FF', 'cyclin': '#FFD98A', 'd1': '#FFD98A', 'cd23': '#FFD98A'},
  hook=dict(big=[[('MANTLE CELL', MCL)], [('vs CLL', NHL)]], sub='both CD5 positive B-cell cancers', art='cells2', col=MCL,
            mystery='THE MARKERS', banner='THE MARKERS THAT TELL THEM APART'),
  **{'02': dict(title='MANTLE CELL LYMPHOMA', col=MCL, rows=[
        ('big', 'mantle zone', 'mantle', 1.15),
        ('ic', 'older men', 'old', [('older men', MCL)], 'usually over 60'),
        ('ic', 'spread out when found', 'gut', [('widespread', MCL), (' when found', INK)], 'marrow, spleen, even the gut')]),
     '03': dict(title='WHY SO AGGRESSIVE?', col=MCL, rows=[
        ('big', 'eleven fourteen translocation', 't1114', 1.0),
        ('ic', 'pushes the cell past', 'cycle', [('cyclin D1', MCL), (' pushes past G1', INK)], 'so the cell keeps dividing')]),
     '04': dict(title='THE MARKERS', col=RED, rows=[
        ('cols', [('MANTLE CELL', MCL, [('CD5 +', 'both are CD5'), ('CD23 NEG', 'CD23 negative'), ('CYCLIN D1 +', 'cyclin D1 positive')]),
                  ('CLL', NHL, [('CD5 +', 'both are CD5'), ('CD23 +', 'CLL is CD23')])])])}),

21: dict(key={'malt': '#7FD6D6', 'helicobacter': '#8FE3A8', 'pylori': '#8FE3A8', 'inflammation': '#FF8A7A'},
  hook=dict(big=[[('SHRINKS WITH', INK)], [('ANTIBIOTICS?', MZ)]], sub='a lymphoma that can shrink on antibiotics', art='pill', col=MZ,
            mystery='THE BUG', banner='THE BUG BEHIND IT: AT THE END'),
  **{'02': dict(title='MALT LYMPHOMA', col=MZ, rows=[
        ('ic', 'marginal zone lymphoma', 'marginal', [('marginal zone', MZ), (' B cells', INK)], 'MALT = mucosa-associated tissue'),
        ('ic', 'like the stomach', 'stomach', [('stomach', MZ), (': most common site', INK)], 'no lymph nodes there normally'),
        ('ic', 'chronic inflammation', 'flame', [('chronic inflammation', RED)], 'B cells stimulated nonstop')]),
     '03': dict(title='SAME STORY ELSEWHERE', col=MZ, rows=[
        ('ic', 'Sjogren syndrome', 'gland', [('Sjogren', MZ), (': salivary glands', INK)], 'parotid MALT lymphoma'),
        ('ic', 'Hashimoto', 'thyroid', [('Hashimoto', MZ), (': thyroid', INK)], 'thyroid MALT lymphoma'),
        ('ic', 'one clone takes over', 'clone', [('one clone', RED), (' takes over', INK)], 'constant stimulation, constant dividing')]),
     '04': dict(title='THE BUG: H. PYLORI', col=OKG, rows=[
        ('big', 'Helicobacter pylori', 'bug', 1.3),
        ('ic', 'early stomach MALT', 'stomach', [('clear H. pylori: ', INK), ('MALT shrinks', OKG)], 'the cells still need that signal'),
        ('chips', 'eleven eighteen translocation', [('t(11;18): ANTIBIOTICS FAIL', RED)])])}),

22: dict(key={'cll': '#9CC3FF', 'smudge': '#FFD98A', 'antibodies': '#FF8A7A'},
  hook=dict(big=[[('HUGE WBC,', CL)], [('FEELS FINE', INK)]], sub='an older adult on a routine blood test', art='old', col=CL,
            mystery='THE CELL', banner='THE CELL ON THE SMEAR: AT THE END'),
  **{'02': dict(title='CLL = SLL', col=CL, rows=[
        ('two', 'In the blood', ('tube', 'BLOOD: CLL', CL), 'In the nodes', ('node', 'NODES: SLL', CL)),
        ('tag', 'Same disease', 'SAME DISEASE', CL),
        ('ic', 'pile up', 'cluster', [('small B cells ', INK), ("won't die", CL)], 'mature-looking, they pile up')]),
     '03': dict(title='WHY INFECTIONS AND ANEMIA?', col=RED, rows=[
        ('ic', 'crowd out normal B cells', 'antibody', [('antibodies drop', RED)], 'normal B cells crowded out'),
        ('chips', 'antibodies drop', [('INFECTIONS', RED, 'up')]),
        ('ic', 'against red cells', 'rbc_ab', [('warm AIHA', RED)], 'autoantibodies against red cells')]),
     '04': dict(title='THE CELL: SMUDGE CELLS', col=CL, rows=[
        ('big', 'smudge cells', 'smudge', 1.15),
        ('tl', 'crushed when the slide', [('fragile cells ', INK), ('crushed on the slide', CL)]),
        ('chips', 'above 5,000', [('B CELLS > 5,000/µL', CL)]),
        ('chips', 'CD5 and CD23', [('CD5 +', CL), ('CD23 +', CL)])])}),

23: dict(key={'mycosis': '#E8A2C9', 'fungoides': '#E8A2C9', 'sezary': '#FFD98A', 'pautrier': '#E8A2C9', 'cerebriform': '#FFD98A'},
  hook=dict(big=[[('ECZEMA', INK)], [('FOR YEARS?', MF)]], sub='a rash that never responds to creams', art='patch', col=MF,
            mystery='THE CELL', banner='THE BRAIN-SHAPED CELL AT THE END'),
  **{'02': dict(title='MYCOSIS FUNGOIDES', col=MF, rows=[
        ('ic', 'CD4 T cells', 'cell', [('CD4 T cells', MF), (' home to the skin', INK)], 'a skin T-cell lymphoma'),
        ('seq', [('patches', 'patch', 'PATCH', MF), ('plaques', 'plaque', 'PLAQUE', MF), ('tumors', 'tumor', 'TUMOR', MF)]),
        ('ic', 'pass as eczema', 'patch', [('looks like ', INK), ('eczema', MF)], 'for years')]),
     '03': dict(title='UNDER THE MICROSCOPE', col=MF, rows=[
        ('big', 'cluster in the epidermis', 'pautrier', 1.3),
        ('tl', 'Pautrier microabscesses', [('Pautrier microabscesses', MF)]),
        ('ic', 'spill into the blood', 'tube', [('Sezary syndrome', RED)], 'cells in blood + red skin everywhere')]),
     '04': dict(title='THE CELL: SEZARY CELL', col=MF, rows=[
        ('big', 'Sezary cell', 'sezary', 1.4),
        ('tl', 'folded nucleus', [('folded nucleus ', INK), ('like a brain', MF)]),
        ('tag', 'cerebriform', 'CEREBRIFORM', MF),
        ('chips', 'T cell', [('CD4 +', MF)])])}),

24: dict(key={'htlv-1': '#FFB08A', 'calcium': '#FF8A7A', 'flower': '#FFD98A', 'osteoclasts': '#FF8A7A'},
  hook=dict(big=[[('HIGH CALCIUM', AT)], [('+ SKIN + NODES', INK)]], sub='in someone from Japan or the Caribbean', art='calcium', col=AT,
            mystery='THE CELL', banner='THE FLOWER CELL AT THE END'),
  **{'02': dict(title='ADULT T-CELL LYMPHOMA', col=AT, rows=[
        ('ic', 'caused by HTLV-1', 'virus', [('HTLV-1', AT), (' retrovirus', INK)], 'infects CD4 T cells'),
        ('ic', 'Tax protein', 'switch', [('Tax', AT), (' switches on growth', INK)], 'infected cells keep dividing'),
        ('tag', 'keep dividing', 'ADULT T-CELL LEUKEMIA/LYMPHOMA', AT)]),
     '03': dict(title='WHY HIGH CALCIUM?', col=RED, rows=[
        ('ic', 'PTH-related peptide', 'cell', [('PTHrP + RANKL', AT)], 'released by the tumor cells'),
        ('ic', 'wake up osteoclasts', 'osteoclast', [('osteoclasts', RED), (' switched on', INK)], 'they chew through bone'),
        ('ic', 'lytic lesions', 'bone', [('lytic lesions', RED)], 'bone breaks down'),
        ('chips', 'hypercalcemia', [('CALCIUM', RED, 'up')])]),
     '04': dict(title='THE CELL: FLOWER CELL', col=AT, rows=[
        ('big', 'flower cell', 'flower', 1.4),
        ('tl', 'split into petals', [('nucleus split into ', INK), ('petals', AT)]),
        ('chips', 'HTLV-1 antibodies', [('CD4 +', AT), ('ANTI-HTLV-1 +', AT)])])}),
}
