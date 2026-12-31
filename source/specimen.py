"""Render the Readout 52 specimen from the built fonts.  python3 specimen.py [fontdir] [old_v01_regular.ttf]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
FD = sys.argv[1] if len(sys.argv) > 1 else 'fonts'
OLD = sys.argv[2] if len(sys.argv) > 2 else None
G = (110, 255, 140); DIM = (30, 64, 35); BG = (4, 9, 5); GREY = (150, 170, 150); AMB = (255, 176, 0); ADIM = (58, 40, 6)
img = Image.new('RGB', (2400, 3020), BG); d = ImageDraw.Draw(img)
lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 26)
_cache = {}
def F(style, size, path=None):
    key = (path or style, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path or os.path.join(FD, 'Readout52-%s.ttf' % style), size)
    return _cache[key]
def lay(x, y, t, size, lit='Regular', under='Unlit', col=G, dim=DIM):
    if under:
        d.text((x, y), t, font=F(under, size), fill=dim)
    d.text((x, y), t, font=F(lit, size), fill=col)
def label(y, t, x=60):
    d.text((x, y), t, font=lab, fill=GREY)

label(36, 'READOUT 52  /  after US Patent 2,981,020, F. P. Brooks, Jr., filed Aug 30 1956  /  version 0.2')
lay(60, 100, 'READOUT 52', 150, 'Regular', 'Unlit')
lay(1230, 100, 'READOUT 52', 150, 'Split', 'SplitUnlit')
label(290, 'Solid: Regular over Unlit', 60); label(290, 'Split: Split over Split Unlit', 1230)

y = 360
label(y, 'SOLID GROUP   Regular over Unlit, then Bold (amber)'); y += 50
lay(60, y, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 80); y += 100
lay(60, y, '0123456789 .,:;?!/$-+=\u2022\u2264', 80); y += 100
lay(60, y, 'DEFCON 2: LAUNCH AUTHORIZED?', 80, 'Bold', 'Unlit', AMB, ADIM); y += 130

label(y, 'SPLIT GROUP   Split over Split Unlit, then Split Bold (amber)'); y += 50
lay(60, y, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 80, 'Split', 'SplitUnlit'); y += 100
lay(60, y, '0123456789 .,:;?!/$-+=\u2022\u2264', 80, 'Split', 'SplitUnlit'); y += 100
lay(60, y, 'DEFCON 2: LAUNCH AUTHORIZED?', 80, 'SplitBold', 'SplitUnlit', AMB, ADIM); y += 140

label(y, 'FIXED IN 0.2   G  J  $  and the slashed zero:   0.1   ->   0.2 Regular   ->   0.2 Split'); y += 50
if OLD:
    d.text((60, y), 'GJ$0', font=F(None, 150, OLD), fill=(90, 150, 100))
lay(560, y, 'GJ$0', 150, 'Regular', 'Unlit')
lay(1060, y, 'GJ$0', 150, 'Split', 'SplitUnlit')
lay(1560, y, 'GJ$0', 150, 'SplitBold', 'SplitUnlit', AMB, ADIM)
y += 200

label(y, 'ADDED FROM THE SAME 52 SEGMENTS   symbols, Greek, Cyrillic (Regular, then Split)'); y += 50
for lit, under in (('Regular', 'Unlit'), ('Split', 'SplitUnlit')):
    lay(60, y, "\\|_'<>()[]*\u00b0\u00b1\u2260\u00a2\u00a5\u00d7\u25b3\u25bd\u25c1\u25b7\u25a1\u2612", 72, lit, under); y += 90
for lit, under in (('Regular', 'Unlit'), ('Split', 'SplitUnlit')):
    lay(60, y, '\u0393\u0394\u0398\u039b\u039e\u03a0\u03a3\u03a6\u03a8  \u0411\u0414\u0416\u0418\u0419\u041b\u0423\u0426\u0427\u0428\u0429\u042a\u042b\u042c\u042d\u042e\u042f\u0404', 72, lit, under); y += 90
lay(60, y, '\u0421\u041e\u0412\u0415\u0422\u0421\u041a\u0418\u0419 \u0421\u041e\u042e\u0417  \u0394T=15\u00b0', 72, 'Bold', 'Unlit', AMB, ADIM); y += 90
lay(60, y, '\u0421\u041e\u0412\u0415\u0422\u0421\u041a\u0418\u0419 \u0421\u041e\u042e\u0417  \u0394T=15\u00b0', 72, 'SplitBold', 'SplitUnlit', AMB, ADIM); y += 130

label(y, 'SMALL SIZES (px)   Regular | Split'); y += 50
for s in (12, 16, 20, 24, 32, 48):
    label(y + s // 3, '%2d' % s)
    d.text((140, y), 'THE QUICK BROWN FOX 0123456789', font=F('Regular', s), fill=G)
    d.text((1260, y), 'THE QUICK BROWN FOX 0123456789', font=F('Split', s), fill=G)
    y += int(s * 1.4) + 22
img = img.crop((0, 0, 2400, y + 30))
img.save('Readout52-specimen.png'); print(img.size)
