import skia, math
import render_light as R
from render_light import hexc, paint, text, font, tw

S = 1024
INK, TEAL, CORAL, YEL, PAPER, PP = '#14213A', '#1FB5A8', '#F2665E', '#FFC93C', '#FAF8F4', '#5B57D1'
TEAL_D, CORAL_D = '#0F9488', '#E5533F'

def base(bg):
    surf = skia.Surface(S, S); c = surf.getCanvas(); c.clear(skia.Color(0, 0, 0, 0))
    c.drawCircle(S / 2, S / 2, S / 2, paint(hexc(bg)))
    return surf, c

def cross(c, x, y, r, col):
    w = r * 0.36
    c.drawRoundRect(skia.Rect.MakeLTRB(x - w, y - r, x + w, y + r), w * 0.5, w * 0.5, paint(hexc(col)))
    c.drawRoundRect(skia.Rect.MakeLTRB(x - r, y - w, x + r, y + w), w * 0.5, w * 0.5, paint(hexc(col)))

def icon_splitpoint_med():
    """fork mark whose junction is a medical cross"""
    surf, c = base(INK)
    st = 70
    c.drawLine(512, 840, 512, 560, paint(hexc(PAPER), 'stroke', st))
    for sx, col in ((-1, TEAL), (1, CORAL)):
        p = skia.Path(); p.moveTo(512, 560); p.cubicTo(512, 430, 512 + 150 * sx, 400, 512 + 230 * sx, 220)
        c.drawPath(p, paint(hexc(col), 'stroke', st))
    c.drawCircle(512, 540, 120, paint(hexc(YEL)))
    cross(c, 512, 540, 72, INK)
    return surf

def icon_ddx():
    """'DDx' wordmark; the x is two crossing strokes in teal and coral"""
    surf, c = base(PAPER)
    c.drawCircle(512, 512, 500, paint(hexc(INK), 'stroke', 24))
    f = font('sg', 330)
    w = f.measureText('DD')
    x0 = 512 - (w + 230) / 2
    c.drawString('DD', x0, 625, f, paint(hexc(INK)))
    xx = x0 + w + 20
    c.drawLine(xx, 420, xx + 200, 620, paint(hexc(TEAL_D), 'stroke', 60))
    c.drawLine(xx + 200, 420, xx, 620, paint(hexc(CORAL_D), 'stroke', 60))
    c.drawCircle(xx + 100, 520, 34, paint(hexc(YEL)))
    text(c, 'SPLIT', 512, 790, 96, hexc(INK), 'sg', 'center', spacing=18)
    return surf

def icon_mimic():
    """two capsule halves splitting apart, with a yellow spark between: look-alikes"""
    surf, c = base(PAPER)
    c.save(); c.translate(512, 512); c.rotate(-35)
    for sx, col in ((-1, TEAL_D), (1, CORAL_D)):
        gap = 40
        r = skia.Rect.MakeLTRB(-330 if sx < 0 else gap, -130, -gap if sx < 0 else 330, 130)
        rr = skia.RRect.MakeRectXY(r, 0, 0)
        p = skia.Path()
        if sx < 0:
            p.moveTo(-gap, -130); p.lineTo(-200, -130); p.arcTo(skia.Rect.MakeLTRB(-330, -130, -70, 130), 270, -180, False); p.lineTo(-gap, 130); p.close()
        else:
            p.moveTo(gap, -130); p.lineTo(200, -130); p.arcTo(skia.Rect.MakeLTRB(70, -130, 330, 130), 270, 180, False); p.lineTo(gap, 130); p.close()
        c.drawPath(p, paint(hexc(INK, 0.18), blur=12))
        c.drawPath(p, paint(hexc(col)))
        c.drawRoundRect(skia.Rect.MakeLTRB(-260 if sx < 0 else 120, -95, -150 if sx < 0 else 230, -70), 12, 12, paint(hexc('#FFFFFF', 0.45)))
    c.restore()
    c.drawCircle(512, 512, 46, paint(hexc(YEL)))
    c.drawCircle(512, 512, 500, paint(hexc(INK), 'stroke', 24))
    return surf

def icon_ruleout():
    """stethoscope-free 'R/O': a magnifier over two cells, one ruled out"""
    surf, c = base(TEAL_D)
    for cx, col, out in ((380, PAPER, False), (650, '#BFE7E2', True)):
        c.drawCircle(cx, 470, 120, paint(hexc(col)))
        c.drawCircle(cx, 470, 42, paint(hexc(TEAL_D if not out else '#7CC9C0')))
        if out:
            c.drawLine(cx - 120, 590, cx + 120, 350, paint(hexc(CORAL), 'stroke', 34))
    c.drawCircle(380, 470, 165, paint(hexc(YEL), 'stroke', 40))
    c.drawLine(495, 590, 610, 720, paint(hexc(YEL), 'stroke', 52))
    text(c, 'R/O', 512, 880, 150, hexc(PAPER), 'sg', 'center', spacing=6)
    return surf

ICONS = [('Splitpoint Medicine', 'icon_splitpoint_medicine.png', icon_splitpoint_med),
         ('DDx Split', 'icon_ddx_split.png', icon_ddx),
         ('Mimic Medicine', 'icon_mimic_medicine.png', icon_mimic),
         ('Rule Out', 'icon_rule_out.png', icon_ruleout)]

if __name__ == '__main__':
    imgs = []
    for name, fn, f in ICONS:
        img = f().makeImageSnapshot(); img.save(fn); imgs.append((name, img))
    # preview sheet: big, 160 px and 56 px (how they look in a feed)
    SW, SH = 1600, 900
    surf = skia.Surface(SW, SH); c = surf.getCanvas(); c.clear(hexc('#FFFFFF'))
    text(c, 'Icon concepts, at full size and at feed size', 60, 80, 40, hexc(INK), 'sg')
    for i, (name, img) in enumerate(imgs):
        x = 60 + i * 385
        c.drawImageRect(img, skia.Rect.MakeXYWH(x, 130, 320, 320), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        text(c, name, x + 160, 500, 32, hexc(INK), 'sg', 'center')
        c.drawImageRect(img, skia.Rect.MakeXYWH(x + 40, 560, 160, 160), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        c.drawImageRect(img, skia.Rect.MakeXYWH(x + 230, 610, 56, 56), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        text(c, '160 px', x + 120, 760, 22, hexc('#66728A'), 'ins', 'center'); text(c, '56 px', x + 258, 760, 22, hexc('#66728A'), 'ins', 'center')
    surf.makeImageSnapshot().save('icon_concepts.png')
    print('ok')
