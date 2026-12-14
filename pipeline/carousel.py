"""DDx Split carousel renderer: 1080x1350 notebook-style cheat-sheet slides.
Usage: python3 carousel.py <deck_module> <outdir>   (deck module defines SLIDES = [fn, ...])"""
import sys, os, importlib, skia
import render_light as R
from render_light import hexc, paint
for k, f in (('anton', 'Anton.ttf'), ('nxb', 'Nunito-XB.ttf'), ('nbl', 'Nunito-Black.ttf'), ('nb', 'Nunito-Bold.ttf')):
    R.TF[k] = skia.Typeface.MakeFromFile('fonts/' + f)
import mascots

W, H = 1080, 1350
PAPERC, LINE, MARGIN = '#F6F0DA', '#BFC9D6', '#E3A3A3'
NAVY, RED, INK, YEL, MUTE, WHITE = '#22397A', '#B8332F', '#1E1E24', '#F5B400', '#5F5A66', '#FFFFFF'
ICON = skia.Image.open('icon_ddx_split.png')
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

def font(face, size): return R.font(face, size)
def tw(s, size, face): return font(face, size).measureText(s)
def text(c, s, x, y, size, col, face='nxb', align='left'): return R.text(c, s, x, y, size, hexc(col), face, align)

def rrect(c, l, t, r, b, rad, fill, stroke=None, sw=5):
    rc = skia.Rect.MakeLTRB(l, t, r, b)
    if fill: c.drawRoundRect(rc, rad, rad, paint(hexc(fill)))
    if stroke: c.drawRoundRect(rc, rad, rad, paint(hexc(stroke), 'stroke', sw))

def rich(c, segs, x, y, size, maxw, face='nxb', lh=1.32, col=INK):
    """segs: list of (text, colour or None). Word-wraps; returns y after last line."""
    words = []
    for s, cl in segs:
        for i, wd in enumerate(s.split(' ')):
            if wd: words.append((wd, cl or col))
    f = font(face, size); sp = f.measureText(' ')
    cx = x
    for wd, cl in words:
        w = f.measureText(wd)
        if cx > x and cx + w > x + maxw: cx = x; y += size * lh
        c.drawString(wd, cx, y, f, paint(hexc(cl))); cx += w + sp
    return y + size * lh

def paper(c, n, total):
    c.clear(hexc(PAPERC))
    for y in range(210, H, 62): c.drawLine(0, y, W, y, paint(hexc(LINE, 0.55), 'stroke', 2, cap=False))
    c.drawLine(84, 0, 84, H, paint(hexc(MARGIN, 0.7), 'stroke', 3, cap=False))
    sh = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 900, [skia.Color4f(0, 0, 0, 0).toColor(), skia.Color(90, 70, 30, 40)], [0.6, 1.0])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))
    c.drawImageRect(ICON, skia.Rect.MakeXYWH(40, 44, 64, 64), SAMP)
    text(c, 'DDx SPLIT', 118, 92, 36, NAVY, 'anton')
    rrect(c, W - 150, 50, W - 40, 102, 26, NAVY)
    text(c, f'{n}/{total}', W - 95, 88, 30, WHITE, 'anton', 'center')
    text(c, '@ddxsplit', W - 44, H - 38, 26, MUTE, 'nb', 'right')

def heading(c, kicker, title, col=NAVY, y=200, size=78):
    if kicker: text(c, kicker, 120, y - size - 6, 30, RED, 'anton')
    text(c, title, 120, y, size, col, 'anton')
    c.drawRect(skia.Rect.MakeLTRB(120, y + 18, 120 + min(tw(title, size, 'anton'), 840), y + 26), paint(hexc(YEL)))

def split(c, x, y, s, mood='happy', **kw): mascots.split(c, x, y, s, 0.0, mood, 0.0, **kw)

def render(deck, outdir):
    D = importlib.import_module(deck); os.makedirs(outdir, exist_ok=True)
    n = len(D.SLIDES); out = []
    for i, fn in enumerate(D.SLIDES, 1):
        s = skia.Surface(W, H); c = s.getCanvas(); paper(c, i, n); fn(c)
        p = f'{outdir}/slide{i:02d}.png'; s.makeImageSnapshot().save(p); out.append(p)
    return out

if __name__ == '__main__':
    print('\n'.join(render(sys.argv[1], sys.argv[2])))
