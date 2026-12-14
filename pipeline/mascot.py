"""Dex - the DDx Split mascot: an original red-blood-cell character drawn in skia.
dex(c, x, y, s, t, mood='happy'|'shock'|'think'|'wink', point=None (angle deg) , pop=1.0)"""
import math, skia
from render_light import hexc, paint, text

RED, DARK, LIGHT, NAVY, YEL = '#D9433B', '#A82A24', '#F07A6E', '#1E2A4A', '#F4B400'

def _blink(t):
    ph = t % 3.7
    return 0.12 if 3.55 < ph < 3.7 else 1.0

def dex(c, x, y, s=1.0, t=0.0, mood='happy', point=None, pop=1.0):
    if pop <= 0: return
    bob = 6 * math.sin(t * 2.6)
    c.save(); c.translate(x, y + bob); c.scale(s * pop, s * pop)
    # shadow
    c.drawOval(skia.Rect.MakeLTRB(-70, 92, 70, 110), paint(hexc('#000000', 0.10)))
    # arms (behind body)
    arm = paint(hexc(DARK), 'stroke', 12); arm.setStrokeCap(skia.Paint.kRound_Cap)
    c.drawLine(-78, 20, -112, 52 + 6 * math.sin(t * 5), arm)
    if point is not None:
        a = math.radians(point); c.drawLine(78, 10, 78 + 48 * math.cos(a), 10 + 48 * math.sin(a), arm)
        c.drawCircle(78 + 54 * math.cos(a), 10 + 54 * math.sin(a), 10, paint(hexc(DARK)))
    else:
        c.drawLine(78, 20, 112, 52 - 6 * math.sin(t * 5), arm)
    # body: biconcave red disc
    c.drawCircle(0, 0, 90, paint(hexc(DARK)))
    c.drawCircle(0, -4, 84, paint(hexc(RED)))
    c.drawOval(skia.Rect.MakeLTRB(-46, -10, 46, 46), paint(hexc(LIGHT, 0.55)))   # the dimple
    c.drawCircle(-46, -50, 14, paint(hexc('#FFFFFF', 0.35)))                    # shine
    # headband with the brand split (navy | yellow)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-90, -78, 0, -58)); c.drawRoundRect(skia.Rect.MakeLTRB(-70, -78, 70, -58), 10, 10, paint(hexc(NAVY))); c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, -78, 90, -58)); c.drawRoundRect(skia.Rect.MakeLTRB(-70, -78, 70, -58), 10, 10, paint(hexc(YEL))); c.restore()
    # eyes
    k = _blink(t)
    for ex in (-30, 30):
        if mood == 'wink' and ex == 30:
            c.drawLine(ex - 14, -22, ex + 14, -22, paint(hexc(NAVY), 'stroke', 6)); continue
        r = 24 if mood == 'shock' else 20
        c.drawOval(skia.Rect.MakeLTRB(ex - r, -22 - r * k, ex + r, -22 + r * k), paint(hexc('#FFFFFF')))
        if k > 0.5:
            px = ex + (4 if mood != 'think' else 7); py = -20 if mood != 'think' else -28
            c.drawCircle(px, py, 10 if mood != 'shock' else 7, paint(hexc(NAVY)))
            c.drawCircle(px + 3, py - 4, 3, paint(hexc('#FFFFFF')))
    # brows
    bp = paint(hexc(NAVY), 'stroke', 6); bp.setStrokeCap(skia.Paint.kRound_Cap)
    if mood == 'shock':
        c.drawLine(-44, -58, -18, -54, bp); c.drawLine(18, -54, 44, -58, bp)
    elif mood == 'think':
        c.drawLine(-44, -50, -18, -52, bp); c.drawLine(18, -58, 44, -50, bp)
    # mouth
    mp = paint(hexc(NAVY), 'stroke', 6); mp.setStrokeCap(skia.Paint.kRound_Cap)
    if mood == 'shock':
        c.drawOval(skia.Rect.MakeLTRB(-12, 18, 12, 46), paint(hexc(NAVY)))
    elif mood == 'think':
        c.drawLine(-14, 30, 14, 26, mp)
    else:
        p = skia.Path(); p.moveTo(-22, 22); p.quadTo(0, 44, 22, 22); c.drawPath(p, mp)
    c.restore()

def bubble(c, x, y, msg, k=1.0, size=34):
    if k <= 0: return
    from render_light import font
    w = font('anton', size).measureText(msg) + 50
    c.save(); c.translate(x, y); c.scale(k, k)
    r = skia.Rect.MakeLTRB(-w / 2, -40, w / 2, 40)
    c.drawRoundRect(r, 24, 24, paint(hexc('#FFFFFF'))); c.drawRoundRect(r, 24, 24, paint(hexc(NAVY), 'stroke', 4))
    p = skia.Path(); p.moveTo(-10, 38); p.lineTo(10, 38); p.lineTo(-14, 62); p.close(); c.drawPath(p, paint(hexc('#FFFFFF')))
    text(c, msg, 0, size * 0.36, size, hexc(NAVY), 'anton', 'center'); c.restore()
