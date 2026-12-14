"""Carousel: acid-base in 4 steps + MUDPILES vs GOLDMARK."""
import skia
from carousel import *

BLUE, ORNG, GRN = '#2E6FB7', '#C25A12', '#2F7D4F'

def s1(c):
    text(c, 'ABG CHEAT SHEET', 120, 300, 40, RED, 'anton')
    text(c, 'ACID-BASE', 120, 470, 190, NAVY, 'anton')
    text(c, 'IN 4 STEPS', 120, 610, 130, INK, 'anton')
    rrect(c, 120, 680, 900, 790, 22, NAVY)
    text(c, '+ MUDPILES vs GOLDMARK', 510, 756, 58, YEL, 'anton', 'center')
    rich(c, [('pH → who did it → compensation → anion gap. ', None), ('Then the hidden second disorder.', RED)], 120, 870, 40, 640)
    split(c, 870, 1110, 1.05, 'shock', emote='!', emote_k=1.0, arm=195)
    c.save(); c.translate(380, 1185); c.rotate(-3)
    rrect(c, -260, -46, 260, 46, 18, YEL); text(c, 'SAVE IT · SWIPE →', 0, 18, 46, NAVY, 'anton', 'center'); c.restore()

def s2(c):
    heading(c, 'STEP 1', 'pH: ACID OR BASE?')
    y = 470
    c.drawRect(skia.Rect.MakeLTRB(130, y - 18, 950, y + 18), paint(hexc('#E6DFC8')))
    c.drawRect(skia.Rect.MakeLTRB(130, y - 18, 440, y + 18), paint(hexc(RED)))
    c.drawRect(skia.Rect.MakeLTRB(640, y - 18, 950, y + 18), paint(hexc(BLUE)))
    c.drawRect(skia.Rect.MakeLTRB(440, y - 18, 640, y + 18), paint(hexc(GRN)))
    for x, s in ((440, '7.35'), (640, '7.45')):
        text(c, s, x, y - 44, 52, INK, 'anton', 'center')
    text(c, 'ACIDEMIA', 285, y + 90, 56, RED, 'anton', 'center')
    text(c, 'normal', 540, y + 84, 40, GRN, 'nbl', 'center')
    text(c, 'ALKALEMIA', 795, y + 90, 56, BLUE, 'anton', 'center')
    rrect(c, 120, 690, 960, 900, 26, WHITE, NAVY, 5)
    rich(c, [('Normal pH ', NAVY), ("doesn't mean normal. ", RED), ('Two opposite disorders can cancel out, e.g. aspirin: metabolic acidosis + respiratory alkalosis.', None)], 160, 760, 40, 770)
    rich(c, [('Normals: ', NAVY), ('PaCO2 35–45 mmHg · HCO3 22–26 mEq/L', None)], 120, 1000, 40, 840)
    split(c, 900, 1200, 0.7, 'think', emote='?', emote_k=1.0)

def s3(c):
    heading(c, 'STEP 2', 'WHO DID IT?')
    rich(c, [('CO2 is the acid (lungs). HCO3 is the base (kidneys). The one that ', None), ('explains the pH', RED), (' is the primary problem.', None)], 120, 320, 38, 840)
    hdr = ['Disorder', 'pH', 'Primary', 'Compensation']
    xs = [130, 520, 640, 820]
    rows = [('Metabolic acidosis', '↓', 'HCO3 ↓', 'CO2 ↓', RED), ('Metabolic alkalosis', '↑', 'HCO3 ↑', 'CO2 ↑', BLUE),
            ('Respiratory acidosis', '↓', 'CO2 ↑', 'HCO3 ↑', RED), ('Respiratory alkalosis', '↑', 'CO2 ↓', 'HCO3 ↓', BLUE)]
    y = 490
    rrect(c, 110, y - 52, 970, y + 22, 14, NAVY)
    for x, h in zip(xs, hdr): text(c, h, x, y, 32, WHITE, 'nbl')
    for i, (d, ph, p, cp, col) in enumerate(rows):
        yy = y + 100 + i * 120
        rrect(c, 110, yy - 62, 970, yy + 38, 16, WHITE, col, 4)
        text(c, d, 130, yy, 36, col, 'nbl'); text(c, ph, 545, yy + 4, 52, col, 'anton', 'center')
        text(c, p, 640, yy, 36, INK, 'nbl'); text(c, cp, 820, yy, 36, MUTE, 'nb')
    rich(c, [('Compensation moves the ', None), ('same direction', RED), (' as the primary change, and never fully fixes the pH.', None)], 120, 1130, 38, 840)

def s4(c):
    heading(c, 'STEP 3', 'IS IT COMPENSATED?')
    rrect(c, 120, 300, 960, 520, 28, NAVY)
    text(c, "WINTER'S FORMULA", 540, 370, 40, YEL, 'anton', 'center')
    text(c, 'PaCO2 = 1.5 × HCO3 + 8 ± 2', 540, 460, 62, WHITE, 'anton', 'center')
    rich(c, [('For metabolic acidosis. Example: HCO3 12 → expected PaCO2 ', None), ('26 ± 2', RED)], 120, 600, 38, 840)
    rrect(c, 120, 670, 530, 860, 22, WHITE, RED, 4)
    rich(c, [('Measured ', None), ('higher', RED), (' → also respiratory acidosis', None)], 150, 740, 36, 360)
    rrect(c, 550, 670, 960, 860, 22, WHITE, BLUE, 4)
    rich(c, [('Measured ', None), ('lower', BLUE), (' → also respiratory alkalosis', None)], 580, 740, 36, 360)
    text(c, 'Other quick rules', 120, 950, 40, NAVY, 'anton')
    y = rich(c, [('• Metabolic alkalosis: ', NAVY), ('PaCO2 rises ~0.7 per 1 HCO3', None)], 120, 1010, 34, 840)
    rich(c, [('• Respiratory: ', NAVY), ('kidneys take days. Acute = HCO3 barely moves; chronic = bigger change', None)], 120, y, 34, 840)

def s5(c):
    heading(c, 'STEP 4', 'THE ANION GAP')
    rrect(c, 120, 300, 960, 450, 28, NAVY)
    text(c, 'AG = Na − (Cl + HCO3)', 540, 395, 66, WHITE, 'anton', 'center')
    rich(c, [('Normal ≈ 12. ', NAVY), ('Low albumin hides a gap: add 2.5 for every 1 g/dL below 4.', None)], 120, 530, 36, 840)
    rrect(c, 120, 600, 960, 820, 24, WHITE, RED, 5)
    text(c, 'HIGH GAP', 150, 665, 48, RED, 'anton')
    rich(c, [('An unmeasured acid was ', None), ('added', RED), ('. → MUDPILES / GOLDMARK (next slides)', None)], 150, 725, 36, 780)
    rrect(c, 120, 850, 960, 1150, 24, WHITE, BLUE, 5)
    text(c, 'NORMAL GAP', 150, 915, 48, BLUE, 'anton')
    y = rich(c, [('Bicarb was ', None), ('lost', BLUE), (', chloride rises (hyperchloremic).', None)], 150, 975, 36, 780)
    rich(c, [('HARDASS: ', NAVY), ('Hyperalimentation, Addison, RTA, Diarrhea, Acetazolamide, Spironolactone, Saline', None)], 150, y, 32, 780)

def letters(c, rows, col, y0=330, step=96):
    for i, (L, name, clue) in enumerate(rows):
        y = y0 + i * step
        rrect(c, 120, y - 64, 196, y + 12, 14, col)
        text(c, L, 158, y, 60, WHITE, 'anton', 'center')
        text(c, name, 222, y - 16, 40, INK, 'nbl')
        text(c, clue, 222, y + 20, 30, MUTE, 'nb')

def s6(c):
    heading(c, 'HIGH GAP · CLASSIC', 'MUDPILES', RED)
    letters(c, [('M', 'Methanol', 'blurry "snowstorm" vision'), ('U', 'Uremia', 'kidney failure, high BUN'),
                ('D', 'DKA', 'ketones + high glucose'), ('P', 'Propylene glycol', 'ICU lorazepam drips'),
                ('I', 'Iron / INH', 'overdose → lactic acidosis'), ('L', 'Lactic acidosis', 'shock, sepsis, seizure'),
                ('E', 'Ethylene glycol', 'AKI + calcium oxalate crystals'), ('S', 'Salicylates', 'tinnitus; resp. alkalosis first')], RED)
    split(c, 930, 1200, 0.62, 'think', emote='?', emote_k=1.0)

def s7(c):
    heading(c, 'HIGH GAP · UPDATED', 'GOLDMARK', NAVY)
    letters(c, [('G', 'Glycols', 'ethylene + propylene'), ('O', 'Oxoproline', 'chronic acetaminophen (5-oxoproline)'),
                ('L', 'L-lactate', 'shock, sepsis (iron, INH work here)'), ('D', 'D-lactate', 'short bowel: gut bacteria ferment carbs'),
                ('M', 'Methanol', 'vision loss'), ('A', 'Aspirin', 'tinnitus, mixed disorder'),
                ('R', 'Renal failure', 'uremia'), ('K', 'Ketoacidosis', 'DKA, alcohol, starvation')], NAVY)
    rrect(c, 120, 1095, 960, 1240, 20, YEL)
    rich(c, [('Why the update? ', NAVY), ('GOLDMARK adds 5-oxoproline and D-lactate, and folds iron/INH into lactate.', INK)], 145, 1150, 32, 790)

def s8(c):
    heading(c, 'BONUS', 'THE HIDDEN 2ND DISORDER')
    rrect(c, 120, 300, 960, 450, 28, NAVY)
    text(c, 'Δ ratio = (AG − 12) ÷ (24 − HCO3)', 540, 395, 52, WHITE, 'anton', 'center')
    rows = [('< 1', 'also a NORMAL-gap acidosis', BLUE), ('1 – 2', 'pure high-gap acidosis', GRN), ('> 2', 'also a METABOLIC ALKALOSIS (vomiting)', RED)]
    for i, (v, d, col) in enumerate(rows):
        y = 560 + i * 130
        rrect(c, 120, y - 60, 960, y + 50, 20, WHITE, col, 4)
        text(c, v, 200, y + 14, 56, col, 'anton', 'center'); rich(c, [(d, None)], 300, y + 8, 36, 640)
    rrect(c, 120, 980, 960, 1170, 24, YEL)
    rich(c, [("And don't forget Winter's: ", NAVY), ('a PaCO2 that misses the expected range = a hidden respiratory disorder. Classic: ', INK), ('aspirin', RED)], 150, 1045, 36, 780)

def s9(c):
    text(c, 'SAVE IT FOR', 540, 360, 96, NAVY, 'anton', 'center')
    text(c, 'EXAM DAY', 540, 480, 120, RED, 'anton', 'center')
    for i, (ic, t) in enumerate((('💾', 'Save it before your next ABG question'), ('📩', 'Send it to your study buddy'), ('➕', 'Follow for one split a day'))):
        y = 620 + i * 110
        rrect(c, 140, y - 62, 940, y + 34, 22, WHITE, NAVY, 4)
        text(c, ['SAVE', 'SEND', 'FOLLOW'][i], 175, y, 40, RED, 'anton')
        text(c, t.split(' ', 0)[0], 360, y - 2, 34, INK, 'nbl')
    split(c, 540, 1170, 1.0, 'wink', emote='*', emote_k=1.0, arm=195)

SLIDES = [s1, s2, s3, s4, s5, s6, s7, s8, s9]
