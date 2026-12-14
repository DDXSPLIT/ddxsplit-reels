"""'Sketched in the notebook' animation helpers: pencil-sketch-then-colour reveal for icons, pencil-led writing for text."""
import math, skia
from render_light import hexc, paint, clamp, prog, ease, eout, text
import render_notes as N

INK = '#2B2B33'
GRAY = skia.ColorFilters.Matrix([0.3, 0.59, 0.11, 0, 0.12,
                                 0.3, 0.59, 0.11, 0, 0.12,
                                 0.3, 0.59, 0.11, 0, 0.12,
                                 0, 0, 0, 0.55, 0])

def pencil(c, x, y, s=1.0, wobble=0.0):
    """small yellow pencil with its graphite tip at (x, y)"""
    c.save(); c.translate(x, y); c.rotate(-38 + wobble); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-6, -150, 6, -150), paint(hexc('#000000', 0.15), blur=6))
    body = skia.Path(); body.moveTo(0, 0); body.lineTo(-11, -30); body.lineTo(11, -30); body.close()
    c.drawPath(body, paint(hexc('#F2D3A6'))); c.drawPath(body, paint(hexc(INK), 'stroke', 2.5))
    tip = skia.Path(); tip.moveTo(0, 0); tip.lineTo(-4, -11); tip.lineTo(4, -11); tip.close(); c.drawPath(tip, paint(hexc('#3A3A44')))
    c.drawRect(skia.Rect.MakeLTRB(-11, -130, 11, -30), paint(hexc('#F5B400'))); c.drawRect(skia.Rect.MakeLTRB(-11, -130, 11, -30), paint(hexc(INK), 'stroke', 2.5))
    c.drawLine(-4, -128, -4, -32, paint(hexc('#D99A00'), 'stroke', 2))
    c.drawRect(skia.Rect.MakeLTRB(-11, -146, 11, -130), paint(hexc('#B8BCC6'))); c.drawRect(skia.Rect.MakeLTRB(-11, -146, 11, -130), paint(hexc(INK), 'stroke', 2.5))
    c.drawRoundRect(skia.Rect.MakeLTRB(-11, -166, 11, -146), 6, 6, paint(hexc('#F28C9A'))); c.drawRoundRect(skia.Rect.MakeLTRB(-11, -166, 11, -146), 6, 6, paint(hexc(INK), 'stroke', 2.5))
    c.restore()

def _scribble(w, h, n, reverse=False):
    p = skia.Path(); x0, x1 = -w / 2 - 20, w / 2 + 20
    if reverse: x0, x1 = x1, x0
    p.moveTo(x0, -h / 2)
    for i in range(n):
        p.lineTo(x1, -h / 2 + (i + 0.5) * h / n); p.lineTo(x0, -h / 2 + (i + 1) * h / n)
    return p

def _masked(c, img, ox, oy, path, frac, sw, pnt=None):
    if frac <= 0: return None
    c.saveLayer(None, None)
    c.drawImage(img, ox, oy, skia.SamplingOptions(skia.FilterMode.kLinear), pnt)
    m = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=sw, StrokeCap=skia.Paint.kRound_Cap,
                   StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(0, 0, 0, 255), BlendMode=skia.BlendMode.kDstIn)
    pm = skia.PathMeasure(path, False); L = pm.getLength(); seg = skia.Path(); pm.getSegment(0, L * clamp(frac), seg, True)
    c.save(); c.translate(ox + img.width() / 2, oy + img.height() / 2); c.drawPath(seg, m); c.restore()
    c.restore()
    pos, _ = pm.getPosTan(L * clamp(frac))
    return ox + img.width() / 2 + pos.x(), oy + img.height() / 2 + pos.y()

def sketch(c, fn, x, y, t, t0, s=1.0, dur=1.0, box=300, show_pencil=True):
    """pencil sketch (grey + ink outline) then colour fill, both scribbled in; final state = plain draw"""
    p = prog(t, t0, t0 + dur)
    if p <= 0: return
    if p >= 1:
        c.save(); c.translate(x, y); c.scale(s, s); fn(c); c.restore(); return
    size = int(box * 2 * s) + 4
    surf = skia.Surface(size, size); cc = surf.getCanvas(); cc.clear(skia.Color(0, 0, 0, 0))
    cc.translate(size / 2, size / 2); cc.scale(s, s); fn(cc)
    img = surf.makeImageSnapshot()
    # tight bounds from alpha, so the scribble spends its time on the drawing
    a = img.toarray()[:, :, 3]
    ys, xs = (a > 8).nonzero()
    if len(xs) == 0: return
    bw, bh = xs.max() - xs.min() + 20, ys.max() - ys.min() + 20
    cxo, cyo = (xs.max() + xs.min()) / 2 - size / 2, (ys.max() + ys.min()) / 2 - size / 2
    ox, oy = x - size / 2, y - size / 2
    n = max(3, int(bh / 34)); sw = bh / n * 1.25
    # outline (ink) + grey sketch
    outl = skia.Paint(ImageFilter=skia.ImageFilters.ColorFilter(skia.ColorFilters.Blend(skia.Color(43, 43, 51, 230), skia.BlendMode.kSrcIn),
                                                                skia.ImageFilters.Dilate(2, 2)))
    surf2 = skia.Surface(size, size); c2 = surf2.getCanvas(); c2.clear(skia.Color(0, 0, 0, 0))
    c2.drawImage(img, 0, 0, skia.SamplingOptions(), outl)
    c2.drawImage(img, 0, 0, skia.SamplingOptions(), skia.Paint(BlendMode=skia.BlendMode.kDstOut))
    c2.drawImage(img, 0, 0, skia.SamplingOptions(), skia.Paint(ColorFilter=GRAY))
    sk_img = surf2.makeImageSnapshot()
    pa, pb = ease(clamp(p / 0.55)), ease(clamp((p - 0.4) / 0.6))
    path_a = _scribble(bw, bh, n); path_b = _scribble(bw, bh, n, reverse=True)
    def off(path):
        q = skia.Path(path); q.offset(cxo, cyo); return q
    tip = None
    if pb < 1: tip = _masked(c, sk_img, ox, oy, off(path_a), pa, sw) or tip
    tb = _masked(c, img, ox, oy, off(path_b), pb, sw)
    tip = tb or tip
    if show_pencil and tip and p < 0.97: pencil(c, tip[0], tip[1], 0.9, 6 * math.sin(t * 40))

def write(c, segs, x, y, size, t0, t, face='nxb', dur=None):
    """handwriting reveal with the pencil leading the line"""
    if isinstance(segs, str): segs = [(segs, N.INK)]
    f = N.font(face, size); wtot = sum(f.measureText(s) for s, _ in segs)
    dur = dur or clamp(0.15 + wtot / 1800, 0.25, 0.9)
    k = eout(prog(t, t0, t0 + dur))
    w = N.write(c, segs, x, y, size, t0, t, face, dur)
    if 0 < k < 1: pencil(c, x + w * k + 2, y - size * 0.2 + 4 * math.sin(t * 50), 0.75)
    return w

def title(c, s_, y, size, col, t0, t, face='anton', dur=0.6):
    """title written out left-to-right with the pencil"""
    f = N.font(face, size); w = f.measureText(s_); x = 540 - w / 2
    k = eout(prog(t, t0, t0 + dur))
    if k <= 0: return
    c.save(); c.clipRect(skia.Rect.MakeLTRB(x - 10, y - size * 1.1, x + w * k + 4, y + size * 0.3))
    text(c, s_, 544, y + 5, size, hexc('#000000', 0.10), face, 'center')
    text(c, s_, 540, y, size, hexc(col), face, 'center')
    c.restore()
    if k < 1: pencil(c, x + w * k + 4, y - size * 0.35 + 6 * math.sin(t * 40), 1.0)
