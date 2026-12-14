import os, math, random, skia
os.environ['EP5_TIMING'] = 'timing_ep5_voice.json'
import render_ep5 as E5
N, R = E5.N, E5.R
import render_v2 as V
from render_light import hexc, paint, text
W, H = 2560, 1440
SX0, SY0, SX1, SY1 = (W - 1546) // 2, (H - 423) // 2, (W + 1546) // 2, (H + 423) // 2
NAVY, RED, INK, YEL = N.NAVY, N.RED, N.INK, N.YEL
samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

def draw(c, guide=False):
    c.clear(hexc(N.PAPERC))
    for y in range(40, H, 66): c.drawLine(0, y, W, y, paint(hexc(N.LINE, 0.55), 'stroke', 2, cap=False))
    c.drawLine(300, 0, 300, H, paint(hexc(N.MARGIN, 0.7), 'stroke', 4, cap=False))
    sh = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 1700, [skia.Color(0, 0, 0, 0), skia.Color(90, 70, 30, 40)], [0.55, 1.0])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))
    # --- decorations (outside the safe area: visible on desktop/TV)
    c.save(); c.translate(320, 720); c.scale(0.55, 0.55); c.translate(-560, -900); V.draw_kidney(c, 0.0, 1.0); c.restore()
    rnd = random.Random(4)
    for i in range(7):
        E5.rbc(c, 2300 + rnd.uniform(-60, 140), 520 + i * 70 + rnd.uniform(-20, 20), rnd.uniform(26, 40), pallor=0.6, pale=0.25, target=(i % 2 == 0))
    N.beaker(c, 2250, 1110, '#C8322B', 2.0); N.beaker(c, 2420, 1110, '#F6EBA6', 2.0)
    c.save(); c.translate(2230, 330); c.rotate(-6)
    c.drawRoundRect(skia.Rect.MakeLTRB(-250, -56, 250, 56), 18, 18, paint(hexc(YEL)))
    text(c, "THAT'S THE SPLIT", 0, 24, 66, hexc(NAVY), 'anton', 'center', spacing=2); c.restore()
    c.save(); c.translate(260, 300); c.rotate(-8)
    c.drawRoundRect(skia.Rect.MakeLTRB(-170, -82, 170, 82), 22, 22, paint(hexc(N.CORAL)))
    c.drawRoundRect(skia.Rect.MakeLTRB(-156, -68, 156, 68), 16, 16, paint(hexc('#FFFFFF', 0.9), 'stroke', 4))
    text(c, 'UNDER', 0, -14, 34, hexc('#FFFFFF'), 'nbl', 'center', spacing=6); text(c, '60 SEC', 0, 54, 76, hexc('#FFFFFF'), 'anton', 'center'); c.restore()
    # --- safe area content
    icon = skia.Image.open('icon_ddx_split.png')
    c.drawImageRect(icon, skia.Rect.MakeXYWH(SX0 + 40, SY0 + 36, 350, 350), samp)
    tx = SX0 + 450
    text(c, 'DDx Split', tx + 6, SY0 + 206, 190, hexc('#000000', 0.10), 'anton', spacing=4)
    text(c, 'DDx Split', tx, SY0 + 200, 190, hexc(NAVY), 'anton', spacing=4)
    f = N.font('nbl', 52); segs = [('Look-alike diagnoses, ', INK), ('split in 60 seconds', RED)]
    x = tx
    for s, col in segs: c.drawString(s, x, SY0 + 282, f, paint(hexc(col))); x += f.measureText(s)
    p = skia.Path(); p.moveTo(tx + f.measureText(segs[0][0]), SY0 + 296); p.cubicTo(tx + 750, SY0 + 304, tx + 850, SY0 + 290, x, SY0 + 298)
    c.drawPath(p, paint(hexc(RED, 0.85), 'stroke', 7))
    x = tx
    for lab, col in (('USMLE', N.TEAL), ('SMLE', N.CORAL), ('STEP 1 & 2', '#5B57D1'), ('NEW SPLIT EVERY 2 DAYS', NAVY)):
        w = R.pill(c, x + (N.font('anton', 40).measureText(lab) + 52) / 2, SY0 + 362, lab, 40, col, '#FFFFFF', 'anton', h=66)
        x += w + 18
    if guide:
        c.drawRect(skia.Rect.MakeLTRB(SX0, SY0, SX1, SY1), paint(hexc('#FF0000', 0.9), 'stroke', 6))
        text(c, 'safe area (all devices)', SX0 + 10, SY0 - 14, 36, hexc('#FF0000'), 'nbl')

for guide, fn in ((False, 'ddxsplit_youtube_banner.png'), (True, 'ddxsplit_youtube_banner_safearea_preview.png')):
    s = skia.Surface(W, H); draw(s.getCanvas(), guide); s.makeImageSnapshot().save(fn)
print('ok', SX0, SY0, SX1, SY1)
