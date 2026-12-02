"""Pixel art helpers: cached layers, dithered gradients, characters, icons."""
import math
import pygame
from engine import R, P, C, G, W, H

CACHE = {}


def cached(key, w, h, fn, alpha=False):
    c = CACHE.get(key)
    if c is None:
        c = pygame.Surface((w, h), pygame.SRCALPHA) if alpha else pygame.Surface((w, h))
        fn(c)
        CACHE[key] = c
    return c


BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]


def bayer(x, y):
    return (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16


def rng(seed):
    s = [seed & 0xffffffff]

    def r():
        s[0] = (s[0] * 1664525 + 1013904223) & 0xffffffff
        return s[0] / 4294967296
    return r


def grad_v(a, x, y, w, h, cols):
    """Dithered vertical gradient through a list of colours."""
    rgb = [C(c)[:3] for c in cols]
    n = len(cols) - 1
    for j in range(h):
        f = 0 if n == 0 else j / max(1, h - 1) * n
        i = min(n - 1, int(f)) if n else 0
        fr = f - i
        c0 = rgb[i]
        c1 = rgb[i + 1] if n else c0
        if fr <= 0.02 or n == 0:
            a.fill(c0, (x, y + j, w, 1))
            continue
        a.fill(c0, (x, y + j, w, 1))
        for k in range(w):
            if fr > bayer(k, j):
                a.set_at((x + k, y + j), c1)


def dith(a, x, y, w, h, c, dens):
    c = C(c)[:3]
    for j in range(h):
        for k in range(w):
            if bayer(x + k, y + j) < dens:
                a.set_at((x + k, y + j), c)


# NOSTALGIA series rule (SERIES.md): no glow, bloom, light rays or twinkles.
# Light sources are drawn as flat shapes; these helpers keep their old signatures.
def glow(a, cx, cy, r, c, max_a, squash=1):
    """Flat disc for a sun or bulb (was a dithered halo)."""
    pygame.draw.circle(a, C(c)[:3], (int(cx), int(cy)), max(1, r // 4))


def soft_glow(a, cx, cy, r, c, alpha):
    """Removed: soft halos read as generated lighting."""


def cone(a, cx, cy, h, spread, c, max_a):
    """Removed: dithered light rays."""


def sparkle(a, x, y, t, col='#fff6d8'):
    """Removed: twinkle marks."""


# ---------------- characters ----------------
LOOK = {
    'me': dict(skin='#e2b08a', hair='#2a2024', top='#7d8290', bottom='#3b3e4a', shoe='#26232a', tie='#5a6070'),
    'meWarm': dict(skin='#ecba92', hair='#3a2420', top='#f4efe4', bottom='#2f4a7a', shoe='#3a2a26', scarf='#d8433a', short=True),
    'her': dict(skin='#f3c8a6', hair='#6a3e2a', top='#f8f4ea', bottom='#2f4a7a', shoe='#5a3a30', ponytail=True, glasses=True,
                scarf='#d8433a', skirt=True, short=True, tieband='#58b368'),
    'xyz': dict(skin='#c99a76', hair='#e2ddd4', top='#6a5442', bottom='#4a3b30', shoe='#2a221c', hat='non', coat=True, beard=True),
    'echo': dict(skin='#f0c4a2', hair='#6a3e2a', top='#e8dcc0', bottom='#4a5a6a', shoe='#4a3a30', ponytail=True, glasses=True, scarfGreen=True),
    'stranger': dict(skin='#ecbc98', hair='#3a2522', top='#d8c49c', bottom='#5a5048', shoe='#3a2f2a', long=True, ribbon='#58b368', scarfGreen=True),
}


def _shade(c, k):
    c = C(c)
    return (max(0, min(255, int(c[0] * k))), max(0, min(255, int(c[1] * k))), max(0, min(255, int(c[2] * k))), 255)


def outline_surface(s, col=(32, 26, 36, 255)):
    """Add a 1px dark outline around every opaque pixel (in place)."""
    w, h = s.get_size()
    solid = [[s.get_at((x, y))[3] > 0 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if solid[y][x]:
                continue
            if ((x > 0 and solid[y][x - 1]) or (x < w - 1 and solid[y][x + 1]) or
                    (y > 0 and solid[y - 1][x]) or (y < h - 1 and solid[y + 1][x])):
                s.set_at((x, y), col)
    return s


_SPR = {}
_EYE = '#2a1c1c'


def _hx(c):
    c = C(c)
    return '#%02x%02x%02x' % c[:3]


def _sprite(o, fr):
    """Series chibi sprite (nostalgia_sprite rows: head 14, body 7, legs 7) built from a LOOK dict.

    Returns (surface, pad) where pad = empty rows added above the head (hats)."""
    import nostalgia_sprite as NS
    skin = _hx(o.get('skin', LOOK['me']['skin']))
    hair = _hx(o.get('hair', LOOK['me']['hair']))
    top = _hx(o.get('top', LOOK['me']['top']))
    bot = _hx(o.get('bottom', LOOK['me']['bottom']))
    shoe = _hx(o.get('shoe', LOOK['me']['shoe']))
    sh = lambda c, k: '#%02x%02x%02x' % _shade(c, k)[:3]
    pal = dict(h=hair, H=sh(hair, 1.45), s=skin, S=sh(skin, 0.84), g=skin, e='#2a2230',
               w=top, W=sh(top, 0.8), b=top, B=sh(top, 0.8), p=bot, P=sh(bot, 0.75), o=shoe,
               k=bot, x='#f4f1ea')
    if o.get('glasses'):
        pal['g'] = '#7a8498'  # same lens grey as THE TICKET
    if o.get('faceless'):
        pal.update(e=skin, m=skin, c=skin, g=skin)
    if o.get('hat') == 'non' or o.get('beard'):
        head = NS.HEAD_OLD
    elif o.get('long'):
        head = NS.HEAD_F
    elif o.get('ponytail'):
        head = NS.HEAD_BUN
    else:
        head = NS.HEAD_M
    expr = 'shut' if o.get('eyesClosed') else 'smile' if o.get('smile') else 'neutral'
    if not o.get('faceless'):
        head = NS.apply_expr(head, expr)
    body = NS.BODY_F if o.get('long') else NS.BODY_M
    legs = NS.LEGS_SIT if o.get('sit') else NS.WALK[fr % 4]
    if o.get('skirt'):
        # skirt over the thighs, bare legs, white socks
        legs = [r.replace('p', 'k').replace('P', 'k') if i < 2 else
                (r.replace('p', 'x').replace('P', 'x') if i == 4 else r.replace('p', 's').replace('P', 'S'))
                for i, r in enumerate(legs)]
    if o.get('coat'):
        legs = [r.replace('p', 'w').replace('P', 'W') if i < 3 else r for i, r in enumerate(legs)]
    pad = 7 if o.get('hat') == 'non' else 0
    spr = NS.make_sprite(head + body + legs, pal, pad)
    y0 = pad + 1  # first head row on the surface

    def px(x, y, c):
        spr.set_at((x + 1, y + y0), C(c)[:3])
    if o.get('scarf') or o.get('scarfGreen'):
        sc = _hx(o['scarf']) if o.get('scarf') else '#5aa36a'
        for x in range(4, 12):
            px(x, 14, sc)
        px(10, 15, sc); px(10, 16, sc); px(11, 16, sh(sc, 0.7))
    if o.get('tie'):
        for y in range(15, 19):
            px(8, y, _hx(o['tie']))
    if o.get('ribbon'):
        px(11, 0, o['ribbon']); px(12, 0, o['ribbon']); px(12, 1, o['ribbon'])
    if o.get('tieband'):
        px(2, 1, o['tieband']); px(3, 1, o['tieband'])
    if o.get('hold'):
        hc = _hx(o['hold'])
        for y in range(18, 21):
            for x in range(12, 16):
                px(x, y, hc)
    if pad:
        straw, dark = C('#dcc88e'), C('#a8925e')
        for i in range(7):
            w = 3 + i * 3
            col = straw if i % 2 else _shade(straw, 0.93)
            spr.fill(col, (9 - w // 2, i + 1, w, 1))
        spr.fill(dark, (0, 8, 18, 1))
    return NS.outline(spr)


def person(a, x, y, o=None):
    """Series chibi person (18x30 with outline). x = centre, y = feet."""
    o = o or {}
    alpha = o.get('alpha')
    if alpha is not None and alpha <= 0.01:
        return
    f = o.get('facing', 1) or 1
    fr = (o.get('frame', 0) or 0) % 4
    key = (tuple(sorted((k, str(v)) for k, v in o.items() if k not in ('alpha', 'facing', 'frame'))), fr, f)
    spr = _SPR.get(key)
    if spr is None:
        spr = _sprite(o, fr)
        if f < 0:
            spr = pygame.transform.flip(spr, True, False)
        if len(_SPR) > 500:
            _SPR.clear()
        _SPR[key] = spr
    bx = x - spr.get_width() // 2
    by = y - spr.get_height() + 1  # feet (last row above the outline) land on y - 1
    if alpha is not None and alpha < 1:
        faded = spr.copy()  # never touch the cached sprite's alpha (set_alpha(None) would drop transparency)
        faded.set_alpha(int(alpha * 255))
        a.blit(faded, (bx, by))
    else:
        a.blit(spr, (bx, by))


def outlined(key, w, h, fn):
    """Cached custom pose drawn by fn(surface) with an outline pass."""
    def build(s):
        fn(s)
        outline_surface(s)
    return cached('ol_' + key, w, h, build, alpha=True)


def kid(a, x, y, o):
    """Front-facing small student for the class photo (7x14)."""
    skin, hair = o['skin'], o['hair']
    R(a, x, y + 8, 7, 6, o.get('top', '#f6f1e6'))
    if o.get('scarf', True):
        R(a, x + 2, y + 8, 3, 2, '#d8433a'); P(a, x + 3, y + 10, '#d8433a')
    R(a, x + 1, y + 1, 5, 6, skin)
    R(a, x + 1, y, 5, 2, hair)
    P(a, x, y + 1, hair); P(a, x + 6, y + 1, hair)
    if o.get('long'):
        R(a, x, y + 1, 1, 8, hair); R(a, x + 6, y + 1, 1, 8, hair)
    if o.get('ribbon'):
        R(a, x + 4, y - 1, 3, 2, o['ribbon'])
    look = o.get('look')
    e = '#2a1c1c'
    if look == 'left':
        P(a, x + 1, y + 4, e); P(a, x + 3, y + 4, e)
    elif look == 'right':
        P(a, x + 3, y + 4, e); P(a, x + 5, y + 4, e)
    else:
        P(a, x + 2, y + 4, e); P(a, x + 4, y + 4, e)
    if o.get('glasses'):
        R(a, x + 1, y + 3, 5, 1, '#3a2a2a')
    if o.get('smile'):
        P(a, x + 3, y + 6, '#b05a50')
    if o.get('blush'):
        P(a, x + 1, y + 5, '#ec9a8c'); P(a, x + 5, y + 5, '#ec9a8c')


# ---------------- small icons ----------------
def _icon(a, x, y, s, pts):
    for (i, j), c in pts:
        R(a, x + i * s, y + j * s, s, s, c)


def lotus_icon(a, x, y, s=1):
    pk, pl, st = '#f28fae', '#fbd0dc', '#5a9a5a'
    pts = [((i, j), pk) for i, j in [(3, 0), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (0, 3), (1, 3), (2, 3), (4, 3), (5, 3), (6, 3), (1, 4), (2, 4), (3, 4), (4, 4), (5, 4)]]
    pts += [((i, j), pl) for i, j in [(3, 2), (3, 3), (2, 1)]] + [((3, 5), st), ((3, 6), st)]
    _icon(a, x, y, s, pts)


def leaf_icon(a, x, y, s=1):
    g, d = '#5fbf6a', '#3c8a4a'
    pts = [((i, j), g) for i, j in [(4, 0), (5, 0), (3, 1), (4, 1), (5, 1), (2, 2), (3, 2), (4, 2), (5, 2), (1, 3), (2, 3), (3, 3), (4, 3), (1, 4), (2, 4), (3, 4), (0, 5), (1, 5), (0, 6)]]
    pts += [((i, j), d) for i, j in [(2, 4), (3, 3), (4, 2), (1, 5)]]
    _icon(a, x, y, s, pts)


def star_icon(a, x, y, s=1):
    c, t, r = '#ffd75a', '#3c8a4a', '#e0484a'
    pts = [((i, j), t) for i, j in [(3, 0), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (2, 3), (3, 3), (4, 3), (0, 4), (1, 4), (2, 4), (3, 4), (4, 4), (5, 4), (6, 4)]]
    pts += [((3, 0), c), ((1, 2), r), ((5, 4), r), ((3, 3), c), ((3, 5), '#7a4a2a'), ((3, 6), '#7a4a2a')]
    _icon(a, x, y, s, pts)


def berry_icon(a, x, y, s=1):
    r, d, g, sd = '#e0484a', '#b02a36', '#5fbf6a', '#ffe3a1'
    pts = [((i, j), g) for i, j in [(2, 0), (3, 0), (4, 0), (1, 1), (3, 1), (5, 1)]]
    pts += [((i, j), r) for i, j in [(1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (0, 3), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (1, 4), (2, 4), (3, 4), (4, 4), (5, 4), (2, 5), (3, 5), (4, 5), (3, 6)]]
    pts += [((i, j), d) for i, j in [(5, 3), (4, 4), (3, 5)]] + [((i, j), sd) for i, j in [(2, 3), (4, 2), (3, 4)]]
    _icon(a, x, y, s, pts)


ICON_FN = {'lotus': lotus_icon, 'green': leaf_icon, 'xmas': star_icon, 'straw': berry_icon}
_itmp = {}


def frag_icon(a, x, y, k, on, s=1):
    if on:
        ICON_FN[k](a, x, y, s)
    else:
        key = (k, s)
        t = _itmp.get(key)
        if t is None:
            t = pygame.Surface((7 * s, 7 * s), pygame.SRCALPHA)
            ICON_FN[k](t, 0, 0, s)
            t.set_alpha(64)
            _itmp[key] = t
        a.blit(t, (x, y))


def draw_watch(a, cx, cy, t, opened):
    """Pocket watch with a lotus on the lid (close-up)."""
    r = 22

    def build(s):
        for j in range(-r, r + 1):
            for k in range(-r, r + 1):
                d = math.sqrt(k * k + j * j)
                if d <= r:
                    c = '#c99a46'
                    if d > r - 2:
                        c = '#7a5a26'
                    elif d > r - 4:
                        c = '#e2bc6a'
                    elif k + j < -10 and d < r - 6 and bayer(k + 64, j + 64) < 0.3:
                        c = '#f2d898'
                    s.set_at((k + 30, j + 30), C(c))
        R(s, 27, 30 - r - 5, 6, 5, '#a8823c'); R(s, 28, 30 - r - 8, 4, 3, '#e2bc6a')
        if opened:
            pygame.draw.circle(s, C('#f6efd9'), (30, 30), r - 5)
            for i in range(12):
                an = i / 12 * math.pi * 2
                P(s, 30 + round(math.cos(an) * 14), 30 + round(math.sin(an) * 14), '#5a4a3a')
        else:
            lotus_icon(s, 20, 20, 3)
    img = cached('watch%d' % opened, 60, 60, build, alpha=True)
    a.blit(img, (cx - 30, cy - 30))
    if opened:
        an = t * 0.8
        for i in range(12):
            P(a, cx + round(math.cos(an) * i), cy + round(math.sin(an) * i), '#3a2a2a')
        for i in range(8):
            P(a, cx + round(math.cos(-1.2) * i), cy + round(math.sin(-1.2) * i), '#3a2a2a')
