"""'Follow for more' outro: Tyler's line after the payoff, with an end card in the caption zone (recreated)."""
import os, skia
from render_light import hexc, prog, back, eout, paint, text
GAP, LEN = 0.345, 1.35          # pause after the last word, then length of the spoken line + hold
def enabled(): return os.environ.get('OUTRO', '1') != '0'
def timing(speech_end):
    t = round(speech_end + GAP, 3); return t, round(t + LEN, 2)
def draw(c, t, t0, navy, yel):
    k = back(prog(t, t0 - 0.05, t0 + 0.35))
    if k <= 0: return
    c.save(); c.translate(540, 1470); c.scale(k, k)
    c.drawRoundRect(skia.Rect.MakeLTRB(-400, -70, 400, 70), 36, 36, paint(hexc(navy)))
    c.drawRoundRect(skia.Rect.MakeLTRB(-400, -70, 400, 70), 36, 36, paint(hexc(yel), 'stroke', 7))
    text(c, 'FOLLOW FOR MORE', 0, 26, 76, hexc(yel), 'anton', 'center'); c.restore()
    k2 = eout(prog(t, t0 + 0.25, t0 + 0.55))
    if k2 > 0: text(c, '@ddxsplit', 540, 1590, 44, hexc(navy, k2), 'nbl', 'center')
