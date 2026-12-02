"""NOSTALGIA series character sprites (chibi, 16x28 + 1 px outline).

Master copy: GAME/Nostalgia/shared/nostalgia_sprite.py. The rows come from THE TICKET,
which set the series look: head 14 rows, body 7 rows, legs 7 rows, 3/4 view, dark outline.

Palette letters:
  h/H hair / hair light   s/S skin / skin shade   g glasses (or skin when none)
  e eyes   m mouth   c cheeks   w/W top / top shade   b/B bag strap
  p/P bottom / bottom shade   o shoes   k skirt   x sock
"""
import pygame

OUTLINE = (26, 30, 44)
FACE_DEFAULT = {"m": "#8a3a38", "c": "#f2a98f", "T": "#8fd0f0"}

HEAD_M = [
    "....hhhhhhhh....",
    "..hhhHHHHHhhhh..",
    ".hhhHHhhhhhhhhh.",
    ".hhhhhhhhhhhhhh.",
    ".hhhhhhshhhshhh.",
    ".hhhsssshhsshhs.",
    ".hhSssgggsgggss.",
    ".sSsssgegggegss.",
    ".sSsssgegsgegss.",
    ".sSsccgggsgggcs.",
    "..Sssssmmmsssss.",
    "..SSsssssssssss.",
    "...SSSsssssss...",
    ".....SSsssss....",
]
HEAD_F = [
    "....hhhhhhhh....",
    "..hhhHHHHHhhhh..",
    ".hhhHHhhhhhhhhh.",
    "hhhhhhhhhhhhhhh.",
    "hhhhhhhshhhshhh.",
    "hhhhsshhsshhssh.",
    "hhhSssgggsgggsh.",
    "hhhSssgegggegsh.",
    "hhhSssgegsgegsh.",
    "hhhScsgggsgggch.",
    "hhhSsssmmmssshh.",
    "hhhSSsssssssshh.",
    "hhh.SSSsssss.hh.",
    "hh...SSsss...hh.",
]
HEAD_BUN = [
    ".hhh.hhhhhhh....",
    "hhhhhhHHHHhhhh..",
    "hhhhHHhhhhhhhhh.",
    ".hhhhhhhhhhhhhh.",
    ".hhhhhhshhhshhh.",
    ".hhhsssshhsshhs.",
    ".hhSssgggsgggss.",
    ".sSsssgegggegss.",
    ".sSsssgegsgegss.",
    ".sSsccgggsgggcs.",
    "..Sssssmmmsssss.",
    "..SSsssssssssss.",
    "...SSSsssssss...",
    ".....SSsssss....",
]
HEAD_OLD = [
    ".....ssssss.....",
    "...ssHHssssss...",
    "..hssssssssssh..",
    ".hhsssssssssshh.",
    ".hhsssssssssshh.",
    ".hhssshhsshhsss.",
    ".hSsssgggsgggss.",
    ".sSsssgegggegss.",
    ".sSsssgegsgegss.",
    ".sSsccgggsgggcs.",
    "..Sshhhmmmhhhs..",
    "..Shhhhhhhhhhh..",
    "...hhhhhhhhhh...",
    ".....hhhhhh.....",
]
BODY_M = [
    "....wwwwwwww....",
    "...bwwwwwwwwWw..",
    "..bBwwwwwwwwWww.",
    "..bBwwwwwwwwWww.",
    "..bBwwwwwwwwWww.",
    "..ssWwwwwwwwWss.",
    "....pppppppp....",
]
BODY_F = [
    "hh..wwwwwwww.hh.",
    "hh.wwwwwwwwwWhh.",
    "..wwwwwwwwwwWww.",
    "..wwwwwwwwwwWww.",
    "..wwwwwwwwwwWww.",
    "..ssWwwwwwwwWss.",
    "....pppppppp....",
]
LEGS_STAND = [
    "....ppppPppp....",
    "....pppPPppp....",
    "....ppp..ppp....",
    "....ppp..ppp....",
    "....PPp..PPp....",
    "....ooo..ooo....",
    "....oooo.oooo...",
]
LEGS_WALK_A = [
    "....ppppPppp....",
    "...ppp..Pppp....",
    "...pp....ppp....",
    "..ppP.....ppp...",
    "..pP......PPp...",
    ".oo........ooo..",
    ".ooo.......oooo.",
]
LEGS_WALK_B = [
    "....ppppPppp....",
    ".....ppPPpp.....",
    "......pppp......",
    "......pPpp......",
    "......pPPp......",
    "......oooo......",
    "......ooooo.....",
]
LEGS_SIT = [
    "....pppppppppp..",
    "....PPPPPPPppp..",
    "...........ooo..",
]
WALK = [LEGS_STAND, LEGS_WALK_A, LEGS_STAND, LEGS_WALK_B]


def hexc(c):
    if isinstance(c, (tuple, list)):
        return tuple(c[:3])
    n = int(c[1:], 16)
    return (n >> 16 & 255, n >> 8 & 255, n & 255)


def shade(c, k):
    c = hexc(c)
    return tuple(max(0, min(255, int(v * k))) for v in c)


def apply_expr(head, expr):
    """neutral, smile, shut (nhắm mắt), sad, surprise."""
    rows = [list(r) for r in head]
    eye = [i for i, r in enumerate(rows) if "e" in r]
    mou = [i for i, r in enumerate(rows) if "m" in r]
    if not eye or not mou or expr == "neutral":
        return head
    e0, e1, m = eye[0], eye[-1], mou[0]
    c0 = rows[m].index("m")
    cols = [i for i, ch in enumerate(rows[e0]) if ch == "e"]
    fill = rows[m][c0 - 1]
    for x in (c0, c0 + 1, c0 + 2):
        rows[m][x] = fill
    shapes = {"smile": ((m, c0), (m, c0 + 2), (m + 1, c0 + 1)), "shut": ((m, c0), (m, c0 + 1)),
              "sad": ((m, c0 + 1), (m + 1, c0), (m + 1, c0 + 2)),
              "surprise": ((m, c0), (m, c0 + 1), (m + 1, c0), (m + 1, c0 + 1))}
    for y, x in shapes.get(expr, ((m, c0), (m, c0 + 1))):
        rows[y][x] = "m"
    if expr in ("shut", "sad"):
        for c in cols:
            rows[e0][c] = "g"
        if expr == "shut":
            for c in cols:
                rows[e1][c - 1] = rows[e1][c + 1] = "e"
    return ["".join(r) for r in rows]


def make_sprite(rows, pal, top_pad=0):
    """Rows -> Surface with a 1 px outline. `top_pad` adds empty rows above (for hats)."""
    w = max(len(r) for r in rows)
    h = len(rows)
    s = pygame.Surface((w + 2, h + 2 + top_pad), pygame.SRCALPHA)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            col = pal.get(ch) or FACE_DEFAULT.get(ch)
            if col:
                s.set_at((x + 1, y + 1 + top_pad), hexc(col))
    return s


def outline(s):
    m = pygame.mask.from_surface(s)
    w, h = s.get_size()
    out = s.copy()
    for y in range(h):
        for x in range(w):
            if m.get_at((x, y)):
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and m.get_at((nx, ny)):
                    out.set_at((x, y), OUTLINE)
                    break
    return out
