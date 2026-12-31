"""Segment map and per-glyph segment table.  python3 chart.py [fontdir]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from readout52 import *
from PIL import Image, ImageDraw, ImageFont
FD = sys.argv[1] if len(sys.argv) > 1 else 'fonts'
G = (110, 255, 140); BG = (4, 9, 5); GREY = (150, 170, 150); AMB = (255, 176, 0)
rows = (len(BASE) + 3) // 4
img = Image.new('RGB', (2400, max(1320, 160 + rows * 46)), BG); d = ImageDraw.Draw(img)
lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 26)
small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 18)
nf = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 19)
reg = ImageFont.truetype(os.path.join(FD, 'Readout52-Regular.ttf'), 34)
d.text((60, 40), 'READOUT 52  /  the 52 segments (patent numbering) and the segments each glyph lights', font=lab, fill=GREY)
ox, oy, sc = 80, 120, 0.8
def poly(g, fill):
    for p in polys(g):
        d.polygon([(ox + x * sc, oy + y * sc) for x, y in p.exterior.coords], fill=fill)
        for r in p.interiors:
            d.polygon([(ox + x * sc, oy + y * sc) for x, y in r.coords], fill=BG)
poly(solid_glyph(range(1, 53), 6), (60, 120, 70))
for n in range(1, 53):
    sg = SEG[n]
    if isinstance(sg, str):
        p = special_shape(n, 6).centroid; dx = -46 if n == 46 else 16
    elif n in (29, 31):
        p = LineString(sg).interpolate(0.5, normalized=True); dx = -36 if n == 29 else 8
    else:
        p = LineString(sg).interpolate({49: 0.3, 50: 0.3, 24: 0.35, 6: 0.3}.get(n, 0.5), normalized=True); dx = 4
    d.text((ox + p.x * sc + dx, oy + p.y * sc - 10), str(n), font=nf, fill=AMB)
d.text((60, oy + H * sc + 130), 'Split cut of 6 and 9 drops repeated strokes:', font=small, fill=GREY)
for i, (c, segs) in enumerate(SPLIT_OVERRIDES.items()):
    d.text((60, oy + H * sc + 160 + 30 * i), '%s  %s' % (c, ','.join(map(str, segs))), font=small, fill=GREY)
tx, ty, colw = 700, 120, 425
for i, (c, segs) in enumerate(BASE.items()):
    cx = tx + (i // rows) * colw; cy = ty + (i % rows) * 46
    d.text((cx, cy), c, font=reg, fill=G)
    d.text((cx + 40, cy + 8), ','.join(map(str, segs)), font=small, fill=GREY)
img.save('Readout52-segments.png'); print(img.size)
