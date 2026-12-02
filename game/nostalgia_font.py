"""NOSTALGIA series pixel font, with Vietnamese diacritics.

Master copy: GAME/Nostalgia/shared/nostalgia_font.py. Edit it there, then run
Nostalgia/sync_shared.bat to copy it into every game of the series.

Glyph rows start at row 0 (cap height = rows 0..6, x-height = rows 2..6,
descenders rows 7..8). Accents are composed from Unicode NFD marks,
so "ế" = e + circumflex + acute.

Two ways to use it:
- draw(surf, text, x, y, color, scale): (x, y) is the top-left of the cap height.
- PixelFont(scale): a stand-in for pygame.font.Font (render / size / get_height).

Series rule: one font pixel = one art pixel on screen. On a 1280x720 window
(art 320x180 x4) body text is scale 4 and small text is scale 2.
"""
import unicodedata
import pygame

_G = {}


def _def(ch, s):
    rows = s.split('|')
    _G[ch] = (max(len(r) for r in rows), rows)


_DATA = r"""
A .###.|#...#|#...#|#####|#...#|#...#|#...#
B ####.|#...#|#...#|####.|#...#|#...#|####.
C .###.|#...#|#....|#....|#....|#...#|.###.
D ####.|#...#|#...#|#...#|#...#|#...#|####.
E #####|#....|#....|####.|#....|#....|#####
F #####|#....|#....|####.|#....|#....|#....
G .###.|#...#|#....|#.###|#...#|#...#|.####
H #...#|#...#|#...#|#####|#...#|#...#|#...#
I ###|.#.|.#.|.#.|.#.|.#.|###
J ..###|...#.|...#.|...#.|...#.|#..#.|.##..
K #...#|#..#.|#.#..|##...|#.#..|#..#.|#...#
L #....|#....|#....|#....|#....|#....|#####
M #...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#
N #...#|##..#|#.#.#|#..##|#...#|#...#|#...#
O .###.|#...#|#...#|#...#|#...#|#...#|.###.
P ####.|#...#|#...#|####.|#....|#....|#....
Q .###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#
R ####.|#...#|#...#|####.|#.#..|#..#.|#...#
S .####|#....|#....|.###.|....#|....#|####.
T #####|..#..|..#..|..#..|..#..|..#..|..#..
U #...#|#...#|#...#|#...#|#...#|#...#|.###.
V #...#|#...#|#...#|#...#|#...#|.#.#.|..#..
W #...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#
X #...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#
Y #...#|#...#|.#.#.|..#..|..#..|..#..|..#..
Z #####|....#|...#.|..#..|.#...|#....|#####
Đ ####.|.#..#|.#..#|###.#|.#..#|.#..#|####.
a ....|....|.##.|...#|.###|#..#|.###
b #...|#...|###.|#..#|#..#|#..#|###.
c ....|....|.###|#...|#...|#...|.###
d ...#|...#|.###|#..#|#..#|#..#|.###
e ....|....|.##.|#..#|####|#...|.###
f ..##|.#..|###.|.#..|.#..|.#..|.#..
g ....|....|.###|#..#|#..#|#..#|.###|...#|.##.
h #...|#...|###.|#..#|#..#|#..#|#..#
i .#.|...|##.|.#.|.#.|.#.|###
ı ...|...|##.|.#.|.#.|.#.|###
j ..#|...|.##|..#|..#|..#|..#|..#|##.
k #...|#...|#..#|#.#.|##..|#.#.|#..#
l ##.|.#.|.#.|.#.|.#.|.#.|###
m .....|.....|####.|#.#.#|#.#.#|#.#.#|#.#.#
n ....|....|###.|#..#|#..#|#..#|#..#
o ....|....|.##.|#..#|#..#|#..#|.##.
p ....|....|###.|#..#|#..#|#..#|###.|#...|#...
q ....|....|.###|#..#|#..#|#..#|.###|...#|...#
r ....|....|#.##|##..|#...|#...|#...
s ....|....|.###|#...|.##.|...#|###.
t .#..|.#..|###.|.#..|.#..|.#..|..##
u ....|....|#..#|#..#|#..#|#..#|.###
v .....|.....|#...#|#...#|.#.#.|.#.#.|..#..
w .....|.....|#...#|#...#|#.#.#|#.#.#|.#.#.
x ....|....|#..#|#..#|.##.|#..#|#..#
y ....|....|#..#|#..#|#..#|#..#|.###|...#|.##.
z ....|....|####|...#|.##.|#...|####
đ ...#.|..###|.###.|#..#.|#..#.|#..#.|.###.
0 .##.|#..#|#.##|##.#|#..#|#..#|.##.
1 .#.|##.|.#.|.#.|.#.|.#.|###
2 .##.|#..#|...#|..#.|.#..|#...|####
3 ###.|...#|...#|.##.|...#|...#|###.
4 #..#|#..#|#..#|####|...#|...#|...#
5 ####|#...|#...|###.|...#|...#|###.
6 .##.|#...|#...|###.|#..#|#..#|.##.
7 ####|...#|..#.|..#.|.#..|.#..|.#..
8 .##.|#..#|#..#|.##.|#..#|#..#|.##.
9 .##.|#..#|#..#|.###|...#|...#|.##.
. .|.|.|.|.|.|#
, .|.|.|.|.|.|#|#
! #|#|#|#|#|.|#
? .##.|#..#|...#|..#.|.#..|....|.#..
' #|#
" #.#|#.#
- ...|...|...|###
– ....|....|....|####
— ......|......|......|######
: .|.|#|.|.|.|#
; .|.|#|.|.|.|#|#
( .#|#.|#.|#.|#.|#.|.#
) #.|.#|.#|.#|.#|.#|#.
[ ##|#.|#.|#.|#.|#.|##
] ##|.#|.#|.#|.#|.#|##
% #...#|#..#.|...#.|..#..|.#...|.#..#|#...#
/ ...#|...#|..#.|.##.|.#..|#...|#...
+ ...|...|.#.|###|.#.
* ...|#.#|.#.|#.#
= ...|...|###|...|###
< ...|..#|.#.|#..|.#.|..#
> ...|#..|.#.|..#|.#.|#..
… .....|.....|.....|.....|.....|.....|#.#.#
♥ .....|.#.#.|#####|#####|.###.|..#..
♪ ..##.|..#.#|..#..|..#..|.##..|###..|.#...
→ .....|..#..|...#.|#####|...#.|..#..
← .....|..#..|.#...|#####|.#...|..#..
↑ ..#..|.###.|#.#.#|..#..|..#..|..#..|..#..
↓ ..#..|..#..|..#..|..#..|#.#.#|.###.|..#..
▶ #...|##..|###.|####|###.|##..|#...
# .#.#.|#####|.#.#.|.#.#.|#####|.#.#.
& .##..|#..#.|.##..|.#...|#.#.#|#..#.|.##.#
_ ....|....|....|....|....|....|....|####
@ .###.|#...#|#.###|#.#.#|#.###|#....|.###.
~ ....|....|.#.#|#.#.
□ ####|#..#|#..#|#..#|####
$ ..#..|.####|#.#..|.###.|..#.#|####.|..#..
| #|#|#|#|#|#|#|#
✓ .....|....#|...#.|#.#..|.#...
· .|.|.|#
× ...|...|#.#|.#.|#.#
"""
for _line in _DATA.strip().split('\n'):
    _ch, _s = _line.split(' ', 1)
    _def(_ch, _s)
_def(' ', '...')

ALIAS = {'’': "'", '‘': "'", '“': '"', '”': '"', ' ': ' '}
MARK = {0x300: 'grave', 0x301: 'acute', 0x303: 'tilde', 0x309: 'hook', 0x323: 'dot',
        0x302: 'circ', 0x306: 'breve', 0x31B: 'horn'}
MARKS = {'grave': ['#.', '.#'], 'acute': ['.#', '#.'], 'tilde': ['.#.#', '#.#.'], 'hook': ['##', '.#'],
         'circ': ['.#.', '#.#'], 'breve': ['#..#', '.##.']}
TOP = 4      # rows above row 0 reserved for accents
CELL_H = 13  # rows -4..8

_cache = {}


def _is_lower(b):
    return b == 'ı' or (b.lower() == b and b.upper() != b)


def _compose(ch):
    nfd = unicodedata.normalize('NFD', ch)
    base = nfd[0]
    marks = [MARK[ord(c)] for c in nfd[1:] if ord(c) in MARK]
    base = ALIAS.get(base, base)
    if base == 'i' and marks:
        base = 'ı'
    g = _G.get(base) or _G.get(base.upper()) or _G['□']
    gw, rows = g
    horn = 'horn' in marks
    px = []
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == '#':
                px.append((x, y))
    top = 2 if _is_lower(base) else 0
    if horn:
        px += [(gw, top), (gw, top - 1), (gw - 1, top - 1)]
    shape = next((m for m in marks if m in ('circ', 'breve')), None)
    tone = next((m for m in marks if m in ('grave', 'acute', 'tilde', 'hook')), None)

    def put(m, row0):
        mr = MARKS[m]
        ox = int((gw - len(mr[0])) / 2 + 0.5)
        for yy, r in enumerate(mr):
            for xx, c in enumerate(r):
                if c == '#':
                    px.append((ox + xx, row0 + yy))
    if shape:
        put(shape, top - 2)
    if tone:
        put(tone, top - 4 if shape else top - 3)
    if 'dot' in marks:
        px.append((gw // 2, 8))
    return gw + (1 if horn else 0), px


def _glyph(ch, color):
    key = (ch, color)
    c = _cache.get(key)
    if c:
        return c
    w, px = _compose(ch)
    surf = pygame.Surface((w + 4, CELL_H), pygame.SRCALPHA)
    for x, y in px:
        surf.set_at((x + 2, y + TOP), color)
    c = (surf, w + 1)
    _cache[key] = c
    return c


def chars(s):
    return list(unicodedata.normalize('NFC', s or ''))


def width(s, scale=1):
    w = sum(_glyph(ch, (255, 255, 255))[1] for ch in chars(s))
    return max(0, w - 1) * scale


def draw(surf, s, x, y, color, scale=1, max_chars=None):
    """Draw text; (x,y) = top-left of the cap height."""
    cx = 0
    for n, ch in enumerate(chars(s)):
        if max_chars is not None and n >= max_chars:
            break
        g, adv = _glyph(ch, tuple(color))
        if scale != 1:
            key = (ch, tuple(color), scale)
            gs = _cache.get(key)
            if gs is None:
                gs = pygame.transform.scale(g, (g.get_width() * scale, g.get_height() * scale))
                _cache[key] = gs
            g = gs
        surf.blit(g, (round(x + (cx - 2) * scale), round(y - TOP * scale)))
        cx += adv
    return cx * scale


def wrap(s, max_w, scale=1):
    out = []
    for par in str(s).split('\n'):
        line = ''
        for wd in par.split(' '):
            t = line + ' ' + wd if line else wd
            if width(t, scale) <= max_w or not line:
                line = t
            else:
                out.append(line)
                line = wd
        out.append(line)
    return out


def length(s):
    return len(chars(s))


class PixelFont:
    """Stand-in for pygame.font.Font so code written for TTF fonts can use the pixel font.

    The rendered surface is CELL_H * scale tall; the cap height starts TOP * scale
    pixels down, which leaves room for stacked Vietnamese accents.
    """

    def __init__(self, scale):
        self.scale = scale

    def size(self, text):
        return (width(text, self.scale), CELL_H * self.scale)

    def get_height(self):
        return CELL_H * self.scale

    def get_linesize(self):
        return (CELL_H + 1) * self.scale

    def render(self, text, antialias=False, color=(255, 255, 255), background=None):
        w = max(1, width(text, self.scale))
        surf = pygame.Surface((w, CELL_H * self.scale), pygame.SRCALPHA)
        if background is not None:
            surf.fill(background)
        draw(surf, text, 0, TOP * self.scale, tuple(color)[:3], self.scale)
        return surf
