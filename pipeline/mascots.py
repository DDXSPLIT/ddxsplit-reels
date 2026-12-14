"""Mascot candidates for DDx Split. Every character: fn(c, x, y, s, t, mood, talk) where talk in [0,1] opens the mouth.
mood: 'happy' | 'shock' | 'think' | 'wink'"""
import math, skia
from render_light import hexc, paint, text

NAVY, YEL, RED, INK = '#1E2A4A', '#F4B400', '#D9433B', '#1E2330'

def _blink(t):
    return 0.12 if 3.55 < (t % 3.7) < 3.7 else 1.0

def _eyes(c, xs, y, r, t, mood, pupil=NAVY):
    k = _blink(t)
    for i, ex in enumerate(xs):
        if mood == 'wink' and i == 1:
            c.drawLine(ex - r * 0.7, y, ex + r * 0.7, y, paint(hexc(pupil), 'stroke', 6)); continue
        rr = r * (1.2 if mood == 'shock' else 1.0)
        c.drawOval(skia.Rect.MakeLTRB(ex - rr, y - rr * k, ex + rr, y + rr * k), paint(hexc('#FFFFFF')))
        if k > 0.5:
            dx, dy = (5, -6) if mood == 'think' else (3, 2)
            c.drawCircle(ex + dx, y + dy, r * (0.35 if mood == 'shock' else 0.5), paint(hexc(pupil)))
            c.drawCircle(ex + dx + 3, y + dy - 4, 3, paint(hexc('#FFFFFF')))

def _mouth(c, y, w, mood, talk, col=NAVY):
    if talk > 0.05 or mood == 'shock':
        h = max(talk, 0.6 if mood == 'shock' else 0) * 30 + 4
        c.drawOval(skia.Rect.MakeLTRB(-w * 0.45, y - 4, w * 0.45, y + h), paint(hexc(col)))
        if h > 14: c.drawOval(skia.Rect.MakeLTRB(-w * 0.25, y + h * 0.45, w * 0.25, y + h - 2), paint(hexc('#E86A6A')))
    elif mood == 'think':
        c.drawLine(-w * 0.4, y + 6, w * 0.4, y, paint(hexc(col), 'stroke', 6))
    else:
        p = skia.Path(); p.moveTo(-w * 0.5, y); p.quadTo(0, y + w * 0.6, w * 0.5, y)
        mp = paint(hexc(col), 'stroke', 6); mp.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(p, mp)

def _begin(c, x, y, s, t):
    c.save(); c.translate(x, y + 6 * math.sin(t * 2.6)); c.scale(s, s)
    c.drawOval(skia.Rect.MakeLTRB(-70, 100, 70, 118), paint(hexc('#000000', 0.10)))

# 1. DEX - red blood cell with the brand headband
def dex(c, x, y, s=1.0, t=0.0, mood='happy', talk=0.0):
    _begin(c, x, y, s, t)
    arm = paint(hexc('#A82A24'), 'stroke', 12); arm.setStrokeCap(skia.Paint.kRound_Cap)
    c.drawLine(-78, 20, -112, 52 + 6 * math.sin(t * 5), arm); c.drawLine(78, 20, 112, 52 - 6 * math.sin(t * 5), arm)
    c.drawCircle(0, 0, 90, paint(hexc('#A82A24'))); c.drawCircle(0, -4, 84, paint(hexc(RED)))
    c.drawOval(skia.Rect.MakeLTRB(-46, -10, 46, 46), paint(hexc('#F07A6E', 0.55)))
    c.drawCircle(-46, -50, 14, paint(hexc('#FFFFFF', 0.35)))
    for clip, col in (((-90, 0), NAVY), ((0, 90), YEL)):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(clip[0], -78, clip[1], -58)); c.drawRoundRect(skia.Rect.MakeLTRB(-70, -78, 70, -58), 10, 10, paint(hexc(col))); c.restore()
    _eyes(c, (-30, 30), -22, 20, t, mood)
    _mouth(c, 24, 46, mood, talk)
    c.restore()

# 2. SPLIT - a capsule split navy | yellow (the brand name, literally)
def split(c, x, y, s=1.0, t=0.0, mood='happy', talk=0.0):
    _begin(c, x, y, s, t)
    arm = paint(hexc(NAVY), 'stroke', 11); arm.setStrokeCap(skia.Paint.kRound_Cap)
    c.drawLine(-62, 30, -100, 60 + 6 * math.sin(t * 5), arm); c.drawLine(62, 30, 100, 60 - 6 * math.sin(t * 5), arm)
    r = skia.Rect.MakeLTRB(-66, -100, 66, 100)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-70, -110, 70, 0)); c.drawRoundRect(r, 66, 66, paint(hexc(NAVY))); c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-70, 0, 70, 110)); c.drawRoundRect(r, 66, 66, paint(hexc(YEL))); c.restore()
    c.drawRoundRect(r, 66, 66, paint(hexc('#14203A'), 'stroke', 5))
    c.drawLine(-66, 0, 66, 0, paint(hexc('#FFFFFF', 0.7), 'stroke', 4))
    c.drawRoundRect(skia.Rect.MakeLTRB(-46, -86, -30, -30), 8, 8, paint(hexc('#FFFFFF', 0.25)))
    _eyes(c, (-24, 24), -34, 17, t, mood)
    _mouth(c, 28, 40, mood, talk, NAVY)
    c.restore()

# 3. HOOT - study owl (a nod to the Reed-Sternberg "owl eye" cell), with glasses
def hoot(c, x, y, s=1.0, t=0.0, mood='happy', talk=0.0):
    _begin(c, x, y, s, t)
    body = '#6B4F3A'
    for sx in (-1, 1):
        p = skia.Path(); p.moveTo(sx * 50, -70); p.lineTo(sx * 74, -112); p.lineTo(sx * 82, -58); p.close(); c.drawPath(p, paint(hexc(body)))
    c.drawOval(skia.Rect.MakeLTRB(-88, -84, 88, 100), paint(hexc(body)))
    c.drawOval(skia.Rect.MakeLTRB(-56, 0, 56, 92), paint(hexc('#D9C2A0')))
    for sx in (-1, 1):
        c.drawOval(skia.Rect.MakeLTRB(sx * 98 - 22, -10, sx * 98 + 22, 70), paint(hexc('#54392A')))
    _eyes(c, (-34, 34), -30, 24, t, mood)
    gl = paint(hexc(NAVY), 'stroke', 6)
    c.drawCircle(-34, -30, 32, gl); c.drawCircle(34, -30, 32, gl); c.drawLine(-2, -30, 2, -30, gl)
    beak = skia.Path(); op = talk * 14
    beak.moveTo(-12, 6); beak.lineTo(12, 6); beak.lineTo(0, 24); beak.close(); c.drawPath(beak, paint(hexc(YEL)))
    if op > 1:
        low = skia.Path(); low.moveTo(-10, 10 + op); low.lineTo(10, 10 + op); low.lineTo(0, 22 + op); low.close()
        c.drawPath(low, paint(hexc('#D99A00'))); c.drawRect(skia.Rect.MakeLTRB(-8, 10, 8, 10 + op), paint(hexc('#7A1F1F')))
    # tiny grad cap
    c.drawRect(skia.Rect.MakeLTRB(-40, -100, 40, -86), paint(hexc(NAVY)))
    cap = skia.Path(); cap.moveTo(-70, -104); cap.lineTo(0, -128); cap.lineTo(70, -104); cap.lineTo(0, -82); cap.close(); c.drawPath(cap, paint(hexc(NAVY)))
    c.drawLine(40, -108, 58, -80, paint(hexc(YEL), 'stroke', 4)); c.drawCircle(58, -78, 6, paint(hexc(YEL)))
    c.restore()

# 4. NEURA - a neuron with dendrite "hair" and an axon tail
def neura(c, x, y, s=1.0, t=0.0, mood='happy', talk=0.0):
    _begin(c, x, y, s, t)
    col, dark = '#7B4BC4', '#5A2F9E'
    dp = paint(hexc(dark), 'stroke', 10); dp.setStrokeCap(skia.Paint.kRound_Cap)
    for i, a in enumerate((-150, -120, -90, -60, -30)):
        r = math.radians(a + 6 * math.sin(t * 3 + i))
        x1, y1 = 80 * math.cos(r), 80 * math.sin(r); x2, y2 = 128 * math.cos(r), 128 * math.sin(r)
        c.drawLine(x1, y1, x2, y2, dp)
        for b in (-25, 25):
            rb = r + math.radians(b); c.drawLine(x2, y2, x2 + 26 * math.cos(rb), y2 + 26 * math.sin(rb), dp)
    ax = skia.Path(); ax.moveTo(60, 60); ax.cubicTo(120, 90, 90, 130, 140, 140)
    c.drawPath(ax, paint(hexc(dark), 'stroke', 12))
    for i in range(3): c.drawRoundRect(skia.Rect.MakeLTRB(80 + i * 18, 92 + i * 14, 98 + i * 18, 106 + i * 14), 6, 6, paint(hexc(YEL)))
    c.drawCircle(0, 0, 86, paint(hexc(dark))); c.drawCircle(0, -3, 80, paint(hexc(col)))
    c.drawCircle(-40, -44, 13, paint(hexc('#FFFFFF', 0.3)))
    _eyes(c, (-28, 28), -18, 20, t, mood)
    _mouth(c, 26, 44, mood, talk)
    c.restore()

# 5. BEAT - a cartoon heart wearing a stethoscope
def beat(c, x, y, s=1.0, t=0.0, mood='happy', talk=0.0):
    pulse = 1 + 0.03 * max(0, math.sin(t * 7))
    _begin(c, x, y, s * pulse, t)
    p = skia.Path(); p.moveTo(0, 92)
    p.cubicTo(-120, 10, -110, -90, -46, -92); p.cubicTo(-16, -94, 0, -70, 0, -56)
    p.cubicTo(0, -70, 16, -94, 46, -92); p.cubicTo(110, -90, 120, 10, 0, 92); p.close()
    c.drawPath(p, paint(hexc('#E0414F'))); c.drawPath(p, paint(hexc('#A5212F'), 'stroke', 6))
    c.drawCircle(-56, -56, 14, paint(hexc('#FFFFFF', 0.35)))
    st = paint(hexc('#2B2F3A'), 'stroke', 7)
    sp = skia.Path(); sp.moveTo(-60, -70); sp.cubicTo(-80, 20, 80, 20, 60, -70); c.drawPath(sp, st)
    c.drawLine(0, 8, 0, 60, st); c.drawCircle(0, 66, 12, paint(hexc('#9AA3B2'))); c.drawCircle(0, 66, 12, st)
    _eyes(c, (-30, 30), -26, 19, t, mood)
    _mouth(c, 18, 40, mood, talk)
    c.restore()

ALL = [('DEX', 'red blood cell', dex), ('SPLIT', 'split capsule', split), ('HOOT', 'study owl', hoot), ('NEURA', 'neuron', neura), ('BEAT', 'heart', beat)]
