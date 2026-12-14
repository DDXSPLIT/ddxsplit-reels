"""Three hook-style mockups (first frame of a reel), 1080x1920, topic: hyperkalemia."""
import math, skia
import carousel as K
from carousel import text, rich, rrect, tw, hexc, paint, split, NAVY, RED, INK, YEL, WHITE, MUTE

W, H = 1080, 1920
OUT = '/tmp/claude-0/-home-claude/74d66b26-9599-58f9-b606-f9d765966a12/scratchpad/'

def ecg_path(x0, y0, w, amp, peaked=True):
    p = skia.Path(); p.moveTo(x0, y0); beat = 300; x = x0
    while x < x0 + w:
        pts = [(20, 0), (40, -10), (60, 0), (85, 0), (95, 12), (105, -amp), (117, 28), (128, 0), (150, 0)]
        tpk = [(185, -amp * (0.95 if peaked else 0.25)), (215, 0)] if peaked else [(190, -amp * 0.25), (230, 0)]
        for dx, dy in pts + tpk + [(beat, 0)]:
            p.lineTo(x + dx, y0 + dy)
        x += beat
    return p

def grid(c, l, t, r, b):
    c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), paint(hexc('#FFF1F1')))
    for i, step in ((1, 18), (3, 90)):
        pc = paint(hexc('#F2A9A9', 0.55 if i == 1 else 0.9), 'stroke', i, cap=False)
        x = l
        while x <= r: c.drawLine(x, t, x, b, pc); x += step
        y = t
        while y <= b: c.drawLine(l, y, r, y, pc); y += step

def badge(c, s, x, y, col=RED):
    w = tw(s, 34, 'anton') + 44
    rrect(c, x, y - 44, x + w, y + 14, 29, col); text(c, s, x + 22, y, 34, WHITE, 'anton')

# ---------------- A: exam question with timer
def style_a(c):
    c.clear(hexc('#0F1B3D'))
    badge(c, '3 SECONDS · STEP 1 QUESTION', 70, 300, YEL);
    text(c, 'POTASSIUM 7.2', 70, 470, 120, YEL, 'anton')
    text(c, 'Peaked T waves on ECG.', 70, 560, 50, WHITE, 'nbl')
    text(c, 'FIRST drug?', 70, 720, 110, WHITE, 'anton')
    opts = ['A  Insulin + glucose', 'B  Calcium gluconate', 'C  Kayexalate', 'D  Albuterol']
    for i, o in enumerate(opts):
        y = 830 + i * 130
        rrect(c, 70, y, 900, y + 105, 22, '#1C2C5A', '#3A5299', 3)
        text(c, o, 110, y + 70, 48, WHITE, 'nbl')
    cx, cy, r = 880, 330, 70
    c.drawCircle(cx, cy, r, paint(hexc('#1C2C5A')))
    arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), -90, 250)
    c.drawPath(arc, paint(hexc(YEL), 'stroke', 14))
    text(c, '3', cx, cy + 36, 100, WHITE, 'anton', 'center')
    split(c, 860, 1450, 0.85, 'think', emote='?', emote_k=1.0)

# ---------------- B: visual first, full-bleed ECG + bold claim
def style_b(c):
    c.clear(hexc('#FFF1F1')); grid(c, 0, 0, W, H)
    c.drawPath(ecg_path(-40, 1000, W + 80, 330), paint(hexc('#141414'), 'stroke', 9))
    for x in (185 - 40 + 300 * k for k in range(4)):
        c.drawCircle(x, 1000 - 314, 30, paint(hexc(RED), 'stroke', 7))
    rrect(c, 50, 230, 1030, 520, 30, NAVY)
    text(c, 'THIS ECG CAN', 540, 360, 118, WHITE, 'anton', 'center')
    text(c, 'KILL IN MINUTES', 540, 485, 118, YEL, 'anton', 'center')
    rrect(c, 160, 1180, 920, 1290, 24, RED)
    text(c, "What's the FIRST drug?", 540, 1255, 60, WHITE, 'anton', 'center')
    split(c, 880, 1500, 0.8, 'shock', emote='!', emote_k=1.0, sweat=True)

# ---------------- C: counterintuitive statement
def style_c(c):
    c.clear(hexc(YEL))
    text(c, 'HYPERKALEMIA', 70, 330, 54, RED, 'anton')
    for i, (s, col) in enumerate((('THE FIRST DRUG', NAVY), ("DOESN'T LOWER", NAVY), ('POTASSIUM', RED), ('AT ALL.', NAVY))):
        text(c, s, 70, 520 + i * 165, 168, col, 'anton')
    rich(c, [('So why give it first? ', INK), ('(answer at the end)', MUTE)], 70, 1250, 48, 900, 'nbl')
    split(c, 860, 1560, 0.95, 'shock', emote='!', emote_k=1.0, arm=195)

for name, fn in (('A', style_a), ('B', style_b), ('C', style_c)):
    s = skia.Surface(W, H); c = s.getCanvas(); fn(c)
    # Instagram UI overlay guide (only for mockups): bottom caption zone + right action rail
    s.makeImageSnapshot().save(f'{OUT}hook_{name}.png')
im = [skia.Image.open(f'{OUT}hook_{n}.png') for n in 'ABC']
s = skia.Surface(3 * 540 + 40, 960); c = s.getCanvas(); c.clear(skia.ColorWHITE)
for i, m in enumerate(im): c.drawImageRect(m, skia.Rect.MakeXYWH(i * 560, 0, 540, 960))
s.makeImageSnapshot().save(f'{OUT}hooks_abc.png')
print('ok')
