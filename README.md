# Readout 52 (version 0.2)

Free and open source under the SIL Open Font License 1.1 (see `OFL.txt`).
Drawn by Claude (Anthropic) from the 1956 patent of Frederick P. Brooks, Jr., who went on to lead
IBM's System/360 and write *The Mythical Man-Month*.

A display face built from Frederick P. Brooks Jr.'s "Alphabetical Read-Out Device", US Patent 2,981,020
(filed 30 Aug 1956, granted 25 Apr 1961, assigned to North American Aviation; long expired).
The device stacks seven edge-lit Lucite plates per character cell. Each plate is cut into fragments
with one engraved line each, giving 52 lines in total; lighting a set of them draws a character.
The segment layout and the character table were read from the patent itself.

## Files
One family, "Readout 52", in two groups:

| File | Style | What it is |
|---|---|---|
| `fonts/Readout52-Regular.ttf` | Regular | Segments drawn joined |
| `fonts/Readout52-Bold.ttf` | Bold | Same, heavier stroke (better below ~20 px) |
| `fonts/Readout52-Unlit.ttf` | Unlit | Every glyph (space too) is all 52 segments, thin. Draw it under Regular or Bold in a dim colour for the "unlit lamps" look |
| `fonts/Readout52-Split.ttf` | Split | Each segment drawn as its own piece, with gaps between pieces |
| `fonts/Readout52-SplitBold.ttf` | Split Bold | Same, heavier stroke |
| `fonts/Readout52-SplitUnlit.ttf` | Split Unlit | The unlit grid cut the split way, for layering under Split or Split Bold |

All six are monospaced with the same advance and character set, so layers line up and text can be
swapped between styles. Apps that read the typographic family show one family with six styles;
older apps show Readout 52, Readout 52 Unlit, Readout 52 Split and Readout 52 Split Unlit, with Bold
linked to Regular.

- `Readout52-specimen.png`: both groups, the 0.2 fixes, the added characters, small sizes.
- `Readout52-segments.png`: the segment map (patent numbering) and the segments each glyph lights.
- `source/`: build scripts (Python, shapely 2 + fontTools), the patent PDF, its character table and Fig. 6.

## Changes in 0.2
- G: added the top arm (30) and a short stem (15) joining the bar to the bowl. The patent's G is an
  open C with a floating bar.
- J: the stem now stops where the hook starts (16 dropped, it ran past the hook).
- $: the S behind the stem has its spine (33); the patent's $ leaves it out.
- 0: slashed, so it no longer matches O. The slash is the corner-to-corner diagonal (43 + 44), the
  only centred lower-left to upper-right line in the segment set, so it runs past the oval to the corners.
- Unlit: dots shrunk so any lit stroke passing over one covers it, and centred on the Regular dots.
- New: the split group and 50 more characters (below).

## How the split cut works
- Where segment ends meet, each piece keeps the area nearest its own centre line, and a gap is cut
  along the dividing lines (36 units in Split, 48 in Split Bold, on a 1000 em at 0.75 scale). That
  gives mitred corners and square butt joints.
- Where a straight upright or level stroke meets a diagonal or curve at under 60 degrees, the straight
  stroke keeps its whole end and the other stops short of it, cut parallel to it (N, M, W, K, Z and 4
  corners, R's leg).
- An end that runs into the side of another stroke is cut back parallel to it (A's crossbar, 4's bar).
- Strokes that cross mid-length overlap with no gap (Q's tail, the zero's slash).
- 6 and 9: in the patent, two of their strokes repeat part of the oval and would be sliced lengthwise,
  so the split cut leaves the repeats out (6 drops 40 and 41, 9 drops 35).
- Split Unlit: each piece is the part of the segment that every lit version of it covers, thinned to
  the unlit stroke, so lit text always hides it. The dots and comma are left out of Split Unlit
  because they would show through the gaps at the centre and at the foot of the stem.

## Character set (99 glyphs, 233 code points)
- From the patent: A-Z, 0-9, `. , : ; ? ! / $ - + =`, bullet and less-or-equal.
- Added symbols: `\ | _ ' < > ( ) [ ] *` and `° ± ≠ ¢ ¥ × △ ▽ ◁ ▷ □ ☒`.
- Greek: `Γ Δ Θ Λ Ξ Π Σ Φ Ψ`, plus the capitals that match Latin ones (Α Β Ε Ζ Η Ι Κ Μ Ν Ο Ρ Τ Υ Χ).
- Cyrillic: `Б Д Ж И Й Л У Ц Ч Ш Щ Ъ Ы Ь Э Ю Я Є`, plus the ones that match Latin or Greek
  (А В Г Е Ё З К М Н О П Р С Т Ф Х Ѕ І Ј).
- Mapped to existing glyphs: all lowercase (Latin, Greek, Cyrillic) to uppercase; `·` to bullet;
  `Ø ø` to the slashed zero; `‐ – — −` to hyphen; `‘ ’` to `'`; `∆ ∑ ∏` to `Δ Σ Π`; `☐` to `□`; `∕` to `/`.
- Compromises: Й is И with a short tick for the breve (subtle below ~30 px); Ё is drawn as Е, as
  Russian print often does; ◁ and ▷ each fill one half of the cell (the only diagonals that meet in
  the middle); `*` is full height, like the asterisk on 14- and 16-segment displays.
- Not possible with these segments: `" ` ~ ^ % & @ # { }`, №, Ω, arrows (every available arrowhead
  spans the whole cell), and letters that need accents (Ї, Ґ and the like).

## Quirks kept from the patent
4 has its stem in the centre with the bar running past it, 2 curls on the way down, and the
less-or-equal is odd.

## Rebuilding
Needs Python 3 with `pip install shapely fonttools`. From `source/`:
- `python3 build.py <outdir>`: builds the six fonts (about a minute the first time; the split pieces
  are cached in `pieces.pkl`, delete it after changing any shape).
- `python3 specimen.py <fontdir> [0.1 Regular.ttf]` and `python3 chart.py <fontdir>`: the two PNGs.
- Glyph definitions are in `readout52.py`: `PATENT`, `REVISED`, `ADDED`, `GREEK`, `CYRILLIC`, each
  a character mapped to the segment numbers it lights.

Metrics: monospaced, advance 700 / 1000 UPM, cap height 720, comma dips ~100 below baseline.

## Credits and license
- Design: Claude (Anthropic), working from US Patent 2,981,020 by Frederick P. Brooks, Jr.
  (filed 30 Aug 1956, expired), whose segment layout and character table it follows.
- Fonts and build scripts: Copyright 2026 The Readout 52 Project Authors, released under the
  SIL Open Font License 1.1. Use, modify and redistribute them freely; just don't sell the fonts on
  their own, and rename any modified version you distribute.
