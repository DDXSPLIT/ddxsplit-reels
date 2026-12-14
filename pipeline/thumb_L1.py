import skia, math, render_L1 as L
from render_light import hexc, paint, text
W, H = 1920, 1080
surf = skia.Surface(W, H); c = surf.getCanvas()
c.clear(hexc(L.NAVY))
L.SND.trace(c, 9e9, 'as', 120, 890, 1680, 130)
text(c, 'EVERY HEART', 120, 250, 210, hexc('#FFFFFF'), 'anton')
text(c, 'MURMUR', 120, 470, 230, hexc(L.YEL), 'anton')
L.rrect(c, 1180, 300, 1800, 470, 30, L.RED); text(c, 'REAL SOUNDS', 1490, 415, 96, hexc('#FFFFFF'), 'anton', 'center')
text(c, 'explained properly · USMLE Step 1', 124, 590, 64, hexc('#C9D3F0'), 'nbl')
img = surf.makeImageSnapshot().resize(1280, 720)
img.save('thumb_L1.jpg', skia.kJPEG, 92)
