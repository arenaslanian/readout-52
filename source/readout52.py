"""Readout 52: glyph geometry and shape builders.

Segment layout and the original character table come from US Patent 2,981,020
(F. P. Brooks, Jr., "Alphabetical Read-Out Device", filed 30 Aug 1956).
Cell: 720 wide x 960 tall, y grows downward. Strokes are monoline.

Two constructions share the same segments:
  solid: every lit segment is a round-capped stroke; strokes merge where they meet.
  split: every lit segment is its own piece. Where segments meet, the junction is
         divided between them (nearest-centreline partition) and a gap is cut along
         the dividing lines, like a real segmented display.
"""
import math
import shapely
from shapely.geometry import LineString, Point, MultiPoint, box
from shapely.ops import unary_union

W, H = 720, 960
XL, XC, XR = 120, 360, 600      # inset stems and centre line
YM, YL = 480, 720               # middle bar, lower bar (= lower circle centre)
R = 240                         # figure-eight circle radius
DOT_R = 30
E_SPLIT = 45                    # oval right side breaks into 30/31/32 at 45 degrees from 12 and 6


def arc(cx, cy, rx, ry, a0, a1):
    """Clock angles in degrees: 0 = 12 o'clock, increasing clockwise."""
    n = max(12, int(abs(a1 - a0)))
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.sin(a), cy - ry * math.cos(a)))
    return pts


X23 = XL + (W - XL) * (YL - YM) / (H - YM)      # 420: where 23 becomes 24
X48 = XC - XC * (YL / H)                        # 90: where 48 becomes 51

SEG = {
    # Plate 114 (Fig. 5A): outer rectangle
    1: [(0, 0), (0, H)],
    2: [(0, 0), (XL, 0)], 3: [(XL, 0), (XC, 0)], 4: [(XC, 0), (XR, 0)], 5: [(XR, 0), (W, 0)],
    6: [(W, 0), (W, H)],
    7: [(W, H), (XR, H)], 8: [(XR, H), (XC, H)], 9: [(XC, H), (XL, H)], 10: [(XL, H), (0, H)],
    # Plate 115 (Fig. 5B): centre stem, right inset stem, middle bar
    11: [(XC, 0), (XC, 240)], 52: [(XC, 240), (XC, YM)], 12: [(XC, YM), (XC, YL)], 13: [(XC, YL), (XC, H)],
    14: [(XR, 0), (XR, YM)], 15: [(XR, YM), (XR, YL)], 16: [(XR, YL), (XR, H)],
    17: [(XL, YM), (XC, YM)], 18: [(XC, YM), (XR, YM)],
    # Plate 116 (Fig. 5C): left inset stem, K arms, lower bar, dots
    19: [(XL, 0), (XL, YM)], 20: [(XL, YM), (XL, YL)], 21: [(XL, YL), (XL, H)],
    22: [(XL, YM), (W, 0)],
    23: [(XL, YM), (X23, YL)], 24: [(X23, YL), (W, H)],
    25: [(XL, YL), (XC, YL)], 26: [(XC, YL), (XR, YL)],
    27: 'dot_mid', 28: 'dot_low',
    # Plate 117 (Fig. 5D): full-cell oval
    29: arc(XC, H / 2, W / 2, H / 2, 180, 360),
    30: arc(XC, H / 2, W / 2, H / 2, 0, E_SPLIT),
    31: arc(XC, H / 2, W / 2, H / 2, E_SPLIT, 180 - E_SPLIT),
    32: arc(XC, H / 2, W / 2, H / 2, 180 - E_SPLIT, 180),
    # Plate 118 (Fig. 5E): figure eight
    34: arc(XC, R, R, R, 270, 360), 35: arc(XC, R, R, R, 0, 90),
    36: arc(XC, R, R, R, 90, 180), 33: arc(XC, R, R, R, 180, 270),
    38: arc(XC, YL, R, R, 0, 90), 39: arc(XC, YL, R, R, 90, 180),
    40: arc(XC, YL, R, R, 180, 225), 41: arc(XC, YL, R, R, 225, 270),
    37: arc(XC, YL, R, R, 270, 360),
    # Plate 119 (Fig. 5F): X diagonals and comma
    42: [(0, 0), (XC, YM)], 43: [(W, 0), (XC, YM)],
    44: [(XC, YM), (0, H)], 45: [(XC, YM), (W, H)],
    46: 'comma',
    # Plate 120 (Fig. 5G): A / V legs
    47: [(0, 0), (XC, H)], 50: [(XC, H), (W, 0)],
    48: [(XC, 0), (X48, YL)], 51: [(X48, YL), (0, H)],
    49: [(XC, 0), (W, H)],
}
assert sorted(SEG) == list(range(1, 53))
SPECIAL = {27, 28, 46}

# ---------------------------------------------------------------------------
# Character tables
# ---------------------------------------------------------------------------
# Transcribed from US 2,981,020, column 3 ("Elements used").
PATENT = {
    'A': [25, 26, 48, 49, 51], 'B': [3, 9, 17, 19, 20, 21, 35, 36, 38, 39],
    'C': [29, 30, 32], 'D': [3, 9, 19, 20, 21, 30, 31, 32],
    'E': [3, 4, 8, 9, 19, 20, 21, 17], 'F': [3, 4, 17, 19, 20, 21],
    'G': [18, 29, 39], 'H': [14, 15, 16, 17, 18, 19, 20, 21],
    'I': [11, 12, 13, 52], 'J': [14, 15, 16, 39, 40, 41],
    'K': [19, 20, 21, 22, 23, 24], 'L': [8, 9, 19, 20, 21],
    'M': [1, 6, 42, 43], 'N': [1, 6, 42, 45], 'O': [29, 30, 31, 32],
    'P': [3, 17, 19, 20, 21, 35, 36], 'Q': [29, 30, 31, 32, 24],
    'R': [19, 20, 21, 3, 35, 36, 17, 23, 24], 'S': [33, 34, 35, 38, 39, 40],
    'T': [2, 3, 4, 5, 11, 12, 13, 52], 'U': [14, 15, 19, 20, 39, 40, 41],
    'V': [47, 50], 'W': [1, 6, 44, 45], 'X': [42, 43, 44, 45],
    'Y': [12, 13, 42, 43], 'Z': [2, 3, 4, 5, 7, 8, 9, 10, 43, 44],
    '0': [29, 30, 31, 32], '1': [3, 8, 9, 11, 12, 13, 52],
    '2': [8, 34, 35, 36, 37, 40, 41], '3': [34, 35, 36, 38, 39, 40],
    '4': [11, 12, 13, 25, 26, 48, 52], '5': [3, 4, 17, 19, 38, 39, 40],
    '6': [29, 35, 37, 38, 39, 40, 41], '7': [3, 4, 5, 50],
    '8': [33, 34, 35, 36, 37, 38, 39, 40, 41], '9': [30, 31, 32, 33, 34, 35, 36, 40],
    '.': [28], ',': [46], ':': [27, 28], ';': [27, 46], '?': [12, 28, 34, 35, 36],
    '!': [11, 12, 52, 28], '/': [43, 44], '$': [11, 52, 12, 13, 34, 35, 38, 39, 40],
    '-': [17, 18], '+': [12, 52, 17, 18], '=': [17, 18, 25, 26],
    '\u2022': [27], '\u2264': [22, 25, 26, 17, 18],
}

# Revisions asked for by Ara (2026-12-31).
REVISED = {
    'G': [15, 18, 29, 30, 39],                       # top arm (30) and a stem (15) joining bar to bowl
    'J': [14, 15, 39, 40, 41],                       # no stem below the hook (16 dropped)
    '$': [11, 52, 12, 13, 33, 34, 35, 38, 39, 40],   # full S (33 added) behind the stem
    '0': [29, 30, 31, 32, 43, 44],                   # slashed zero, so it differs from O
}

# Characters added from the same 52 segments (not in the patent).
ADDED = {
    '\\': [42, 45], '|': [11, 52, 12, 13], '_': [7, 8, 9, 10], "'": [11],
    '<': [43, 45], '>': [42, 44], '(': [29], ')': [30, 31, 32],
    '[': [3, 9, 19, 20, 21], ']': [4, 8, 14, 15, 16],
    '*': [42, 43, 44, 45, 11, 52, 12, 13, 17, 18],
    '\u00b0': [33, 34, 35, 36],                                 # degree
    '\u00b1': [52, 12, 17, 18, 8, 9],                           # plus-minus
    '\u2260': [17, 18, 25, 26, 43, 44],                         # not equal
    '\u00a2': [29, 30, 32, 11, 52, 12, 13],                     # cent
    '\u00a5': [12, 13, 42, 43, 17, 18, 25, 26],                 # yen
    '\u00d7': [42, 43, 44, 45],                                 # multiply
    '\u25b3': [48, 51, 49, 7, 8, 9, 10],                        # white up triangle
    '\u25bd': [2, 3, 4, 5, 47, 50],                             # white down triangle
    '\u25c1': [43, 45, 6],                                      # white left triangle
    '\u25b7': [42, 44, 1],                                      # white right triangle
    '\u25a1': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],                  # white square
    '\u2612': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 42, 43, 44, 45],  # ballot box with X
}

# Greek capitals that differ from Latin ones.
GREEK = {
    '\u0393': [3, 4, 19, 20, 21],                       # Gamma
    '\u0394': [48, 51, 49, 7, 8, 9, 10],                # Delta
    '\u0398': [29, 30, 31, 32, 17, 18],                 # Theta
    '\u039b': [48, 51, 49],                             # Lambda
    '\u039e': [3, 4, 17, 18, 8, 9],                     # Xi
    '\u03a0': [3, 4, 19, 20, 21, 14, 15, 16],           # Pi
    '\u03a3': [2, 3, 4, 5, 42, 44, 7, 8, 9, 10],        # Sigma
    '\u03a6': [29, 30, 31, 32, 11, 52, 12, 13],         # Phi
    '\u03a8': [19, 14, 17, 18, 11, 52, 12, 13],         # Psi
}

# Cyrillic capitals that differ from Latin and Greek ones.
CYRILLIC = {
    '\u0411': [3, 4, 19, 20, 21, 17, 38, 39, 9],                    # Be
    '\u0414': [4, 48, 51, 14, 15, 16, 7, 8, 9, 10],                 # De
    '\u0416': [42, 43, 44, 45, 11, 52, 12, 13],                     # Zhe
    '\u0418': [1, 6, 43, 44],                                       # I
    '\u0419': [1, 6, 43, 44, 11],                                   # Short I (tick stands in for the breve)
    '\u041b': [4, 48, 51, 14, 15, 16],                              # El
    '\u0423': [42, 43, 44],                                         # U
    '\u0426': [19, 20, 21, 14, 15, 16, 7, 8, 9],                    # Tse
    '\u0427': [19, 17, 18, 14, 15, 16],                             # Che
    '\u0428': [19, 20, 21, 11, 52, 12, 13, 14, 15, 16, 8, 9],       # Sha
    '\u0429': [19, 20, 21, 11, 52, 12, 13, 14, 15, 16, 7, 8, 9],    # Shcha
    '\u042a': [2, 19, 20, 21, 17, 38, 39, 9],                       # Hard sign
    '\u042b': [19, 20, 21, 17, 38, 39, 9, 6],                       # Yeru
    '\u042c': [19, 20, 21, 17, 38, 39, 9],                          # Soft sign
    '\u042d': [30, 31, 32, 18],                                     # E
    '\u042e': [19, 20, 21, 17, 11, 52, 12, 13, 30, 31, 32],         # Yu
    '\u042f': [4, 14, 15, 16, 18, 33, 34, 44],                      # Ya
    '\u0404': [29, 30, 32, 17],                                     # Ukrainian Ie
}

BASE = dict(PATENT)
BASE.update(REVISED)
BASE.update(ADDED)
BASE.update(GREEK)
BASE.update(CYRILLIC)


def _aliases():
    """Extra code points drawn with an existing glyph: {code point: base character}."""
    a = {}
    for c in list(BASE):
        if c.isalpha() and c.lower() != c and len(c.lower()) == 1:
            a[ord(c.lower())] = c
    look = {  # Greek and Cyrillic letters that look like Latin ones (or like each other)
        'A': '\u0391\u0410', 'B': '\u0392\u0412', 'E': '\u0395\u0415\u0401', 'Z': '\u0396', 'H': '\u0397\u041d',
        'I': '\u0399\u0406', 'K': '\u039a\u041a', 'M': '\u039c\u041c', 'N': '\u039d', 'O': '\u039f\u041e',
        'P': '\u03a1\u0420', 'T': '\u03a4\u0422', 'Y': '\u03a5', 'X': '\u03a7\u0425', 'C': '\u0421', 'J': '\u0408',
        'S': '\u0405', '3': '\u0417', '\u0393': '\u0413', '\u03a0': '\u041f', '\u03a6': '\u0424',
        '0': '\u00d8', '\u2022': '\u00b7', '-': '\u2010\u2013\u2014\u2212', "'": '\u2018\u2019',
        '\u0394': '\u2206', '\u03a3': '\u2211', '\u03a0': '\u220f', '\u25a1': '\u2610', '/': '\u2215',
    }
    for base, extra in look.items():
        for ch in extra:
            a[ord(ch)] = base
            low = ch.lower()
            if low != ch and len(low) == 1 and ord(low) not in a and ord(low) != ord(ch):
                a[ord(low)] = base
    a[0x03C2] = '\u03a3'   # final sigma
    a[0x00F8] = '0'
    a.pop(0x00B5, None)
    for cp in list(a):
        if chr(cp) in BASE:
            del a[cp]
    return a


ALIASES = _aliases()

# In the split construction two segments may not share a start point and direction
# (they would be sliced lengthwise). 6 and 9 carry such duplicates in the patent:
# the oval already draws the stroke that 40+41 (in 6) and 35 (in 9) repeat.
SPLIT_OVERRIDES = {
    '6': [29, 35, 37, 38, 39],
    '9': [30, 31, 32, 33, 34, 36, 40],
}


# ---------------------------------------------------------------------------
# Shapes
# ---------------------------------------------------------------------------
def polys(g):
    if g.is_empty:
        return []
    if g.geom_type == 'Polygon':
        return [g]
    if hasattr(g, 'geoms'):
        out = []
        for x in g.geoms:
            out += polys(x)
        return out
    return []


UNLIT_DOT_R = 18   # small enough that any lit stroke passing over a dot covers it


def special_shape(n, sw, ref_sw=None):
    """Dots and comma. With ref_sw set (the Unlit layer), the dot is drawn small and placed
    where the ref_sw weight puts it, so it sits concentric with the lit dots."""
    r = DOT_R + sw / 2 if ref_sw is None else UNLIT_DOT_R
    if n == 27:
        return Point(XC, YM).buffer(r, quad_segs=16)
    cy = H - DOT_R - (sw if ref_sw is None else ref_sw) / 2 - 20
    head = Point(XC, cy).buffer(r, quad_segs=16)
    if n == 28:
        return head
    tail = LineString([(XC + DOT_R * 0.7, cy), (XC + DOT_R * 0.4, H + 40), (XC - 50, H + 110)]).buffer(
        sw / 2, quad_segs=8)
    return head.union(tail)


def solid_segment(n, sw, ref_sw=None):
    if n in SPECIAL:
        return special_shape(n, sw, ref_sw)
    return LineString(SEG[n]).buffer(sw / 2, quad_segs=16, cap_style='round', join_style='round')


def solid_glyph(segs, sw, ref_sw=None):
    return unary_union([solid_segment(n, sw, ref_sw) for n in segs])


def _unit(v):
    d = math.hypot(v[0], v[1])
    return (v[0] / d, v[1] / d)


def seg_ends(n):
    """[(point, outward unit direction)] for the start and the end of segment n."""
    p = SEG[n]
    return [(p[0], _unit((p[0][0] - p[1][0], p[0][1] - p[1][1]))),
            (p[-1], _unit((p[-1][0] - p[-2][0], p[-1][1] - p[-2][1])))]


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def capped_stroke(n, sw, caps):
    """Stroke of segment n; caps[k] is 'round' or 'square' for start (0) and end (1)."""
    hw = sw / 2
    pts = list(SEG[n])
    (s, us), (e, ue) = seg_ends(n)
    if caps[0] == 'square':
        pts.insert(0, (s[0] + us[0] * hw, s[1] + us[1] * hw))
    if caps[1] == 'square':
        pts.append((e[0] + ue[0] * hw, e[1] + ue[1] * hw))
    g = LineString(pts).buffer(hw, quad_segs=16, cap_style='flat', join_style='round')
    for k, (p, _) in enumerate(seg_ends(n)):
        if caps[k] == 'round':
            g = g.union(Point(p).buffer(hw, quad_segs=16))
    return g


def _territories(members, P, Rs, step=2.0):
    """Nearest-centreline partition around junction P among (segment, end) members."""
    pts, lab = [], []
    for n, k in members:
        line = LineString(SEG[n])
        L = line.length
        t = step / 2
        while t <= L:
            q = line.interpolate(t if k == 0 else L - t)
            dq = math.hypot(q.x - P[0], q.y - P[1])
            if dq > Rs:
                break
            pts.append((q.x, q.y))
            lab.append(n)
            t += step
    # a tiny deterministic jitter keeps GEOS away from degenerate (collinear) Voronoi input
    pts = [(x + 1e-3 * math.sin(i * 12.9898), y + 1e-3 * math.cos(i * 78.233)) for i, (x, y) in enumerate(pts)]
    env = box(P[0] - 3 * Rs, P[1] - 3 * Rs, P[0] + 3 * Rs, P[1] + 3 * Rs)
    cells = shapely.voronoi_polygons(MultiPoint(pts), extend_to=env, ordered=True)
    terr = {}
    for cell, n in zip(cells.geoms, lab):
        if not cell.is_valid:
            cell = shapely.make_valid(cell)
        terr.setdefault(n, []).append(cell)
    out = {}
    for n, c in terr.items():
        g = shapely.union_all(c, grid_size=0.01)
        out[n] = shapely.make_valid(g).simplify(0.25)
    return out


def _prio(n):
    """Axis-aligned straight segments outrank diagonals and arcs at narrow junctions."""
    p = SEG[n]
    if len(p) == 2 and (abs(p[0][0] - p[1][0]) < 1e-9 or abs(p[0][1] - p[1][1]) < 1e-9):
        return 2
    return 1


def _heading(n, k, d=60.0):
    """Direction from the junction end (k) into segment n, measured over the first d units."""
    line = LineString(SEG[n])
    L = line.length
    q = line.interpolate(min(d, L) if k == 0 else L - min(d, L))
    P = SEG[n][0] if k == 0 else SEG[n][-1]
    return _unit((q.x - P[0], q.y - P[1]))


NARROW_DEG = 60.0


def split_pieces(segs, sw, gap, report=None, prio=None):
    """Per-segment ink for the split construction. Returns {segment: geometry}.

    prio: optional {segment: rank} overriding _prio for this glyph (e.g. arrow shafts give way to the head).
    """
    rank = lambda n: (prio or {}).get(n, _prio(n))
    lines = [n for n in segs if n not in SPECIAL]
    geom = {n: LineString(SEG[n]) for n in lines}
    reach = sw + gap
    ends = []
    for n in lines:
        for k, (p, u) in enumerate(seg_ends(n)):
            ends.append({'n': n, 'k': k, 'p': p, 'u': u})

    # 1. exact junctions: endpoints that coincide
    clusters = []
    for i, e in enumerate(ends):
        for c in clusters:
            if any(_dist(e['p'], ends[j]['p']) < 1.0 for j in c):
                c.append(i)
                break
        else:
            clusters.append([i])
    in_junction = {i for c in clusters if len(c) >= 2 for i in c}

    caps = {n: ['round', 'round'] for n in lines}
    junctions, tees, lone_free = [], [], []
    for c in clusters:
        if len(c) >= 2:
            members = [(ends[i]['n'], ends[i]['k']) for i in c]
            P = ends[c[0]]['p']
            # narrow pairs with unequal rank: the lower-ranked one is trimmed against the other
            narrow = set()
            for x in range(len(members)):
                for y in range(x + 1, len(members)):
                    (na, ka), (nb, kb) = members[x], members[y]
                    ha, hb = _heading(na, ka), _heading(nb, kb)
                    ang = math.degrees(math.acos(max(-1.0, min(1.0, ha[0] * hb[0] + ha[1] * hb[1]))))
                    if ang < NARROW_DEG and rank(na) != rank(nb):
                        hi, lo = (na, nb) if rank(na) > rank(nb) else (nb, na)
                        narrow.add((hi, lo))
            for n, k in members:
                partners = [m for m, _ in members if m != n and (n, m) not in narrow and (m, n) not in narrow]
                caps[n][k] = 'square' if (partners or any(lo == n for _, lo in narrow)) else 'round'
            junctions.append((P, members, narrow))
            continue
        # 2. lone ends: T contact when the end runs into the side of another lit segment
        i = c[0]
        e = ends[i]
        contacts = []
        for m in lines:
            if m == e['n']:
                continue
            if geom[m].distance(Point(e['p'])) >= reach:
                continue
            t = geom[m].project(Point(e['p']))
            q = geom[m].interpolate(t)
            ahead = (q.x - e['p'][0]) * e['u'][0] + (q.y - e['p'][1]) * e['u'][1]
            if ahead < -0.25 * sw:
                continue
            interior = 1.0 < t < geom[m].length - 1.0
            at_joint = any(ends[j]['n'] == m and _dist(ends[j]['p'], (q.x, q.y)) < 1.0 and j in in_junction
                           for j in range(len(ends)))
            if interior or at_joint:
                contacts.append(m)
        if contacts:
            caps[e['n']][e['k']] = 'square'
            tees.append((e, contacts))
        else:
            lone_free.append(i)
    # 3. fallback: two free ends that nearly touch become a shared junction
    for a in lone_free:
        for b in lone_free:
            if a < b and ends[a]['n'] != ends[b]['n'] and _dist(ends[a]['p'], ends[b]['p']) < reach:
                ea, eb = ends[a], ends[b]
                caps[ea['n']][ea['k']] = caps[eb['n']][eb['k']] = 'square'
                P = ((ea['p'][0] + eb['p'][0]) / 2, (ea['p'][1] + eb['p'][1]) / 2)
                junctions.append((P, [(ea['n'], ea['k']), (eb['n'], eb['k'])], set()))

    ink = {n: capped_stroke(n, sw, caps[n]) for n in lines}
    Rc = 2.0 * reach + 20
    RT = 3.0 * reach + 100
    for P, members, narrow in junctions:
        terr = _territories(members, P, Rc + 140)
        disc = Point(P).buffer(Rc, quad_segs=32)
        for n, k in members:
            others = [t for m, t in terr.items()
                      if m != n and (n, m) not in narrow and (m, n) not in narrow]
            if others:
                o = shapely.union_all(others, grid_size=0.01)
                ink[n] = ink[n].difference(o.buffer(gap / 2, quad_segs=8).intersection(disc))
        tdisc = Point(P).buffer(RT, quad_segs=32)
        for hi, lo in narrow:
            ink[lo] = ink[lo].difference(geom[hi].buffer(sw / 2 + gap, quad_segs=16).intersection(tdisc))
    for e, contacts in tees:
        disc = Point(e['p']).buffer(RT, quad_segs=32)
        for m in contacts:
            cut = geom[m].buffer(sw / 2 + gap, quad_segs=16).intersection(disc)
            ink[e['n']] = ink[e['n']].difference(cut)
    r = 0.15 * sw
    out = {}
    for n, g in ink.items():
        g = g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)
        keep = [p for p in polys(g) if p.area >= 0.6 * sw * sw]
        out[n] = unary_union(keep) if keep else g
    for n in segs:
        if n in SPECIAL:
            out[n] = special_shape(n, sw)
    if report is not None:
        report.append({'junctions': [(tuple(round(v) for v in P), [m for m, _ in mem], sorted(nar))
                                     for P, mem, nar in junctions],
                       'tees': [(e['n'], e['k'], c) for e, c in tees]})
    return out


def split_glyph(segs, sw, gap, prio=None):
    return unary_union(list(split_pieces(segs, sw, gap, prio=prio).values()))


# ---------------------------------------------------------------------------
# Split Unlit layer
# ---------------------------------------------------------------------------
def split_unlit_pieces(lit, sw_u=16):
    """Thin pieces for the Split Unlit layer, one per line segment.

    lit: [(pieces_by_char, margin)], where pieces_by_char is {char: {segment: geometry}} from
    split_pieces at one weight, and margin is how far inside that weight's lit piece the unlit
    piece must stay. Each unlit piece is the intersection of its lit pieces (shrunk by margin)
    across every glyph that lights it, so a lit segment always covers its unlit one, and every
    junction that some glyph splits shows as a gap in the unlit layer too.

    The dots and comma are left out: in the split cut they would show through the gaps at the
    centre and at the foot of the stem.
    """
    cont = {}
    for pieces_by_char, margin in lit:
        for pieces in pieces_by_char.values():
            for n, g in pieces.items():
                if n in SPECIAL:
                    continue
                e = g.buffer(-margin, quad_segs=8)
                cont[n] = e if n not in cont else cont[n].intersection(e)
    out = {}
    r = 0.15 * sw_u
    for n in SEG:
        if n in SPECIAL:
            continue
        g = LineString(SEG[n]).buffer(sw_u / 2, quad_segs=16)
        if n in cont:
            g = g.intersection(cont[n])
        g = g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)
        keep = [p for p in polys(g) if p.area >= 0.6 * sw_u * sw_u]
        out[n] = unary_union(keep) if keep else g
    return out
