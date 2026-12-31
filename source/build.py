"""Build the six Readout 52 fonts.

    python3 build.py [outdir]

Solid group:  Regular, Bold, Unlit
Split group:  Split, Split Bold, Split Unlit
All six share the typographic family "Readout 52". Needs fontTools and shapely 2.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from readout52 import *
from cache import load
from shapely import affinity
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

VERSION = '0.2'
UPM, S, SB = 1000, 0.75, 80
ADV = int(W * S) + 2 * SB                     # 700, every glyph
COPYRIGHT = ('Segment layout and original 48-character set from US Patent 2,981,020, '
             '"Alphabetical Read-Out Device", F. P. Brooks, Jr., filed 1956 (expired). '
             'Copyright 2026 The Readout 52 Project Authors.')
DESIGNER = 'Claude (Anthropic), after the 1956 read-out device of Frederick P. Brooks, Jr.'
LICENSE = ('This Font Software is licensed under the SIL Open Font License, Version 1.1. '
           'This license is available with a FAQ at: https://openfontlicense.org')

STYLES = [  # file style, legacy family, legacy subfamily, typographic style, weight class, kind
    ('Regular',    'Readout 52',             'Regular', 'Regular',     400, 'solid'),
    ('Bold',       'Readout 52',             'Bold',    'Bold',        700, 'solid'),
    ('Unlit',      'Readout 52 Unlit',       'Regular', 'Unlit',       100, 'unlit'),
    ('Split',      'Readout 52 Split',       'Regular', 'Split',       400, 'split'),
    ('SplitBold',  'Readout 52 Split',       'Bold',    'Split Bold',  700, 'split'),
    ('SplitUnlit', 'Readout 52 Split Unlit', 'Regular', 'Split Unlit', 100, 'splitunlit'),
]
SW = {'Regular': 44, 'Bold': 80, 'Split': 44, 'SplitBold': 80}
DIGITS = dict(zip('0123456789', 'zero one two three four five six seven eight nine'.split()))
NAMED = {'.': 'period', ',': 'comma', ':': 'colon', ';': 'semicolon', '?': 'question', '!': 'exclam',
         '/': 'slash', '$': 'dollar', '-': 'hyphen', '+': 'plus', '=': 'equal', '\u2022': 'bullet',
         '\u2264': 'lessequal', '\\': 'backslash', '|': 'bar', '_': 'underscore', "'": 'quotesingle',
         '<': 'less', '>': 'greater', '(': 'parenleft', ')': 'parenright', '[': 'bracketleft',
         ']': 'bracketright', '*': 'asterisk', '\u00b0': 'degree', '\u00b1': 'plusminus',
         '\u2260': 'notequal', '\u00a2': 'cent', '\u00a5': 'yen', '\u00d7': 'multiply'}


def glyph_name(c):
    if c in NAMED:
        return NAMED[c]
    if c in DIGITS:
        return DIGITS[c]
    if 'A' <= c <= 'Z':
        return c
    return 'uni%04X' % ord(c)


def to_font(g):
    return affinity.affine_transform(g, [S, 0, 0, -S, SB, H * S]).simplify(0.4)


def outline(g):
    pen = TTGlyphPen(None)
    for p in polys(g):
        p = orient(p, -1.0)
        for ring in [p.exterior, *p.interiors]:
            pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            pen.moveTo(pts[0])
            for q in pts[1:]:
                pen.lineTo(q)
            pen.closePath()
    return pen.glyph()


def composite(name):
    pen = TTGlyphPen({name: None})
    pen.addComponent(name, (1, 0, 0, 1, 0, 0))
    return pen.glyph()


def build(style, D, outdir):
    fstyle, fam1, sub1, tstyle, weight, kind = next(s for s in STYLES if s[0] == style)
    chars = list(BASE)
    names = [glyph_name(c) for c in chars]
    order = ['.notdef', 'space'] + names
    box = Polygon([(40, 0), (680, 0), (680, 960), (40, 960)]).difference(
        Polygon([(90, 50), (630, 50), (630, 910), (90, 910)]))
    glyphs = {'.notdef': outline(to_font(box))}
    if kind in ('unlit', 'splitunlit'):
        grid = (solid_glyph(range(1, 53), 16, ref_sw=44) if kind == 'unlit'
                else unary_union(list(D['unlit'].values())))
        order.append('grid')
        glyphs['grid'] = outline(to_font(grid))
        for n in ['space'] + names:
            glyphs[n] = composite('grid')
    else:
        glyphs['space'] = TTGlyphPen(None).glyph()
        for c, n in zip(chars, names):
            if kind == 'solid':
                g = solid_glyph(BASE[c], SW[style])
            else:
                g = unary_union(list(D['regular' if style == 'Split' else 'bold'][c].values()))
            glyphs[n] = outline(to_font(g))
    cmap = {32: 'space', 0xA0: 'space'}
    for c, n in zip(chars, names):
        cmap[ord(c)] = n
    for cp, base in ALIASES.items():
        cmap[cp] = glyph_name(base)

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    glyf = fb.font['glyf']
    metrics = {}
    for n in order:
        gl = glyf[n]
        gl.recalcBounds(glyf)
        metrics[n] = (ADV, gl.xMin if gl.numberOfContours else 0)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    ps = 'Readout52-' + fstyle
    fb.setupNameTable({
        'copyright': COPYRIGHT,
        'familyName': fam1, 'styleName': sub1,
        'uniqueFontIdentifier': '%s;%s' % (VERSION, ps),
        'fullName': 'Readout 52 ' + tstyle, 'psName': ps, 'version': 'Version ' + VERSION,
        'designer': DESIGNER, 'licenseDescription': LICENSE,
        'licenseInfoURL': 'https://openfontlicense.org',
        'typographicFamily': 'Readout 52', 'typographicSubfamily': tstyle,
        'description': ('52-segment display face after F. P. Brooks, Jr.\'s 1956 read-out device. '
                        + {'solid': 'Segments drawn joined.', 'split': 'Segments drawn apart, with gaps.',
                           'unlit': 'Every glyph is the full unlit grid, for layering under Regular or Bold.',
                           'splitunlit': 'Every glyph is the full unlit split grid, for layering under Split or Split Bold.'}[kind]),
    })
    bold = sub1 == 'Bold'
    fb.setupOS2(sTypoAscender=800, sTypoDescender=-200, sTypoLineGap=0, usWinAscent=850, usWinDescent=200,
                sxHeight=720, sCapHeight=720, achVendID='NONE', fsType=0, usWeightClass=weight,
                xAvgCharWidth=ADV, fsSelection=(0x20 if bold else 0x40) | 0x80)
    fb.setupPost(isFixedPitch=1, underlinePosition=-100, underlineThickness=int(SW.get(style, 44) * S))
    fb.font['head'].macStyle = 1 if bold else 0
    fb.font['OS/2'].version = 4
    path = os.path.join(outdir, ps + '.ttf')
    fb.save(path)
    return path, len(order), len(cmap)


if __name__ == '__main__':
    outdir = sys.argv[1] if len(sys.argv) > 1 else 'fonts'
    os.makedirs(outdir, exist_ok=True)
    D = load()
    for s in STYLES:
        print(*build(s[0], D, outdir))
