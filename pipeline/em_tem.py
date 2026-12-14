"""Procedural transmission-EM style micrographs (greyscale, grain) for PSGN and IgA nephropathy."""
import math, random, numpy as np, skia

PW, PH = 440, 500

def _g(v, a=1.0):
    return skia.Color4f(v / 255, v / 255, v / 255, a).toColor()

def _p(v, blur=0, style='fill', w=1, a=1.0):
    p = skia.Paint(AntiAlias=True, Color=_g(v, a))
    if style == 'stroke': p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p

def _wobbly(cx, cy, rx, ry, seed, amp=0.12, n=28):
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    p = skia.Path()
    for i in range(n + 1):
        a = i / n * 2 * math.pi
        f = 1 + amp * (math.sin(3 * a + ph[0]) * 0.5 + math.sin(5 * a + ph[1]) * 0.3 + math.sin(9 * a + ph[2]) * 0.2)
        x, y = cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)
        (p.moveTo if i == 0 else p.lineTo)(x, y)
    p.close(); return p

def _speckle(c, path, rnd, n, vmin, vmax, rmin, rmax, bounds):
    c.save(); c.clipPath(path, doAntiAlias=True)
    x0, y0, x1, y1 = bounds
    for _ in range(n):
        c.drawCircle(rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(rmin, rmax), _p(rnd.uniform(vmin, vmax), blur=0.8))
    c.restore()

def _blur(a, r=1):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    a = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 1, a)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 0, a)

def _finish(surf, seed):
    a = surf.makeImageSnapshot().toarray()[:, :, 0].astype(np.float32)
    a = _blur(a, 1)
    rng = np.random.default_rng(seed)
    lo = rng.normal(0, 1, (12, 11)).astype(np.float32)                          # low-frequency mottling
    yy = np.linspace(0, 11, a.shape[0]); xx = np.linspace(0, 10, a.shape[1])
    y0 = np.floor(yy).astype(int); x0 = np.floor(xx).astype(int); fy = (yy - y0)[:, None]; fx = (xx - x0)[None, :]
    y1 = np.minimum(y0 + 1, 11); x1 = np.minimum(x0 + 1, 10)
    mott = (lo[y0][:, x0] * (1 - fy) * (1 - fx) + lo[y1][:, x0] * fy * (1 - fx) + lo[y0][:, x1] * (1 - fy) * fx + lo[y1][:, x1] * fy * fx)
    noise = _blur(rng.normal(0, 16, a.shape).astype(np.float32), 1) * 1.6 + rng.normal(0, 6, a.shape)
    Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    vig = 1 - 0.16 * (((X - a.shape[1] / 2) / a.shape[1]) ** 2 + ((Y - a.shape[0] / 2) / a.shape[0]) ** 2) * 4
    out = np.clip((a * 0.92 + 8 + mott * 9 + noise) * vig, 0, 255).astype(np.uint8)
    rgba = np.ascontiguousarray(np.dstack([out, out, out, np.full_like(out, 255)]))
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)

def _scalebar(c):
    c.drawRect(skia.Rect.MakeLTRB(PW - 120, PH - 34, PW - 30, PH - 26), _p(250))
    f = skia.Font(skia.Typeface.MakeFromFile('fonts/Inter-SemiBold.ttf'), 20); c.drawString('1 µm', PW - 100, PH - 42, f, _p(250))

def _gbm_top(x): return 184 + 6 * math.sin(x / 52) + 2.5 * math.sin(x / 17 + 1)
def _gbm_bot(x): return 228 + 8 * math.sin(x / 46 + 1.3) + 3 * math.sin(x / 13)

def psgn(with_hump):
    surf = skia.Surface(PW, PH); c = surf.getCanvas(); c.clear(_g(200)); rnd = random.Random(11)
    lumen = skia.Path(); lumen.moveTo(0, 0); lumen.lineTo(PW, 0)
    for x in range(PW, -10, -10): lumen.lineTo(x, _gbm_top(x) - 12)
    lumen.close(); c.drawPath(lumen, _p(214))
    _speckle(c, lumen, rnd, 220, 195, 235, 1, 3, (0, 0, PW, 180))
    rbc = _wobbly(170, 72, 132, 52, 1, amp=0.05); c.drawPath(rbc, _p(70, blur=2)); c.drawPath(_wobbly(170, 72, 100, 30, 2, amp=0.06), _p(84, blur=8))
    # endothelium: thin, fenestrated
    x = -8
    while x < PW:
        w = rnd.uniform(18, 34)
        e = skia.Path(); e.moveTo(x, _gbm_top(x) - 9)
        for xx in range(int(x), int(x + w), 4): e.lineTo(xx, _gbm_top(xx) - 9 + rnd.uniform(-1, 1))
        c.drawPath(e, _p(64, style='stroke', w=rnd.uniform(5, 8))); x += w + rnd.uniform(5, 9)
    # GBM with uneven thickness; lamina densa slightly darker
    gbm = skia.Path(); gbm.moveTo(0, _gbm_top(0))
    for x in range(0, PW + 10, 6): gbm.lineTo(x, _gbm_top(x))
    for x in range(PW, -10, -6): gbm.lineTo(x, _gbm_bot(x))
    gbm.close(); c.drawPath(gbm, _p(148, blur=1.5))
    dens = skia.Path(); dens.moveTo(0, (_gbm_top(0) + _gbm_bot(0)) / 2)
    for x in range(0, PW + 10, 6): dens.lineTo(x, (_gbm_top(x) * 0.6 + _gbm_bot(x) * 0.4))
    c.drawPath(dens, _p(118, style='stroke', w=14, a=0.6, blur=3))
    _speckle(c, gbm, rnd, 320, 105, 165, 1, 2.2, (0, 170, PW, 245))
    # podocyte cytoplasm with wavy lower edge, nucleus, vesicles
    cy = skia.Path(); cy.moveTo(0, 250)
    for x in range(0, PW + 10, 10): cy.lineTo(x, 250)
    for x in range(PW, -10, -10): cy.lineTo(x, 372 + 14 * math.sin(x / 37) + 6 * math.sin(x / 11))
    cy.close(); c.drawPath(cy, _p(166, blur=2))
    _speckle(c, cy, rnd, 300, 140, 185, 1, 3, (0, 240, PW, 400))
    nuc = _wobbly(335, 440, 130, 62, 4, amp=0.1); c.drawPath(nuc, _p(124, blur=2))
    _speckle(c, nuc, rnd, 220, 60, 115, 2, 5, (190, 370, PW, 500))
    for i in range(16): c.drawCircle(rnd.uniform(10, PW - 10), rnd.uniform(285, 365), rnd.uniform(4, 10), _p(rnd.uniform(195, 215), blur=1))
    # foot processes: irregular, separated by dark slit diaphragms
    x = -6
    while x < PW + 10:
        w = rnd.uniform(26, 42); cx_ = x + w / 2; yb = _gbm_bot(cx_)
        fp = _wobbly(cx_, yb + 18, w / 2 - 2, rnd.uniform(16, 22), int(x) + 50, amp=0.14)
        c.drawPath(fp, _p(rnd.uniform(100, 118), blur=1.2))
        c.drawLine(x + w, yb + 2, x + w, yb + 12, _p(52, style='stroke', w=2.5))          # slit diaphragm
        x += w
    if with_hump:   # big electron-dense subepithelial hump on the urinary side of the GBM; foot processes effaced over it
        cover = _wobbly(212, _gbm_bot(212) + 48, 112, 82, 9, amp=0.07); c.drawPath(cover, _p(158, blur=2))
        hump = skia.Path(); x0, x1 = 132, 292
        hump.moveTo(x0, _gbm_bot(x0) - 4)
        hump.cubicTo(x0 - 4, _gbm_bot(x0) + 70, 168, 344, 214, 342); hump.cubicTo(262, 340, x1 + 6, _gbm_bot(x1) + 66, x1, _gbm_bot(x1) - 4)
        for x in range(x1, x0, -8): hump.lineTo(x, _gbm_bot(x) - 4)
        hump.close()
        c.drawPath(hump, _p(30, blur=1.5)); _speckle(c, hump, rnd, 300, 8, 70, 1.5, 4.5, (120, 220, 310, 350))
    _scalebar(c)
    return _finish(surf, 5 if with_hump else 6)

def iga(with_dep):
    surf = skia.Surface(PW, PH); c = surf.getCanvas(); c.clear(_g(196)); rnd = random.Random(21)
    loops = [(-30, -40, 150), (PW + 30, -40, 150), (-40, PH + 30, 160), (PW + 40, PH + 30, 160)]
    for li, (lx, ly, lr) in enumerate(loops):
        for i in range(46):   # foot processes outside the GBM
            a = i / 46 * 2 * math.pi + rnd.uniform(-0.03, 0.03)
            fp = _wobbly(lx + (lr + 30) * math.cos(a), ly + (lr + 30) * math.sin(a), rnd.uniform(8, 13), rnd.uniform(8, 13), li * 100 + i, amp=0.18)
            c.drawPath(fp, _p(rnd.uniform(100, 120), blur=1))
        for w, v, off in ((22, 150, 8), (8, 120, 6)):
            c.drawCircle(lx, ly, lr + off, _p(v, style='stroke', w=w, blur=1.5))
        c.drawCircle(lx, ly, lr - 6, _p(218))
        for i in range(30):
            a = i / 30 * 2 * math.pi
            c.drawCircle(lx + (lr - 9) * math.cos(a), ly + (lr - 9) * math.sin(a), 3, _p(70))     # endothelium beads
    c.drawPath(_wobbly(40, 20, 70, 32, 77, amp=0.05), _p(72, blur=2))                                 # red cell
    mat = _wobbly(PW / 2, PH / 2, 142, 128, 2, amp=0.16); c.drawPath(mat, _p(172, blur=2))
    _speckle(c, mat, rnd, 700, 140, 200, 1, 2.6, (60, 90, 380, 410))
    for i in range(18):
        a = rnd.uniform(0, 6.28); r_ = rnd.uniform(60, 120)
        c.drawLine(PW / 2 + r_ * math.cos(a), PH / 2 + r_ * math.sin(a), PW / 2 + (r_ + 30) * math.cos(a + 0.3), PH / 2 + (r_ + 30) * math.sin(a + 0.3), _p(150, style='stroke', w=2, a=0.7))
    cell = _wobbly(PW / 2 + 5, PH / 2 + 5, 86, 66, 7, amp=0.12); c.drawPath(cell, _p(150, blur=2))
    _speckle(c, cell, rnd, 200, 130, 175, 1, 3, (130, 170, 310, 330))
    nuc = _wobbly(PW / 2 + 8, PH / 2 + 8, 58, 42, 3, amp=0.14); c.drawPath(nuc, _p(120, blur=2))
    _speckle(c, nuc, rnd, 200, 50, 105, 2, 5, (150, 200, 290, 300))
    c.drawCircle(PW / 2 + 22, PH / 2 + 2, 10, _p(46, blur=1.5))
    if with_dep:    # mesangial / paramesangial electron-dense deposits, clumped and irregular
        for cl, (ca, n) in enumerate(((0.6, 3), (2.0, 2), (3.3, 4), (4.7, 2), (5.6, 3))):
            for j in range(n):
                a = ca + rnd.uniform(-0.28, 0.28); rr = rnd.uniform(92, 128)
                x, y = PW / 2 + rr * math.cos(a), PH / 2 + rr * 0.9 * math.sin(a)
                d = _wobbly(x, y, rnd.uniform(11, 24), rnd.uniform(9, 17), 30 + cl * 10 + j, amp=0.25)
                c.drawPath(d, _p(28, blur=1.5)); _speckle(c, d, rnd, 40, 5, 70, 1, 3, (x - 30, y - 25, x + 30, y + 25))
    _scalebar(c)
    return _finish(surf, 7 if with_dep else 8)

if __name__ == '__main__':
    for nm, img in (('em_psgn0', psgn(False)), ('em_psgn1', psgn(True)), ('em_iga0', iga(False)), ('em_iga1', iga(True))):
        img.save(nm + '.png')
    print('ok')
