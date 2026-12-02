"""Part 4: the dream classroom, the class photo, the four memory minigames
and the final reveal (class photo + her picture)."""
import math
import os
import random
import pygame
import font as FONT
import engine as E
from engine import (G, R, P, C, W, H, SW, SH, UI, L, tr, say, talk, choose, wait, tween, fade_to, ease, lerp,
                    panel, brackets, Scene, run_scene, explore, res_path)
from art import (cached, grad_v, dith, glow, soft_glow, rng, sparkle, kid, person, LOOK, lotus_icon, leaf_icon,
                 star_icon, berry_icon, frag_icon)

KID_SKINS = ['#f0c3a0', '#e0b48c', '#d9a982', '#e8bc96', '#f2cba8']
KID_HAIR = ['#2c1a1e', '#3a2420', '#24181a', '#4a2e24']


def class_photo():
    """The 9/1 class photo, 120x90. Her face sits in the centre tile."""
    def build(a):
        grad_v(a, 0, 0, 120, 90, ['#f8dcc0', '#f2c8a6'])
        R(a, 14, 3, 92, 25, '#7a4e36'); R(a, 16, 5, 88, 21, '#3f6b4f'); dith(a, 16, 5, 88, 21, '#4a7a5a', 0.15)
        FONT.draw(a, '9/1', 52, 11, C('#eef2e4'), 1)
        R(a, 22, 9, 8, 1, '#cfdccb'); R(a, 86, 18, 10, 1, '#cfdccb')
        R(a, 0, 74, 120, 16, '#c08a5a')
        for i in range(3):
            R(a, 0, 78 + i * 4, 120, 1, '#a8744c')
        R(a, 3, 35, 10, 30, '#8a6ab0'); R(a, 3, 45, 10, 1, '#6a4a90'); R(a, 5, 27, 7, 8, '#e8bc96'); R(a, 5, 25, 7, 3, '#2c1a1e'); R(a, 11, 26, 3, 3, '#2c1a1e')
        P(a, 7, 30, '#2a1c1c'); P(a, 10, 30, '#2a1c1c'); P(a, 8, 33, '#b05a50')
        r = rng(91)

        def pick(arr):
            return arr[int(r() * len(arr))]
        for i in range(9):
            if i == 7:
                kid(a, 18 + i * 10, 30, dict(skin=LOOK['meWarm']['skin'], hair=LOOK['meWarm']['hair'], look='left', blush=True))
            else:
                kid(a, 18 + i * 10, 30, dict(skin=pick(KID_SKINS), hair=pick(KID_HAIR), long=r() < 0.4, smile=r() < 0.6))
        for i in range(9):
            if i == 4:
                kid(a, 17 + i * 10, 44, dict(skin=LOOK['her']['skin'], hair=LOOK['her']['hair'], long=True, glasses=True, smile=True, blush=True))
            else:
                kid(a, 17 + i * 10, 44, dict(skin=pick(KID_SKINS), hair=pick(KID_HAIR), long=r() < 0.5, smile=r() < 0.6))
        R(a, 20, 70, 92, 4, '#8a5a3a')
        for i in range(8):
            kid(a, 24 + i * 11, 58, dict(skin=pick(KID_SKINS), hair=pick(KID_HAIR), long=r() < 0.5, smile=r() < 0.7))
        R(a, 0, 72, 22, 3, '#7a4e36'); R(a, 2, 75, 2, 15, '#7a4e36'); R(a, 18, 75, 2, 15, '#7a4e36')
        R(a, 7, 64, 8, 8, '#dfe8f0'); R(a, 8, 66, 6, 1, '#7aa0c8')
        lotus_icon(a, 1, 52); lotus_icon(a, 8, 50); lotus_icon(a, 13, 55)
        for i in range(12):
            P(a, 18 + i * 8, 3, ['#e0484a', '#ffd75a', '#5fbf6a'][i % 3])
        berry_icon(a, 96, 8)
    return cached('classphoto', 120, 90, build)


_her = {}


def her_photo():
    """Her picture (assets/her_photo_pixel.png), cropped to ~150x150 around the face.
    Falls back to the jpg, then to None (caller draws a code version)."""
    if 'img' in _her:
        return _her['img']
    img = None
    for name in ('her_photo_pixel.png', 'her_photo.jpg'):
        p = res_path(os.path.join('assets', name))
        if os.path.exists(p):
            try:
                src = pygame.image.load(p).convert()
                if src.get_width() > 200:
                    src = pygame.transform.scale(src, (168, 168))
                w, h = src.get_size()
                cw = min(150, w)
                ch = min(150, h)
                img = src.subsurface((max(0, (w - cw) // 2), 0, cw, ch)).copy()
                break
            except pygame.error:
                img = None
    _her['img'] = img
    return img


def her_fallback():
    """Code-drawn portrait for builds without her photo (the web version never ships the photo).
    Drawn at 75x75 and doubled, so it keeps the game's chunky pixel look."""
    def build(a):
        s = pygame.Surface((75, 75))
        dr = pygame.draw
        # warm late-afternoon light, soft leaves out of focus
        grad_v(s, 0, 0, 75, 75, ['#f3dcb0', '#f6e6c6', '#e8cfa4'])
        for i, (x, y, r_, c) in enumerate(((8, 10, 6, '#fbf0d8'), (64, 8, 7, '#fbf0d8'), (70, 30, 5, '#f8e6c0'),
                                           (5, 34, 4, '#f8e6c0'), (24, 4, 3, '#fff6e4'), (52, 20, 3, '#fff6e4'))):
            dr.circle(s, C(c), (x, y), r_)
        for x, y in ((14, 22), (60, 40), (10, 48), (66, 52)):
            dr.circle(s, C('#c9c08a'), (x, y), 3)
        # hair behind the shoulders
        dr.ellipse(s, C('#3a2420'), (17, 10, 41, 56))
        dr.rect(s, C('#3a2420'), (17, 36, 41, 30))
        # neck and white school shirt with a collar
        dr.rect(s, C('#efc4a2'), (32, 46, 11, 9))
        dr.rect(s, C('#e2ae8c'), (32, 46, 11, 2))
        dr.ellipse(s, C('#f7f3ea'), (10, 54, 55, 40))
        dr.polygon(s, C('#ffffff'), [(30, 53), (37, 61), (33, 64), (26, 56)])
        dr.polygon(s, C('#ffffff'), [(45, 53), (38, 61), (42, 64), (49, 56)])
        dr.line(s, C('#d9d2c4'), (37, 61), (37, 75))
        dr.line(s, C('#d9d2c4'), (20, 62), (24, 75))
        # face
        dr.ellipse(s, C('#f3cba9'), (24, 17, 27, 32))
        dr.ellipse(s, C('#e9b896'), (24, 30, 4, 7))
        dr.ellipse(s, C('#e9b896'), (47, 30, 4, 7))
        # fringe and side locks
        dr.ellipse(s, C('#3a2420'), (21, 11, 33, 16))
        dr.polygon(s, C('#3a2420'), [(24, 18), (31, 25), (29, 18)])
        dr.polygon(s, C('#3a2420'), [(33, 17), (40, 24), (41, 17)])
        dr.polygon(s, C('#3a2420'), [(42, 17), (49, 22), (51, 17)])
        dr.rect(s, C('#3a2420'), (21, 20, 4, 30))
        dr.rect(s, C('#3a2420'), (50, 20, 4, 30))
        dr.line(s, C('#5a3a30'), (28, 13), (44, 12))
        # round glasses, eyes looking up a little
        for gx in (27, 39):
            dr.ellipse(s, C('#2a1c1c'), (gx, 27, 10, 8), 1)
            dr.rect(s, C('#2a1c1c'), (gx + 4, 29, 2, 3))
            s.set_at((gx + 4, 29), C('#fff6ec'))
        dr.line(s, C('#2a1c1c'), (37, 30), (39, 30))
        # blush, nose, a small smile
        dr.rect(s, C('#ef9f92'), (27, 36, 3, 1))
        dr.rect(s, C('#ef9f92'), (45, 36, 3, 1))
        s.set_at((37, 36), C('#dca282'))
        dr.line(s, C('#b8544c'), (35, 41), (40, 41))
        s.set_at((34, 40), C('#b8544c')); s.set_at((41, 40), C('#b8544c'))
        # her hand holding a cup of milk tea with a straw
        dr.rect(s, C('#f2c6d2'), (51, 50, 10, 16))
        dr.rect(s, C('#e6aabd'), (51, 58, 10, 2))
        dr.rect(s, C('#fbe2ea'), (52, 51, 2, 6))
        dr.line(s, C('#e05a5a'), (57, 50), (59, 43))
        dr.ellipse(s, C('#efc4a2'), (48, 57, 7, 7))
        a.blit(pygame.transform.scale(s, (150, 150)), (0, 0))
    return cached('herfallback2', 150, 150, build)


# ---------------- classroom hub ----------------
def classroom_base():
    def build(a):
        R(a, 0, 0, W, 150, '#f3d6b4'); dith(a, 0, 0, W, 50, '#f7e2c6', 0.5)
        R(a, 0, 146, W, 4, '#b47a52')
        R(a, 0, 150, W, 30, '#d2c4a8')
        for i, y in enumerate((153, 158, 164, 171)):
            R(a, 0, y, W, 1, '#b8a888')
            for x in range(-(i * 5) % 14, W, 14 + i * 2):
                R(a, x, y - (3 + i), 1, 3 + i, '#bcac8e')
        dith(a, 0, 150, W, 30, '#c8b89c', 0.08)
        R(a, 14, 28, 108, 54, '#8a5a3a'); R(a, 17, 31, 102, 48, '#3f6b4f'); dith(a, 17, 31, 102, 48, '#4a7a5a', 0.12)
        FONT.draw(a, '9/1', 54, 40, C('#eef2e4'), 2)
        R(a, 24, 66, 30, 1, '#cfdccb'); R(a, 24, 70, 22, 1, '#cfdccb')
        for r_ in ((98, 64, 2, 1), (101, 64, 2, 1), (97, 65, 7, 2), (98, 67, 5, 1), (99, 68, 3, 1), (100, 69, 1, 1)):
            R(a, *r_, '#f2b0b8')
        R(a, 17, 79, 102, 3, '#6a4430')
        FONT.draw(a, 'C+T', 81, 63, C('#f2b0b8'), 1)
        R(a, 0, 88, 15, 62, '#8a5a3a'); R(a, 0, 90, 13, 60, '#b47a52'); R(a, 2, 94, 9, 22, '#c89068'); R(a, 2, 120, 9, 26, '#c89068'); R(a, 10, 120, 2, 3, '#f2d898')
        for i in range(3):
            x = 140 + i * 42
            R(a, x, 22, 38, 66, '#a8744c')
            grad_v(a, x + 2, 24, 34, 62, ['#b9c9d2', '#e6c8a8', '#f6c6a2', '#fbe0b4'])
            R(a, x + 18, 24, 2, 62, '#a8744c')
        r = rng(12)
        for _ in range(40):
            x, y = 142 + r() * 120, 24 + r() * 26
            if (x - 140) % 42 < 36:
                R(a, x, y, 2 + r() * 3, 1 + r() * 2, '#e0503a' if r() < 0.5 else '#e8743e')
        for i in range(3):  # grid bars like the old school windows
            x = 140 + i * 42
            for yy in (39, 54, 70):
                R(a, x + 2, yy, 34, 1, '#9a6a46')
            for xx in (x + 10, x + 27):
                R(a, xx, 24, 1, 62, '#9a6a46')
        R(a, 136, 88, 130, 4, '#b47a52')
        pygame.draw.circle(a, C('#8a5a3a'), (129, 40), 7); pygame.draw.circle(a, C('#f8f2e6'), (129, 40), 6)
        R(a, 129, 36, 1, 4, '#3a2a28'); R(a, 129, 40, 3, 1, '#3a2a28')
        # tree outside the windows, fluorescent tube, wall fan
        for cx, cy, rr in ((150, 30, 9), (160, 40, 7), (146, 50, 6), (252, 28, 8), (258, 44, 9), (246, 62, 5)):
            pygame.draw.circle(a, C('#7a8a5a'), (cx, cy), rr); pygame.draw.circle(a, C('#8e9e66'), (cx - 2, cy - 2), max(1, rr - 4))
        for x0, y0, x1, y1 in ((142, 70, 158, 36), (262, 86, 254, 34), (254, 60, 244, 52)):
            pygame.draw.line(a, C('#6a5a44'), (x0, y0), (x1, y1), 2)
        for i in range(3):  # redraw the frames over the leaves
            x = 140 + i * 42
            R(a, x, 22, 38, 2, '#a8744c'); R(a, x, 86, 38, 2, '#a8744c'); R(a, x, 22, 2, 66, '#a8744c'); R(a, x + 36, 22, 2, 66, '#a8744c')
        R(a, 166, 15, 90, 3, '#f8f8f2'); R(a, 166, 18, 90, 1, '#c8c8c0')
        pygame.draw.circle(a, C('#6a6a70'), (129, 63), 7); pygame.draw.circle(a, C('#9a9aa0'), (129, 63), 5)
        for dx_, dy_ in ((-3, -1), (2, -3), (1, 3)):
            R(a, 129 + dx_, 63 + dy_, 2, 2, '#e8e8ee')
        R(a, 128, 70, 3, 6, '#6a6a70')
        R(a, 272, 12, 34, 12, '#cfcfc8'); R(a, 273, 13, 32, 10, '#ecece6'); R(a, 276, 20, 26, 1, '#a8a8a0'); R(a, 300, 15, 3, 1, '#7fb87f')
        R(a, 18, 118, 58, 5, '#8a5a3a'); R(a, 20, 123, 54, 27, '#a06a44'); R(a, 22, 126, 50, 1, '#8a5a3a'); R(a, 44, 132, 6, 2, '#6a4430')
        for x in (150, 214):
            R(a, x, 125, 46, 2, '#f0ebde'); R(a, x, 127, 46, 2, '#c8c0ae')
            R(a, x + 3, 129, 2, 21, '#8c8c92'); R(a, x + 41, 129, 2, 21, '#8c8c92'); R(a, x + 4, 131, 38, 4, '#ddd6c6'); R(a, x + 4, 141, 38, 1, '#8c8c92')
        # her chair (left of her desk) and my black folding chair (by the window)
        R(a, 140, 120, 2, 30, '#8c8c92'); R(a, 140, 120, 2, 10, '#d8d0bc'); R(a, 140, 136, 10, 2, '#d8d0bc'); R(a, 148, 138, 1, 12, '#8c8c92')
        R(a, 268, 118, 3, 32, '#2a2a30'); R(a, 268, 119, 3, 12, '#3a3a42'); R(a, 259, 136, 11, 2, '#2a2a30'); R(a, 260, 138, 1, 12, '#2a2a30')
        R(a, 263, 138, 1, 12, '#3a3a42')
        for i in range(20):
            P(a, 132 + i * 7, 10 + round(math.sin(i * 0.9) * 2), ['#e0484a', '#ffd75a', '#5fbf6a'][i % 3])
    return cached('classroom', W, H, build)


def draw_bday_board(a):
    """Small cork board: the class birthday list (clue for the box code)."""
    def build(s):
        R(s, 0, 0, 40, 30, '#7a4e30'); R(s, 1, 1, 38, 28, '#c89a62')
        for i in range(14):
            P(s, 3 + (i * 7) % 34, 3 + (i * 5) % 24, '#b08450')
        R(s, 4, 4, 32, 5, '#fff6e0'); R(s, 6, 6, 28, 1, '#c87a90')
        for k, (x, y, col) in enumerate(((4, 12, '#e8f4dc'), (21, 12, '#fde2ea'), (4, 21, '#dceaf8'), (21, 21, '#fff2c8'))):
            R(s, x, y, 15, 6, col); R(s, x + 2, y + 2, 9, 1, '#8a7a6a')
            P(s, x + 7, y - 1, '#e0484a')
        P(s, 13, 15, '#f2a6b8'); P(s, 12, 14, '#f2a6b8'); P(s, 14, 14, '#f2a6b8')
    a.blit(cached('bdayboard', 40, 30, build), (270, 36))


def draw_classroom(a, st, epi=False):
    a.blit(classroom_base(), (0, 0))
    R(a, 41, 106, 8, 12, '#dfe8f0'); R(a, 42, 109, 6, 1, '#7aa0c8')
    lotus_icon(a, 34, 92, 2); lotus_icon(a, 44, 96, 1)
    R(a, 198, 82, 10, 6, '#b05a3a'); R(a, 199, 81, 8, 1, '#c87a5a')
    leaf_icon(a, 196, 72); leaf_icon(a, 203, 70); R(a, 202, 76, 1, 5, '#3c8a4a')
    R(a, 231, 117, 9, 9, '#f2a6b8'); R(a, 232, 118, 7, 3, '#bfe0f0'); R(a, 231, 125, 9, 1, '#c87a90')
    for i in range(3):
        P(a, 233 + i * 2, 123, '#c87a90')
    R(a, 240, 119, 1, 3, '#8a6a6a'); berry_icon(a, 239, 121)
    for i in range(10):
        R(a, 294 - i * 1.6, 104 + i * 4, i * 3.2 + 4, 4, '#3c7a4a' if i % 2 else '#4a8a54')
    R(a, 294, 144, 4, 6, '#7a4a2a')
    star_icon(a, 293, 96)
    for i in range(9):
        on = int(G.t * 2 + i) % 3 == 0
        P(a, 284 + (i * 7) % 22, 110 + i * 4, ['#ffd75a', '#e0484a', '#7fb8ff'][i % 3] if on else '#2a5a3a')
    if epi:
        draw_bday_board(a)
        R(a, 156, 131, 34, 4, '#b8b2a4'); R(a, 158, 132, 30, 2, '#6a665e')
        if not st.get('box_open'):
            sparkle(a, 173, 132, G.t * 1.5)
        a.blit(cached('dreamhaze', W, H, lambda s: soft_glow(s, 200, 60, 130, '#fff0d0', 0.3), alpha=True), (0, 0))
        return
    alpha = 0.18 + 0.18 * st['fragment_count']
    o = dict(LOOK['her'])
    o.update(facing=-1, alpha=min(1, alpha), smile=st['fragment_count'] >= 3)
    person(a, 176, 150, o)
    fr = st['frags']
    if not fr['lotus']:
        sparkle(a, 46, 98, G.t)
    if not fr['green']:
        sparkle(a, 205, 74, G.t + 1)
    if not fr['straw']:
        sparkle(a, 236, 114, G.t + 2)
    if not fr['xmas']:
        sparkle(a, 296, 100, G.t + 3)
    a.blit(cached('dreamhaze', W, H, lambda s: soft_glow(s, 200, 60, 130, '#fff0d0', 0.3), alpha=True), (0, 0))


async def my_seat(sc):
    await talk([L('My seat. Same row as hers, just across the aisle, right by the window.', 'Chỗ ngồi của mình. Cùng dãy với cô ấy, chỉ cách một lối đi, ngay cạnh cửa sổ.'),
                L('Everyone thought I liked the window. ...I hardly ever looked out of it.', 'Ai cũng tưởng mình thích ngồi cạnh cửa sổ. ...Mình có mấy khi nhìn ra ngoài đâu.')])


def hub():
    st = G.state

    def F(k, x, y, w, h, en, vi):
        async def act(sc):
            sc.end(k)
        return dict(x=x, y=y, w=w, h=h, label=L(en, vi), show=lambda sc: not st['frags'][k], act=act)

    async def her(sc):
        if st['fragment_count'] < 2:
            await say(L("She is only an outline. I can't remember her face clearly yet.", 'Cô ấy chỉ là một đường viền mờ. Mình chưa nhớ rõ gương mặt ấy.'))
        else:
            await say(L("She's getting clearer. Just a little more.", 'Cô ấy rõ dần rồi. Thêm chút nữa thôi.'))

    async def intro(sc):
        await fade_to(0, 1.2)
        if not st.get('v4intro'):
            st['v4intro'] = True
            await talk([L('...This classroom. 9/1.', '...Lớp học này. 9/1.'),
                         L('Everything is warmer than I remember. Or maybe this is how I remember it.', 'Mọi thứ ấm hơn mình nhớ. Hay đây chính là cách mình nhớ về nó.'),
                         L('The memories are in pieces. Lotus, green, Christmas, strawberries...', 'Ký ức vỡ thành từng mảnh. Hoa sen, màu xanh, Giáng sinh, dâu tây...')])

    def look(sc):
        o = dict(LOOK['meWarm'])
        o['smile'] = False
        return o
    return explore(dict(
        width=W, floorY=168, startX=110, facing=1, speed=56,
        draw=lambda a, cam, sc: draw_classroom(a, st),
        look=look,
        hotspots=[
            F('lotus', 32, 92, 22, 28, 'Memory: the lotus vase', 'Ký ức: lọ hoa sen'),
            F('green', 192, 68, 20, 22, 'Memory: something green', 'Ký ức: một màu xanh'),
            F('straw', 218, 108, 26, 18, 'Memory: the old phone', 'Ký ức: chiếc điện thoại cũ'),
            F('xmas', 278, 94, 34, 56, 'Memory: the little tree', 'Ký ức: cây thông nhỏ'),
            dict(x=160, y=118, w=26, h=32, label=L('Her', 'Cô ấy'), act=her),
            dict(x=256, y=118, w=16, h=32, label=L('My seat', 'Chỗ ngồi của mình'), act=my_seat, at=258),
        ],
        init=lambda sc: sc.run(intro)))


def dream_backdrop(a):
    def build(s):
        grad_v(s, 0, 0, W, H, ['#e8b8c0', '#f2c8b0', '#f8dcb8'])
        soft_glow(s, 160, 90, 150, '#fff4dc', 0.45)
    a.blit(cached('dreambg', W, H, build), (0, 0))
    for i in range(14):
        t = G.t * 0.3 + i * 1.7
        P(a, (i * 53 + math.sin(t) * 20 + 400) % W, H - (t * 12 + i * 23) % H, '#fff6e0')


def game_title(s, en, vi):
    t = tr(L(en, vi))
    w = FONT.width(t, 2)
    panel(s, (SW - w) / 2 - 14, 44, w + 28, 26, False)
    FONT.draw(s, t, (SW - w) / 2, 53, UI['gold'], 2)


def hint(s, en, vi):
    if G.dlg or G.menu:
        return
    t = tr(L(en, vi))
    FONT.draw(s, t, (SW - FONT.width(t, 2)) / 2, SH - 28, C('#6b4a4a'), 2)


def mouse_in(x, y, w, h):
    return x <= G.mouse[0] < x + w and y <= G.mouse[1] < y + h


# ---------------- #1 Lotus: class photo jigsaw ----------------
class GameLotus(Scene):
    TW, TH, OX, OY = 40, 30, 100, 46

    def init(self):
        self.img = class_photo()
        while True:
            o = list(range(9))
            random.shuffle(o)
            if sum(1 for i, v in enumerate(o) if v == i) <= 1:
                break
        self.order = o
        self.sel = -1
        self.cur = 0
        self.solved = False
        self.ready = False
        E.spawn(self.intro())

    async def intro(self):
        await fade_to(0, 1)
        await talk([L("Our class photo. On the first day, the teacher read her name aloud, paused, and smiled: 'Like a lotus.'", 'Ảnh lớp mình. Ngày đầu tiên, cô giáo đọc tên cô ấy, ngừng một chút rồi mỉm cười: "Như một đoá sen."'),
                    L('After that, someone always put a lotus in the vase on the teacher\'s desk. For her.', 'Từ đó, lúc nào cũng có ai đó cắm một bông sen vào lọ trên bàn cô giáo. Vì cô ấy.'),
                    L("It's torn into pieces. Swap the pieces to put her face back together.", 'Ảnh bị xé vụn rồi. Đổi chỗ các mảnh để ghép lại gương mặt cô ấy.')])
        self.ready = True

    def draw(self, a):
        tw, th, ox, oy = self.TW, self.TH, self.OX, self.OY
        dream_backdrop(a)
        R(a, ox - 5, oy - 5, 130, 100, '#8a5a3a'); R(a, ox - 3, oy - 3, 126, 96, '#c48a5a')
        for i, p in enumerate(self.order):
            sx, sy = (p % 3) * tw, (p // 3) * th
            dx, dy = ox + (i % 3) * tw, oy + (i // 3) * th
            a.blit(self.img, (dx, dy), (sx, sy, tw, th))
            if not self.solved:
                R(a, dx, dy, tw, 1, 'rgba(90,50,40,0.5)'); R(a, dx, dy, 1, th, 'rgba(90,50,40,0.5)')
        lotus_icon(a, ox - 18, oy + 74, 2)
        if self.solved:
            a.blit(cached('photoglow', W, H, lambda s: soft_glow(s, 160, 92, 50, '#fff6dc', 0.6), alpha=True), (0, 0))
            sparkle(a, 161, 90, G.t * 2); sparkle(a, 140, 70, G.t * 2 + 1); sparkle(a, 190, 110, G.t * 2 + 2)

    def draw_ui(self, s):
        tw, th, ox, oy = self.TW, self.TH, self.OX, self.OY
        game_title(s, 'Fragment 1: Lotus', 'Mảnh 1: Hoa sen')
        if self.solved or not self.ready:
            return
        c, sel = self.cur, self.sel
        if sel >= 0:
            brackets(s, (ox + (sel % 3) * tw) * 2, (oy + (sel // 3) * th) * 2, tw * 2, th * 2, UI['gold'])
        brackets(s, (ox + (c % 3) * tw) * 2 + 4, (oy + (c // 3) * th) * 2 + 4, tw * 2 - 8, th * 2 - 8, UI['text'])
        hint(s, 'Click two pieces to swap them  (arrows + Space)', 'Bấm hai mảnh để đổi chỗ  (mũi tên + Space)')

    def pick(self, i):
        if self.solved or not self.ready:
            return
        self.cur = i
        if self.sel < 0:
            self.sel = i
            E.AU.play('click')
            return
        if self.sel == i:
            self.sel = -1
            return
        o = self.order
        o[self.sel], o[i] = o[i], o[self.sel]
        self.sel = -1
        E.AU.play('swap')
        if all(v == k for k, v in enumerate(o)):
            E.spawn(self.win())

    async def win(self):
        self.solved = True
        E.AU.play('success')
        G.fx['flash'] = 0.6
        await wait(1.2)
        await say(L("There she is. Smiling at the camera... and I'm in the back row, looking at her instead.", 'Cô ấy đây rồi. Mỉm cười với máy ảnh... còn mình ở hàng sau, chỉ nhìn cô ấy.'))
        await say(L('"I used to think... all I had to do was say it..."', '"Mình đã từng nghĩ... chỉ cần nói ra thôi..."'))
        self.end()

    def key(self, k):
        if not self.ready:
            return
        c = self.cur
        if k == 'left':
            self.cur = c - 1 if c % 3 else c + 2
        elif k == 'right':
            self.cur = c + 1 if c % 3 < 2 else c - 2
        elif k == 'up':
            self.cur = (c + 6) % 9
        elif k == 'down':
            self.cur = (c + 3) % 9
        elif k == 'ok':
            self.pick(c)
        if k != 'ok':
            E.AU.play('move')

    def click(self, x, y):
        i, j = int((x - self.OX) // self.TW), int((y - self.OY) // self.TH)
        if 0 <= i < 3 and 0 <= j < 3:
            self.pick(j * 3 + i)


# ---------------- #2 Green: find the green things ----------------
def mix_hex(c1, c2, k):
    a, b = C(c1), C(c2)
    return tuple(int(round(a[i] + (b[i] - a[i]) * k)) for i in range(3)) + (255,)


def _obj(id_, g, x, y, w, h, col, fn):
    return dict(id=id_, g=g, x=x, y=y, w=w, h=h, col=col, draw=fn)


GREEN_OBJS = [
    _obj('plant', True, 230, 64, 20, 30, '#4fae5a', lambda a, c: (R(a, 234, 84, 12, 9, '#a0603a'), R(a, 238, 66, 3, 18, c), R(a, 232, 70, 6, 4, c), R(a, 241, 68, 7, 4, c), R(a, 233, 76, 5, 3, c), R(a, 242, 74, 6, 3, c))),
    _obj('notebook', True, 58, 112, 22, 9, '#3f9a5a', lambda a, c: (R(a, 60, 114, 18, 5, c), R(a, 60, 113, 18, 1, '#f4ecdc'), R(a, 62, 116, 6, 1, '#f4ecdc'))),
    _obj('ribbon', True, 194, 100, 14, 10, '#58c070', lambda a, c: (R(a, 196, 103, 4, 3, c), R(a, 202, 103, 4, 3, c), R(a, 200, 104, 2, 2, c), R(a, 199, 106, 2, 3, c), R(a, 202, 106, 2, 3, c))),
    _obj('bottle', True, 148, 98, 10, 22, '#5fc08a', lambda a, c: (R(a, 150, 104, 6, 15, c), R(a, 151, 101, 4, 3, '#e8e2d8'), R(a, 151, 108, 1, 8, 'rgba(255,255,255,0.4)'))),
    _obj('umbrella', True, 112, 40, 14, 40, '#4a9a6a', lambda a, c: (R(a, 118, 42, 2, 3, '#6a4430'), R(a, 115, 45, 8, 28, c), R(a, 117, 45, 1, 28, 'rgba(0,0,0,0.15)'), R(a, 118, 73, 2, 5, '#6a4430'), R(a, 116, 77, 3, 2, '#6a4430'))),
    _obj('apple', False, 98, 110, 10, 10, '#d84a40', lambda a, c: (R(a, 100, 113, 7, 6, c), R(a, 101, 112, 5, 1, c), R(a, 103, 110, 1, 2, '#6a4430'))),
    _obj('pencilcase', False, 114, 113, 24, 7, '#4a6ac8', lambda a, c: (R(a, 116, 114, 20, 5, c), R(a, 116, 114, 20, 1, '#8aa0e0'))),
    _obj('bag', False, 16, 136, 26, 24, '#8a5a3a', lambda a, c: (R(a, 18, 140, 22, 20, c), R(a, 22, 136, 14, 5, c), R(a, 24, 138, 10, 2, '#f3d6b4'), R(a, 20, 148, 18, 1, 'rgba(0,0,0,0.2)'))),
    _obj('chalk', False, 18, 50, 14, 10, '#eeeae0', lambda a, c: (R(a, 20, 53, 10, 6, c), R(a, 21, 51, 2, 2, c), R(a, 24, 51, 2, 2, c))),
    _obj('book', False, 34, 46, 10, 14, '#8a5ab0', lambda a, c: (R(a, 36, 48, 6, 11, c), R(a, 37, 50, 4, 1, '#d8c8e8'))),
    _obj('pencil', False, 84, 114, 14, 6, '#e8c040', lambda a, c: (R(a, 86, 117, 10, 2, c), P(a, 96, 117, '#3a3030'), R(a, 85, 117, 1, 2, '#f2a0a0'))),
    _obj('ball', False, 258, 146, 14, 14, '#e8843a', lambda a, c: (R(a, 261, 148, 8, 11, c), R(a, 259, 150, 12, 7, c), R(a, 264, 148, 1, 11, 'rgba(0,0,0,0.2)'))),
]


def green_room(a):
    R(a, 0, 0, W, 150, '#f0d4b4'); dith(a, 0, 0, W, 60, '#f6e0c4', 0.5)
    R(a, 0, 150, W, 30, '#c4885a')
    for i in range(5):
        R(a, 0, 154 + i * 6, W, 1, '#b07650')
    R(a, 10, 59, 50, 3, '#8a5a3a')
    R(a, 196, 20, 76, 70, '#a8744c'); grad_v(a, 199, 23, 70, 64, ['#a6c8e0', '#d2e6ee', '#f6e8cc']); R(a, 233, 23, 2, 64, '#a8744c')
    R(a, 192, 90, 84, 4, '#b47a52')
    R(a, 40, 120, 130, 5, '#a06a44'); R(a, 44, 125, 4, 25, '#8a5a3a'); R(a, 162, 125, 4, 25, '#8a5a3a')
    R(a, 186, 98, 24, 3, '#8a5a3a'); R(a, 188, 101, 3, 49, '#8a5a3a'); R(a, 205, 101, 3, 49, '#8a5a3a'); R(a, 186, 124, 24, 3, '#8a5a3a')
    R(a, 116, 40, 6, 2, '#6a4430')


class GameGreen(Scene):
    def init(self):
        self.found = {}
        self.count = 0
        self.shake = None
        self.shake_t = 0
        self.ready = False
        self.cur = 0
        self.kb = False
        E.spawn(self.intro())

    async def intro(self):
        await fade_to(0, 1)
        await talk([L('Green was her favourite colour. Her ribbon, her notebook, the plant she watered every morning.', 'Xanh lá là màu cô ấy thích nhất. Dải ruy băng, cuốn vở, chậu cây cô ấy tưới mỗi sáng.'),
                    L('The memory has faded. Find the 5 green things to bring it back.', 'Ký ức đã phai màu. Tìm 5 món đồ màu xanh để làm nó sống lại.')])
        self.ready = True

    def left(self):
        return [o for o in GREEN_OBJS if not self.found.get(o['id'])]

    def update(self, dt):
        if self.shake_t > 0:
            self.shake_t -= dt

    def draw(self, a):
        a.blit(cached('greenroom', W, H, green_room), (0, 0))
        for o in GREEN_OBJS:
            vivid = self.found.get(o['id'])
            c = C(o['col']) if vivid else mix_hex(o['col'], '#b9a58e', 0.62)
            if self.shake_t > 0 and self.shake is o:
                tmp = pygame.Surface((W, H), pygame.SRCALPHA)
                o['draw'](tmp, c)
                a.blit(tmp, (round(math.sin(G.t * 60) * 2), 0))
            else:
                o['draw'](a, c)
            if vivid:
                sparkle(a, o['x'] + o['w'] - 2, o['y'] + 2, G.t + o['x'])
        if self.count >= 5:
            a.blit(cached('greenwash', W, H, lambda s: soft_glow(s, 160, 90, 180, '#c8f0b0', 0.3), alpha=True), (0, 0))

    def draw_ui(self, s):
        game_title(s, 'Fragment 2: Green   %d/5' % self.count, 'Mảnh 2: Màu xanh   %d/5' % self.count)
        if not self.ready or self.count >= 5:
            return
        lst = self.left()
        hov = next((q for q in lst if mouse_in(q['x'], q['y'], q['w'], q['h'])), None)
        if hov:
            brackets(s, hov['x'] * 2, hov['y'] * 2, hov['w'] * 2, hov['h'] * 2, UI['gold'])
        elif lst and self.kb:
            o = lst[self.cur % len(lst)]
            brackets(s, o['x'] * 2, o['y'] * 2, o['w'] * 2, o['h'] * 2, UI['text'])
        hint(s, 'Click the green things  (arrows to cycle + Space)', 'Bấm vào đồ màu xanh  (mũi tên để chọn + Space)')

    def pick(self, o):
        if not self.ready or self.count >= 5 or self.found.get(o['id']):
            return
        if o['g']:
            self.found[o['id']] = True
            self.count += 1
            E.AU.play('pick')
            E.AU.play('sparkle')
            if self.count >= 5:
                E.spawn(self.win())
        else:
            E.AU.play('wrong')
            self.shake = o
            self.shake_t = 0.3

    async def win(self):
        E.AU.play('success')
        self.ready = False
        await wait(1)
        await say(L('Summer. Everything was green, and we thought it would last forever.', 'Mùa hè. Mọi thứ đều xanh, và tụi mình tưởng nó sẽ kéo dài mãi.'))
        self.end()

    def key(self, k):
        lst = self.left()
        if not lst:
            return
        self.kb = True
        if k in ('left', 'up'):
            self.cur = (self.cur + len(lst) - 1) % len(lst)
            E.AU.play('move')
        elif k in ('right', 'down', 'tab'):
            self.cur = (self.cur + 1) % len(lst)
            E.AU.play('move')
        elif k == 'ok':
            self.pick(lst[self.cur % len(lst)])

    def click(self, x, y):
        self.kb = False
        for o in self.left():
            if o['x'] <= x < o['x'] + o['w'] and o['y'] <= y < o['y'] + o['h']:
                self.pick(o)
                return


# ---------------- #3 Christmas: repeat the melody of the lights ----------------
class GameXmas(Scene):
    SEQ = [2, 2, 3, 1, 0, 1, 2]
    ROUNDS = [3, 5, 7]
    B = [(140, 84, '#ff5a5a', '#6a2a2a'), (176, 76, '#ffd75a', '#6a5a2a'), (146, 116, '#6aff8a', '#2a5a3a'), (180, 112, '#7ab8ff', '#2a3a6a')]
    KEYS = {'1': 0, '2': 1, '3': 2, '4': 3, 'left': 0, 'up': 1, 'right': 3, 'down': 2}

    def init(self):
        self.lit = -1
        self.lit_t = 0
        self.phase = 'wait'
        self.pos = 0
        self.round = 0
        self.done = False
        E.spawn(self.intro())

    async def intro(self):
        G.fx['snow'] = 0.15
        await fade_to(0, 1)
        await talk([L('Christina and Thomas. She wrote it on the frosty window: CHRIS + TMAS.', 'Christina và Thomas. Cô ấy viết lên ô cửa kính phủ sương: CHRIS + TMAS.'),
                    L('"Put our names together and you get Christmas," she laughed. "We\'re a holiday."', '"Ghép tên hai đứa lại là thành Christmas," cô ấy cười. "Tụi mình là một ngày lễ đó."'),
                    L('The tree lights blinked a little song. She hummed it all evening.', 'Những bóng đèn trên cây thông nháy theo một khúc nhạc nhỏ. Cô ấy ngân nga nó suốt buổi tối.'),
                    L('Watch the lights, then play the song back.', 'Nhìn các bóng đèn, rồi chơi lại khúc nhạc.')])
        await self.show()

    async def show(self):
        self.phase = 'show'
        await wait(0.7)
        for i in range(self.ROUNDS[self.round]):
            self.lit = self.SEQ[i]
            E.AU.play('note', self.SEQ[i])
            await wait(0.42)
            self.lit = -1
            await wait(0.16)
        self.phase = 'input'
        self.pos = 0

    def update(self, dt):
        if self.lit_t > 0:
            self.lit_t -= dt
            if self.lit_t <= 0 and self.phase == 'input':
                self.lit = -1

    def draw(self, a):
        def build(s):
            grad_v(s, 0, 0, W, H, ['#18203a', '#202a48', '#2a3456'])
            R(s, 40, 20, 240, 120, '#3a3428'); grad_v(s, 44, 24, 232, 112, ['#1a2040', '#2a3058', '#3a4068'])
            R(s, 158, 24, 4, 112, '#3a3428'); R(s, 44, 78, 232, 3, '#3a3428')
            R(s, 0, 140, W, 40, '#5a3a40'); dith(s, 0, 140, W, 40, '#6a4448', 0.3)
            R(s, 36, 138, 248, 4, '#7a4a50')
            for i in range(18):
                R(s, 160 - i * 2.2, 60 + i * 4, i * 4.4 + 2, 4, '#2e6a3e' if i % 2 else '#3a7a4a')
            R(s, 157, 132, 6, 8, '#6a4430')
            R(s, 134, 136, 14, 8, '#c84a4a'); R(s, 140, 136, 2, 8, '#ffd75a'); R(s, 172, 134, 12, 10, '#4a7ac8'); R(s, 172, 138, 12, 2, '#f4f1ea')
        a.blit(cached('xmasroom', W, H, build), (0, 0))
        star_icon(a, 157, 52)
        for i, (x, y, c, d) in enumerate(self.B):
            on = self.lit == i or (self.done and int(G.t * 4 + i) % 2 == 0)
            if on:
                a.blit(cached('bulbglow%d' % i, 30, 30, lambda s, c=c: glow(s, 15, 15, 14, c, 0.7), alpha=True), (x - 15, y - 15))
            col = c if on else d
            R(a, x - 3, y - 3, 7, 7, col); R(a, x - 2, y - 4, 5, 9, col); R(a, x - 4, y - 2, 9, 5, col)
            R(a, x - 1, y - 6, 3, 2, '#c8c0a0')
            if on:
                P(a, x - 1, y - 2, '#ffffff')

    def draw_ui(self, s):
        game_title(s, 'Fragment 3: ChrisTmas', 'Mảnh 3: ChrisTmas')
        frost = 'CHRIS + TMAS'
        FONT.draw(s, frost, 92 * 2 - FONT.width(frost, 2) // 2, 196, C('#cfe0f4'), 2)
        FONT.draw(s, '♥', 236 * 2, 196, C('#f2b0c0'), 2)
        for i, (x, y, c, d) in enumerate(self.B):
            FONT.draw(s, str(i + 1), x * 2 - 3, y * 2 + 18, C('#d8d0f0'), 2)
        if self.done:
            return
        dots = self.ROUNDS[self.round] if self.round < 3 else 0
        for i in range(dots):
            s.fill(UI['gold'] if i < self.pos else C('#5a5080'), (SW // 2 - dots * 9 + i * 18, 290, 10, 10))
        if self.phase == 'input':
            hint(s, 'Your turn: click the lights or press 1-4', 'Đến lượt bạn: bấm đèn hoặc phím 1-4')
        elif self.phase == 'show':
            hint(s, 'Listen...', 'Lắng nghe...')
        FONT.draw(s, tr(L('Round ', 'Vòng ')) + '%d/3' % min(3, self.round + 1), 20, 300, C('#d8d0f0'), 2)

    def press(self, i):
        if self.phase != 'input' or self.done:
            return
        self.lit = i
        self.lit_t = 0.25
        E.AU.play('note', i)
        if i != self.SEQ[self.pos]:
            self.phase = 'wait'
            E.AU.play('wrong')
            E.spawn(self.retry())
            return
        self.pos += 1
        if self.pos >= self.ROUNDS[self.round]:
            self.phase = 'wait'
            self.round += 1
            G.fx['snow'] = min(1, 0.15 + self.round * 0.3)
            if self.round >= len(self.ROUNDS):
                E.spawn(self.win())
            else:
                E.AU.play('confirm')
                E.spawn(self.show())

    async def retry(self):
        await say(L('Hmm... not quite. Listen again.', 'Hừm... chưa đúng. Nghe lại nhé.'))
        await self.show()

    async def win(self):
        self.done = True
        await wait(0.5)
        E.AU.music('xmas')
        await wait(3)
        await say(L('Then she said, "See you after the holidays." I wanted to say so much more. I said nothing.', 'Rồi cô ấy nói: "Hẹn gặp lại sau kỳ nghỉ nhé." Mình muốn nói nhiều hơn thế. Nhưng mình chẳng nói gì.'))
        await say(L('"Back then... why did I stay silent?"', '"Lúc đó... sao mình lại im lặng?"'))
        await fade_to(1, 1)
        G.fx['snow'] = 0
        E.AU.music('dream')
        self.end()

    def key(self, k):
        if k in self.KEYS:
            self.press(self.KEYS[k])

    def click(self, x, y):
        for i, (bx, by, c, d) in enumerate(self.B):
            if abs(x - bx) < 9 and abs(y - by) < 9:
                self.press(i)


# ---------------- #4 Strawberry: find her old online nickname ----------------
def _av_cloud(a, x, y):
    R(a, x + 1, y + 3, 7, 3, '#e8f2ff'); R(a, x + 2, y + 2, 3, 1, '#e8f2ff'); R(a, x + 5, y + 1, 2, 2, '#e8f2ff'); R(a, x, y, 9, 8, 'rgba(90,140,220,0.35)')


def _av_candy(a, x, y):
    R(a, x + 2, y + 1, 5, 4, '#f6b8d0'); R(a, x + 1, y + 2, 7, 2, '#f6b8d0'); P(a, x + 3, y + 2, '#fde0ec'); R(a, x + 4, y + 5, 1, 3, '#d8c8a8')


def _av_cat(a, x, y):
    R(a, x + 1, y + 2, 7, 6, '#c8c0b8'); P(a, x + 1, y + 1, '#c8c0b8'); P(a, x + 7, y + 1, '#c8c0b8'); P(a, x + 3, y + 4, '#2a1c1c'); P(a, x + 5, y + 4, '#2a1c1c')


def _av_bun(a, x, y):
    R(a, x + 1, y + 3, 7, 5, '#f4ecdc'); R(a, x + 2, y + 2, 5, 1, '#f4ecdc'); P(a, x + 4, y + 2, '#d8c8a8')


NICKS = [
    dict(n='Mây Xanh', av=_av_cloud, no=L('Mây Xanh was our class monitor. Always online, always serious.', 'Mây Xanh là lớp trưởng. Lúc nào cũng online, lúc nào cũng nghiêm túc.')),
    dict(n='Kẹo Bông', av=_av_candy, no=L('Kẹo Bông... pink and sweet, but no tiny seeds. That was Hà from the front row.', 'Kẹo Bông... hồng và ngọt, nhưng không có hạt li ti nào. Đó là Hà bàn đầu.')),
    dict(n='Sen Hồng', av=lambda a, x, y: lotus_icon(a, x + 1, y), no=L("Too obvious. Anything with 'lotus' in it was too close to her real name. She'd never.", 'Lộ quá. Cái gì dính tới "sen" là quá gần tên thật của cô ấy, cô ấy không đời nào dùng.')),
    dict(n='Dâu Tây', av=lambda a, x, y: berry_icon(a, x + 1, y), ok=True),
    dict(n='Mèo Ú', av=_av_cat, no=L('Mèo Ú was Tuấn from the back row.', 'Mèo Ú là thằng Tuấn bàn cuối.')),
    dict(n='Bánh Bao', av=_av_bun, no=L('Bánh Bao only ever posted song lyrics. Not her.', 'Bánh Bao chỉ toàn đăng lời bài hát. Không phải cô ấy.')),
]
NICK_CLUES = [L('Clue: Something red, with tiny seeds on the outside.', 'Gợi ý: Một thứ màu đỏ, có hạt li ti bên ngoài.'),
              L('Clue: Sweet... and a little sour.', 'Gợi ý: Ngọt... và hơi chua.'),
              L('Clue: She ended every message with a tiny red fruit.', 'Gợi ý: Tin nhắn nào cô ấy cũng kết thúc bằng một trái cây nhỏ màu đỏ.')]
CHAT_LOG = [L('???: u there?', '???: lên mạng chưa?'), L('???: math test tmr!!', '???: mai kiểm tra Toán đó!!'),
            L('me: i know...', 'mình: biết rồi...'), L('???: good night :)', '???: ngủ ngon nha :)')]
ROW_X, ROW_Y, ROW_H, ROW_W = 72, 46, 16, 100


def chat_room(a):
    grad_v(a, 0, 0, W, H, ['#1c2030', '#242a3c', '#2c3346'])
    R(a, 0, 150, W, 30, '#5a3e3a'); R(a, 0, 150, W, 2, '#7a5448')
    R(a, 52, 14, 216, 140, '#d8d0c0'); R(a, 52, 14, 216, 2, '#ece6da'); R(a, 52, 152, 216, 2, '#a8a090')
    R(a, 60, 22, 200, 124, '#e6ecf4'); R(a, 60, 22, 200, 10, '#4a6ab8'); R(a, 62, 24, 6, 6, '#f2c050')
    R(a, 68, 38, 108, 104, '#ffffff'); R(a, 68, 38, 108, 1, '#b8c4d8')
    R(a, 182, 38, 72, 104, '#f6f8fc'); R(a, 182, 38, 72, 1, '#b8c4d8')
    R(a, 140, 154, 40, 6, '#c8c0b0'); R(a, 120, 160, 80, 4, '#a8a090')
    berry_icon(a, 270, 136, 1)


class GameStraw(Scene):
    def init(self):
        self.clue = 0
        self.ready = False
        self.won = False
        self.wrong = {}
        self.cur = 0
        self.kb = False
        E.spawn(self.intro())

    async def intro(self):
        await fade_to(0, 1)
        await talk([L('Our old chat app. Every night, one little name on that list made my heart jump.', 'Ứng dụng chat ngày xưa. Tối nào cũng có một cái tên nhỏ trong danh sách làm tim mình nhảy lên.'),
                    L('Online she never used her real name. Which one was her?', 'Lên mạng cô ấy không bao giờ dùng tên thật. Cái tên nào là cô ấy?'), NICK_CLUES[0]])
        self.ready = True

    def row_hit(self, x, y):
        for i in range(len(NICKS)):
            if ROW_X - 2 <= x < ROW_X + ROW_W and ROW_Y + i * ROW_H - 3 <= y < ROW_Y + i * ROW_H + ROW_H - 3:
                return i
        return -1

    def draw(self, a):
        a.blit(cached('chatroom', W, H, chat_room), (0, 0))
        for i, nk in enumerate(NICKS):
            y = ROW_Y + i * ROW_H
            on = self.won and nk.get('ok')
            if on:
                R(a, ROW_X - 2, y - 3, ROW_W, ROW_H - 2, '#ffe6ec')
            P(a, ROW_X, y + 3, '#c8c8c8' if self.wrong.get(i) else '#5fbf6a')
            P(a, ROW_X + 1, y + 3, '#c8c8c8' if self.wrong.get(i) else '#5fbf6a')
            nk['av'](a, ROW_X + 4, y)
            if on:
                sparkle(a, ROW_X + ROW_W - 8, y + 2, G.t * 2)

    def draw_ui(self, s):
        game_title(s, 'Fragment 4: Dâu Tây', 'Mảnh 4: Dâu Tây')
        FONT.draw(s, 'Chat 2016', 72 * 2, 25 * 2 + 1, C('#ffffff'), 1)
        for i, nk in enumerate(NICKS):
            col = C('#a8a8b0') if self.wrong.get(i) else C('#c03a5a') if (self.won and nk.get('ok')) else C('#2a2c48')
            FONT.draw(s, nk['n'], (ROW_X + 16) * 2, (ROW_Y + i * ROW_H) * 2 + 2, col, 2)
        for k, ln in enumerate(CHAT_LOG):
            for j, part in enumerate(FONT.wrap(tr(ln), 136, 1)):
                FONT.draw(s, part, 186 * 2, 44 * 2 + k * 40 + j * 12, C('#3a3c58'), 1)
        if not self.ready or self.won:
            return
        hov = self.row_hit(G.mouse[0], G.mouse[1])
        sel = hov if hov >= 0 else (self.cur if self.kb else -1)
        if sel >= 0:
            brackets(s, (ROW_X - 2) * 2, (ROW_Y + sel * ROW_H - 3) * 2, ROW_W * 2, (ROW_H - 2) * 2, UI['gold'] if hov >= 0 else UI['text'])
        if not G.dlg:
            c = tr(NICK_CLUES[self.clue])
            w = FONT.width(c, 2)
            panel(s, (SW - w) / 2 - 12, 316, w + 24, 26, False)
            FONT.draw(s, c, (SW - w) / 2, 325, UI['gold'], 2)

    def pick(self, i):
        if not self.ready or self.won or self.wrong.get(i) or i < 0:
            return
        E.spawn(self._pick(i))

    async def _pick(self, i):
        nk = NICKS[i]
        if nk.get('ok'):
            self.won = True
            E.AU.play('success')
            G.fx['flash'] = 0.5
            await wait(1)
            await say(L('Dâu Tây. "Strawberry." Every night at nine, that little strawberry turned green.', 'Dâu Tây. Đúng chín giờ tối nào, trái dâu nhỏ ấy cũng chuyển sang màu xanh: online.'))
            await say(L('We typed until midnight about everything... except the one thing that mattered.', 'Tụi mình gõ tới nửa đêm đủ thứ chuyện... trừ đúng một điều quan trọng nhất.'))
            self.end()
        else:
            self.wrong[i] = True
            E.AU.play('wrong')
            self.ready = False
            await say(nk['no'])
            if self.clue < len(NICK_CLUES) - 1:
                self.clue += 1
            self.ready = True

    def key(self, k):
        self.kb = True
        n = len(NICKS)
        if k in ('up', 'left'):
            self.cur = (self.cur + n - 1) % n
            E.AU.play('move')
        elif k in ('down', 'right', 'tab'):
            self.cur = (self.cur + 1) % n
            E.AU.play('move')
        elif k == 'ok':
            self.pick(self.cur)

    def click(self, x, y):
        self.kb = False
        self.pick(self.row_hit(x, y))


# ---------------- #5 Final: the class photo, then her ----------------
class FinalPhoto(Scene):
    PARTS = [(0, 0), (60, 0), (0, 45), (60, 45)]
    FROM = [(-70, -60), (330, -60), (-70, 190), (330, 190)]
    OX, OY = 100, 40

    def init(self):
        self.img = class_photo()
        self.k = 0
        self.framed = False
        self.mode = 'class'
        self.her = her_photo() or her_fallback()
        self.reveal = 0.0
        self.mask = None
        E.spawn(self.run())

    async def run(self):
        E.AU.music('dream')
        await fade_to(0, 1)
        await say(L('Four fragments. A lotus. Her colour. Our names. Her nickname.', 'Bốn mảnh ký ức. Một đoá sen. Màu cô ấy thích. Tên hai đứa. Biệt danh của cô ấy.'))
        E.AU.play('sparkle')

        def fk(t):
            self.k = ease(t)
        await tween(2.2, fk)
        self.framed = True
        E.AU.play('chime')
        G.fx['flash'] = 0.8
        await wait(1.2)
        await talk([L('Class 9/1. Everyone is here.', 'Lớp 9/1. Đủ cả mọi người.'),
                    L('And her... right in the middle. Right there, the whole time.', 'Và cô ấy... ngay chính giữa. Vẫn luôn ở đó.')])
        # her picture: a slow pixel-dissolve inside a photo frame
        await fade_to(1, 1.2, '#fff')
        self.mode = 'her'
        await fade_to(0, 1.2)
        E.AU.play('chime')

        def fr(t):
            self.reveal = t
        await tween(4.0, fr)
        await wait(0.8)
        await talk([L('...This is how I remember her. Not the wedding photo. This.', '...Đây mới là cô ấy trong trí nhớ của mình. Không phải tấm ảnh cưới. Mà là thế này.'),
                    L('Christina. Lotus. "Dâu Tây". Glasses slipping down, a drink in her hand, laughing at something I said.', 'Christina. Hoa sen. "Dâu Tây". Cặp kính hơi trễ xuống, ly nước trên tay, cười vì một câu gì đó mình vừa nói.'),
                    L('I never told her. Not once.', 'Mình chưa từng nói với cô ấy. Chưa một lần.')])
        await fade_to(1, 1.5, '#fff')
        self.end()

    def draw(self, a):
        dream_backdrop(a)
        if self.mode == 'class':
            ox, oy = self.OX, self.OY
            if self.framed:
                R(a, ox - 6, oy - 6, 132, 102, '#8a5a3a'); R(a, ox - 4, oy - 4, 128, 98, '#e8c89a')
            for i, (px, py) in enumerate(self.PARTS):
                x = round(lerp(self.FROM[i][0], ox + px, self.k))
                y = round(lerp(self.FROM[i][1], oy + py, self.k))
                a.blit(self.img, (x, y), (px, py, 60, 45))
            if self.framed:
                for i, n in enumerate(('lotus', 'green', 'xmas', 'straw')):
                    frag_icon(a, ox + 6 + i * 30, oy + 98, n, True, 1)
                sparkle(a, ox + 60, oy + 48, G.t * 2); sparkle(a, ox + 10, oy + 10, G.t * 2 + 1); sparkle(a, ox + 112, oy + 80, G.t * 2 + 2)
            return
        img = self.her
        w, h = img.get_size()
        x, y = (W - w) // 2, (H - h) // 2 + 4
        R(a, x - 7, y - 7, w + 14, h + 14, '#8a5a3a'); R(a, x - 5, y - 5, w + 10, h + 10, '#f6ead6'); R(a, x - 2, y - 2, w + 4, h + 4, '#d8b890')
        R(a, x, y, w, h, '#f2dcc0')
        # pixel dissolve: reveal 3x3 cells in a fixed random order
        cells_w, cells_h = (w + 2) // 3, (h + 2) // 3
        total = cells_w * cells_h
        n = int(total * clamp01(self.reveal))
        if n >= total:
            a.blit(img, (x, y))
        else:
            if self.mask is None:
                self.mask = (0, pygame.Surface((w, h), pygame.SRCALPHA))
            if self.mask[0] < n:
                surf = self.mask[1]
                for idx in self.cell_order(total)[self.mask[0]:n]:
                    cx, cy = (idx % cells_w) * 3, (idx // cells_w) * 3
                    surf.blit(img, (cx, cy), (cx, cy, 3, 3))
                self.mask = (n, surf)
            a.blit(self.mask[1], (x, y))
        lotus_icon(a, x - 18, y + h - 10, 2)
        if self.reveal >= 1:
            sparkle(a, x + w - 6, y + 8, G.t * 2); sparkle(a, x + 10, y + h - 14, G.t * 2 + 2)

    def cell_order(self, total):
        if getattr(self, '_ord', None) is None or len(self._ord) != total:
            o = list(range(total))
            random.Random(7).shuffle(o)
            self._ord = o
        return self._ord


def clamp01(v):
    return 0 if v < 0 else 1 if v > 1 else v


FRAG_GAMES = {'lotus': GameLotus, 'green': GameGreen, 'xmas': GameXmas, 'straw': GameStraw}


# ---------------- epilogue: the box in her desk ----------------
LOCK_CODE = '012345'
def lock_room(a):
    grad_v(a, 0, 0, W, H, ['#3a2a30', '#4a3438', '#5a3e3a'])
    soft_glow(a, 160, 96, 120, '#ffe8c0', 0.25)
    R(a, 0, 132, W, 48, '#7a4e36'); R(a, 0, 132, W, 2, '#9a6a4a')
    for i in range(4):
        R(a, 0, 140 + i * 10, W, 1, '#6a4430')


class LockBox(Scene):
    WX, WY, WW, WH = 98, 74, 18, 30   # first wheel (art coords), spacing 22

    def init(self):
        self.d = [0] * 6
        self.cur = 0
        self.shake = 0.0
        self.open_k = 0.0
        self.busy = False
        self.fails = 0
        E.spawn(self.intro())

    async def intro(self):
        await fade_to(0, 0.8)

    def wheel_x(self, i):
        return self.WX + i * 22

    def update(self, dt):
        if self.shake > 0:
            self.shake -= dt

    def draw(self, a):
        a.blit(cached('lockroom', W, H, lock_room), (0, 0))
        dx = int(math.sin(G.t * 70) * 2) if self.shake > 0 else 0
        lift = int(self.open_k * 26)
        # box body
        R(a, 82 + dx, 64, 156, 76, '#6a3e28'); R(a, 84 + dx, 66, 152, 72, '#8a5434'); R(a, 84 + dx, 66, 152, 2, '#a86a44')
        for i in range(5):
            R(a, 86 + dx, 80 + i * 12, 148, 1, '#7a4a2e')
        lotus_icon(a, 152 + dx, 122, 2)
        # lid
        R(a, 78 + dx, 44 - lift, 164, 22, '#5a3420'); R(a, 80 + dx, 46 - lift, 160, 18, '#7a4a2e'); R(a, 80 + dx, 46 - lift, 160, 2, '#9a6040')
        if self.open_k > 0.5:
            R(a, 100, 60, 120, 8, '#f6efe0'); R(a, 104, 58, 112, 3, '#ece2cc')
            sparkle(a, 160, 60, G.t * 2)
        # lock plate + wheels
        R(a, 92 + dx, 70, 136, 40, '#b8924a'); R(a, 94 + dx, 72, 132, 36, '#d8b060'); R(a, 94 + dx, 72, 132, 1, '#f2d898')
        for i in range(6):
            x = self.wheel_x(i) + dx
            R(a, x, self.WY, self.WW, self.WH, '#2a2228'); R(a, x + 1, self.WY + 1, self.WW - 2, self.WH - 2, '#efe6d4')
            R(a, x + 1, self.WY + 1, self.WW - 2, 4, '#c8bca4'); R(a, x + 1, self.WY + self.WH - 5, self.WW - 2, 4, '#c8bca4')

    def draw_ui(self, s):
        t = tr(L('A small wooden box. A 6-digit lock.', 'Một chiếc hộp gỗ nhỏ. Khoá 6 chữ số.'))
        w = FONT.width(t, 2)
        panel(s, (SW - w) / 2 - 14, 30, w + 28, 26, False)
        FONT.draw(s, t, (SW - w) / 2, 39, UI['gold'], 2)
        t = tr(L('"Our year · my day · your day and month"', '"Năm của tụi mình · Ngày của em · Ngày tháng của anh"'))
        FONT.draw(s, t, (SW - FONT.width(t, 1)) / 2, 236, C('#f2e2c0'), 1)
        dx = (int(math.sin(G.t * 70) * 2) if self.shake > 0 else 0) * 2
        for i in range(6):
            x = self.wheel_x(i) * 2 + dx
            y = self.WY * 2
            dg = str(self.d[i])
            FONT.draw(s, dg, x + self.WW - FONT.width(dg, 4) // 2, y + 18, C('#2a2228'), 4)
            for up, yy in ((True, y - 14), (False, y + self.WH * 2 + 6)):
                col = UI['gold'] if i == self.cur else C('#e8dcc4')
                for k in range(4):
                    w2 = 2 + k * 2 if up else 8 - k * 2
                    s.fill(col, (x + self.WW - w2 // 2 - 1, yy + k * 2, w2 + 2, 2))
            if i == self.cur and not self.busy:
                brackets(s, x, y, self.WW * 2, self.WH * 2, UI['gold'])
        if self.busy:
            return
        self.btns = []
        for k, (lab, act) in enumerate(((L('Open', 'Mở'), 'open'), (L('Skip', 'Bỏ qua'), 'back'))):
            t = tr(lab)
            bw = FONT.width(t, 2) + 28
            bx = SW // 2 - 150 + k * 170
            r = pygame.Rect(bx, 276, bw, 26)
            self.btns.append((r, act))
            hov = r.collidepoint(G.mouse[2], G.mouse[3])
            panel(s, r.x, r.y, r.w, r.h, False)
            FONT.draw(s, t, r.x + 14, r.y + 9, UI['gold'] if hov else UI['text'], 2)
        t = tr(L('↑↓ or type digits · ←→ choose · Enter open · Esc skip', '↑↓ hoặc gõ số · ←→ chọn ô · Enter mở · Esc bỏ qua'))
        FONT.draw(s, t, (SW - FONT.width(t, 2)) / 2, SH - 28, C('#e8dcc4'), 2)

    def bump(self, i, d):
        self.d[i] = (self.d[i] + d) % 10
        E.AU.play('tick')

    def key(self, k):
        if self.busy:
            return
        if k == 'left':
            self.cur = (self.cur + 5) % 6
            E.AU.play('move')
        elif k in ('right', 'tab'):
            self.cur = (self.cur + 1) % 6
            E.AU.play('move')
        elif k == 'up':
            self.bump(self.cur, 1)
        elif k == 'down':
            self.bump(self.cur, -1)
        elif k == 'ok':
            E.spawn(self.try_open())
        elif k == 'back':
            self.end(False)
        elif k.isdigit():
            self.d[self.cur] = int(k)
            E.AU.play('tick')
            self.cur = min(5, self.cur + 1)

    def wheel(self, dy):
        if not self.busy:
            self.bump(self.cur, 1 if dy > 0 else -1)

    def click(self, x, y):
        if self.busy:
            return
        for r, act in getattr(self, 'btns', []):
            if r.collidepoint(x * 2, y * 2):
                if act == 'open':
                    E.spawn(self.try_open())
                else:
                    self.end(False)
                return
        for i in range(6):
            wx = self.wheel_x(i)
            if wx <= x < wx + self.WW and self.WY - 10 <= y < self.WY + self.WH + 10:
                self.cur = i
                self.bump(i, 1 if y < self.WY + self.WH / 2 else -1)
                return

    async def try_open(self):
        if self.busy:
            return
        if ''.join(str(v) for v in self.d) == LOCK_CODE:
            self.busy = True
            E.AU.play('success')
            await tween(1.0, lambda k: setattr(self, 'open_k', ease(k)))
            E.AU.play('chime')
            await say(L('Click. It opens.', 'Cạch. Hộp mở ra.'))
            await say(L('Inside... a little purple music player. Her music player.', 'Bên trong... là một chiếc máy nghe nhạc nhỏ màu tím. Máy nghe nhạc của cô ấy.'))
            await say(L('It still turns on.', 'Nó vẫn còn mở được.'))
            self.end(True)
        else:
            self.fails += 1
            self.shake = 0.35
            E.AU.play('wrong')
            if self.fails == 3:
                self.busy = True
                await say(L("It won't budge. ...Our year, her day, my day and month. The birthday board on the classroom wall would know.", 'Không nhúc nhích. ...Năm của tụi mình, ngày của em ấy, ngày tháng của mình. Bảng sinh nhật trên tường lớp chắc sẽ biết.'))
                self.busy = False


# ---------------- the pixel MP3 player found in her box ----------------
SONGS = [('01_yeu.mp4', 'Yêu (Love)', '4:51'),
         ('02_thuy_lien.mp4', 'Thùy Liên', '4:22'),
         ('03_em.mp4', 'Em', '5:00'),
         ('04_bach_nien_giai_lao.mp4', 'Bách Niên Giai Lão', '5:20')]
ARTIST = 'Thuc Pham'
SCR = pygame.Rect(258, 42, 140, 112)  # player screen, in 640x360 UI coords
CLOSE_BTN = pygame.Rect(452, 300, 150, 26)


def draw_mp3(a, x=112, y=10):
    """The purple pocket player (96x164 art px) with its top-left corner at (x, y)."""
    def build(s):
        o, body, light, lilac, grey = C('#3a1a5a'), C('#8a44c0'), C('#a866d8'), C('#dca6f2'), C('#b4b0bc')
        R(s, 0, 40, 9, 14, '#141018'); R(s, 0, 58, 9, 14, '#141018')
        R(s, 8, 0, 88, 164, o); R(s, 10, 2, 84, 160, body); R(s, 12, 4, 78, 2, light)
        R(s, 92, 6, 2, 150, '#5a2a80')
        R(s, 14, 8, 76, 72, '#e6e4ee'); R(s, 16, 10, 72, 68, '#0c0a10')
        R(s, 12, 84, 80, 74, lilac); R(s, 12, 84, 80, 2, '#ecc6fa'); R(s, 12, 156, 80, 2, '#b07ad0')
        for cx, cy, r in ((52, 96, 5), (52, 122, 11), (28, 122, 6), (76, 122, 6)):
            pygame.draw.circle(s, C('#6a6870'), (cx, cy), r + 1)
            pygame.draw.circle(s, grey, (cx, cy), r)
            pygame.draw.circle(s, C('#dcd8e0'), (cx - r // 3, cy - r // 3), max(1, r // 3))
        for k in range(3):
            R(s, 40 + k * 8, 146, 5, 2, '#b07ad0')
    a.blit(cached('mp3player', 96, 164, build, alpha=True), (x, y))


class MP3Player(Scene):
    def init(self):
        self.sel = 0
        self.video = None
        self.playing = None
        self.msg = None
        self.prev_track = E.AU.playing or 'dream'
        E.AU.stop_music()
        fade_to(0, 0.8)

    def song_path(self, i):
        import video as V
        return os.path.join(V.music_dir(), SONGS[i][0])

    def start(self, i):
        import video as V
        self.stop()
        self.sel = i
        p = self.song_path(i)
        import web as WEB
        if WEB.IS_WEB:  # browser: the page plays the video itself (web.VideoStream)
            self.video = WEB.VideoStream('music/' + SONGS[i][0], 0 if E.AU.muted else E.AU.master)
            self.playing = i
            self.msg = None
            E.AU.play('click')
            return
        if not os.path.exists(p):
            self.msg = L('(This song file is missing: music/%s)' % SONGS[i][0], '(Thiếu file bài hát: music/%s)' % SONGS[i][0])
            E.AU.play('wrong')
            return
        self.video = V.VideoStream(p)
        if self.video.state == 'error':
            # no decoder: hand the video to the system player instead
            self.video = None
            if V.open_external(p):
                self.msg = L('(Opened in your video player.)', '(Đã mở bằng trình phát video của máy.)')
            else:
                self.msg = L('(Cannot play this video here.)', '(Không phát được video này.)')
            return
        self.playing = i
        self.msg = None
        E.AU.play('click')

    def stop(self):
        if self.video:
            self.video.close()
        self.video = None
        self.playing = None

    def close(self):
        self.stop()
        if self.prev_track:
            E.AU.music(self.prev_track)
        self.end()

    def update(self, dt):
        v = self.video
        if not v:
            return
        v.update(dt)
        if v.state == 'error':
            self.msg = L('(Could not play this song.)', '(Không phát được bài này.)')
            self.stop()
        elif v.state == 'ended':
            nxt = self.playing + 1
            self.stop()
            if nxt < len(SONGS):
                self.start(nxt)

    def draw(self, a):
        def bg(s):
            grad_v(s, 0, 0, W, H, ['#221d1c', '#2b2523', '#352d2a'])
            soft_glow(s, 160, 90, 110, '#f0c8ff', 0.25)
            R(s, 0, 150, W, 30, '#5a3e3a'); R(s, 0, 150, W, 2, '#7a5448')
        a.blit(cached('mp3bg', W, H, bg), (0, 0))
        if not self.video:
            draw_mp3(a)

    def draw_ui(self, s):
        v = self.video
        if v:
            s.fill((0, 0, 0))
            if v.frame is not None:
                s.blit(v.frame, (0, 0))
            title = SONGS[self.playing][1]
            if v.state == 'loading' or v.state == 'ready':
                t = tr(L('Loading...', 'Đang tải...'))
                FONT.draw(s, t, (SW - FONT.width(t, 2)) / 2, SH / 2, UI['text'], 2)
            bar = pygame.Surface((SW, 34), pygame.SRCALPHA)
            bar.fill((10, 8, 16, 170))
            s.blit(bar, (0, SH - 34))
            FONT.draw(s, '♪ ' + title + ',  ' + ARTIST, 10, SH - 28, UI['text'], 1)
            dur = v.duration or 1
            k = max(0.0, min(1.0, v.t / dur))
            s.fill(C('#4a3a60'), (10, SH - 12, SW - 20, 3))
            s.fill(C('#d88af8'), (10, SH - 12, int((SW - 20) * k), 3))
            mm = '%d:%02d / %d:%02d' % (int(v.t) // 60, int(v.t) % 60, int(dur) // 60, int(dur) % 60)
            FONT.draw(s, mm, SW - FONT.width(mm, 1) - 10, SH - 28, UI['dim'], 1)
            h = tr(L('Space pause · ←→ track · Esc playlist', 'Space dừng · ←→ đổi bài · Esc danh sách'))
            FONT.draw(s, h, (SW - FONT.width(h, 1)) / 2, SH - 28, UI['dim'], 1)
            if v.state == 'paused':
                t = tr(L('PAUSED', 'TẠM DỪNG'))
                FONT.draw(s, t, (SW - FONT.width(t, 3)) / 2, SH / 2 - 10, UI['gold'], 3)
            return
        # playlist on the little screen
        x, y = SCR.x + 6, SCR.y + 6
        FONT.draw(s, '♪ PLAYLIST', x, y, C('#d88af8'), 1)
        FONT.draw(s, ARTIST, SCR.right - FONT.width(ARTIST, 1) - 6, y, C('#8a7aa0'), 1)
        s.fill(C('#3a2a50'), (SCR.x + 4, y + 12, SCR.w - 8, 1))
        self.rows = []
        for i, (_, name, ln) in enumerate(SONGS):
            ry = y + 20 + i * 20
            r = pygame.Rect(SCR.x + 2, ry - 4, SCR.w - 4, 18)
            self.rows.append(r)
            on = i == self.sel
            if on:
                s.fill(C('#5a2a80'), r)
            FONT.draw(s, '%d.' % (i + 1), x, ry + 2, UI['gold'] if on else C('#a898c0'), 1)
            FONT.draw(s, name, x + 14, ry + 2, UI['text'] if on else C('#d8d0e8'), 1)
            FONT.draw(s, ln, SCR.right - FONT.width(ln, 1) - 6, ry + 2, C('#8a7aa0'), 1)
        if self.msg:
            t = tr(self.msg)
            w = FONT.width(t, 1)
            panel(s, (SW - w) / 2 - 10, 18, w + 20, 18, False)
            FONT.draw(s, t, (SW - w) / 2, 24, UI['gold'], 1)
        for k, ln in enumerate(FONT.wrap(tr(L('↑↓ choose a song. Space / Click to play.', '↑↓ chọn bài. Space / Bấm để phát.')), 190, 2)):
            FONT.draw(s, ln, 20, 150 + k * 22, C('#e8dcf4'), 2)
        t = tr(L('Esc  Put it away', 'Esc  Cất máy'))
        panel(s, CLOSE_BTN.x, CLOSE_BTN.y, CLOSE_BTN.w, CLOSE_BTN.h, False)
        FONT.draw(s, t, CLOSE_BTN.x + (CLOSE_BTN.w - FONT.width(t, 2)) // 2, CLOSE_BTN.y + 9,
                  UI['gold'] if CLOSE_BTN.collidepoint(G.mouse[2], G.mouse[3]) else UI['text'], 2)

    def key(self, k):
        v = self.video
        if v:
            if k == 'ok':
                v.toggle_pause()
            elif k == 'back':
                self.stop()
            elif k == 'right':
                self.start((self.playing + 1) % len(SONGS))
            elif k == 'left':
                self.start((self.playing - 1) % len(SONGS))
            return
        if k in ('up', 'left'):
            self.sel = (self.sel - 1) % len(SONGS)
            E.AU.play('move')
        elif k in ('down', 'right', 'tab'):
            self.sel = (self.sel + 1) % len(SONGS)
            E.AU.play('move')
        elif k == 'ok':
            self.start(self.sel)
        elif k == 'back':
            self.close()

    def wheel(self, dy):
        if not self.video:
            self.key('up' if dy > 0 else 'down')

    def click(self, x, y):
        sx, sy = x * 2, y * 2
        if self.video:
            self.video.toggle_pause()
            return
        for i, r in enumerate(getattr(self, 'rows', [])):
            if r.collidepoint(sx, sy):
                if self.sel == i:
                    self.start(i)
                else:
                    self.sel = i
                    E.AU.play('move')
                return
        # physical buttons on the player (art coords, device at 112,10)
        bx, by = x - 112, y - 10
        if (bx - 52) ** 2 + (by - 122) ** 2 <= 144:
            self.start(self.sel)
        elif (bx - 28) ** 2 + (by - 122) ** 2 <= 49:
            self.key('up')
        elif (bx - 76) ** 2 + (by - 122) ** 2 <= 49:
            self.key('down')
        elif (bx - 52) ** 2 + (by - 96) ** 2 <= 36 or CLOSE_BTN.collidepoint(sx, sy):
            self.close()


def epilogue():
    """Back in the dream classroom after her photo: the box in her desk (open it or skip), the door."""
    st = G.state

    async def drawer(sc):
        await say(L("Her desk. Something is tucked in the drawer... a small wooden box with a number lock.", 'Bàn của cô ấy. Trong hộc bàn có gì đó... một chiếc hộp gỗ nhỏ có khoá số.'))
        await say(L("On the lid, in her handwriting: \"Our year. My day. Your day and month.\"", 'Trên nắp hộp, nét chữ của cô ấy: "Năm của tụi mình. Ngày của em. Ngày tháng của anh."'))
        await fade_to(1, 0.6)
        ok = await run_scene(LockBox())
        if ok:
            st['box_open'] = True
            E.save_game()
            await fade_to(1, 0.6)
            await run_scene(MP3Player())
            await fade_to(1, 0.6)
            G.scene = sc
            await fade_to(0, 0.8)
            await say(L('I slip the little player into my pocket, next to the watch. Her songs, still warm.', 'Mình cất chiếc máy nghe nhạc nhỏ vào túi, cạnh chiếc đồng hồ. Những bài hát của cô ấy, vẫn còn ấm.'))
        else:
            G.scene = sc
            await fade_to(0, 0.6)
            await say(L('Some boxes are better left closed. ...Maybe.', 'Có những chiếc hộp nên để yên đó. ...Có lẽ vậy.'))
        sc.end()

    async def board(sc):
        st['bday_seen'] = True
        await talk([L('The class birthday board. "9/1: all of us, born in 2001."', 'Bảng sinh nhật của lớp. "9/1: cả lớp mình, sinh năm 2001."'),
                    L('Christina: the 23rd. Someone drew a tiny lotus next to her name.', 'Christina: ngày 23. Ai đó vẽ một bông sen nhỏ cạnh tên cô ấy.'),
                    L('Thomas: 4/5. ...She was the one who wrote mine.', 'Thomas: 4/5. ...Chính cô ấy là người viết tên mình lên đây.')])

    async def door(sc):
        c = await choose([L('Stay a little longer', 'Ở lại thêm chút nữa'), L('Leave the box behind', 'Bỏ lại chiếc hộp')],
                         L("Her desk drawer... I haven't looked inside.", 'Hộc bàn của cô ấy... mình còn chưa nhìn vào.'))
        if c == 1:
            sc.end()

    async def intro(sc):
        await fade_to(0, 1.2)
        await say(L('The photo fades. The classroom is quiet now, only the light, and her empty desk.', 'Tấm ảnh nhạt dần. Lớp học giờ yên ắng, chỉ còn ánh nắng, và chiếc bàn trống của cô ấy.'))

    return explore(dict(
        width=W, floorY=168, startX=110, facing=1, speed=56,
        draw=lambda a, cam, sc: draw_classroom(a, st, epi=True),
        look=lambda sc: dict(LOOK['meWarm']),
        hotspots=[
            dict(x=152, y=118, w=42, h=22, label=L('Her desk drawer', 'Hộc bàn của cô ấy'), act=drawer, at=170),
            dict(x=256, y=118, w=16, h=32, label=L('My seat', 'Chỗ ngồi của mình'), act=my_seat, at=258),
            dict(x=268, y=34, w=44, h=34, label=L('Class birthday board', 'Bảng sinh nhật của lớp'), act=board, at=290),
            dict(x=0, y=88, w=16, h=62, label=L('Go out to the corridor', 'Ra hành lang'), act=door, at=14),
        ],
        init=lambda sc: sc.run(intro)))


# ---------------- the corridor in front of 9/1 ----------------
HALL_W = 640


def hall_far():
    """Across the courtyard: the other school block (parallax layer, 480 wide)."""
    def build(a):
        grad_v(a, 0, 0, 480, H, ['#eae6de', '#e2ddd4', '#d8d2c8'])
        for cx, cy, r_ in ((22, 52, 18), (40, 44, 16), (58, 56, 14), (446, 50, 18), (466, 60, 16)):
            pygame.draw.circle(a, C('#7a8a6a'), (cx, cy), r_); pygame.draw.circle(a, C('#8e9c7c'), (cx - 4, cy - 4), r_ - 6)
        # tiled roof + two floors with arches
        pygame.draw.polygon(a, C('#a8a49c'), [(60, 58), (420, 58), (430, 70), (50, 70)])
        for x in range(54, 428, 6):
            R(a, x, 60, 1, 10, '#96928a')
        R(a, 56, 70, 368, 60, '#f4f1ea'); R(a, 56, 70, 368, 2, '#d8d4cc')
        for fl, y in enumerate((74, 102)):
            for i in range(9):
                x = 64 + i * 40
                R(a, x, y, 26, 20, '#dcd8d0'); pygame.draw.circle(a, C('#dcd8d0'), (x + 13, y), 13, draw_top_left=True, draw_top_right=True)
                R(a, x + 4, y + 3, 18, 14, '#8a8a88')
                for k in range(1, 4):
                    R(a, x + 4 + k * 4, y + 3, 1, 14, '#c8c6c0')
                R(a, x + 4, y + 9, 18, 1, '#c8c6c0')
            R(a, 56, y + 22, 368, 2, '#c8c4bc')
            for i in range(10):
                R(a, 58 + i * 40, y - 4, 6, 28, '#fbf9f4')
        R(a, 0, 130, 480, 50, '#b8b2a6')
        for x in range(0, 480, 5):
            R(a, x, 131, 3, 1, '#a8a296')
    return cached('hallfar', 480, H, build)


def hall_near():
    def build(a):
        R(a, 0, 0, HALL_W, 16, '#e4e0d8')
        for x in range(0, HALL_W, 24):
            R(a, x, 10, 2, 6, '#ccc8c0')
        R(a, 0, 14, HALL_W, 4, '#d0ccc4')
        # parapet + railing
        R(a, 0, 112, HALL_W, 40, '#e2ded6'); R(a, 0, 112, HALL_W, 2, '#f2efe8'); dith(a, 0, 120, HALL_W, 30, '#d6d2ca', 0.15)
        R(a, 0, 100, HALL_W, 3, '#6a5a50'); R(a, 0, 103, HALL_W, 1, '#4a3e38')
        for x in range(8, HALL_W, 22):
            R(a, x, 103, 1, 9, '#5a4c44')
            if (x // 22) % 3 == 1:
                for k in range(9):
                    P(a, x + 2 + k * 2, 103 + k, '#5a4c44'); P(a, x + 18 - k * 2, 103 + k, '#5a4c44')
        # pillars
        for x in range(60, HALL_W, 120):
            R(a, x, 16, 14, 136, '#f6f3ec'); R(a, x + 11, 16, 3, 136, '#d4d0c8'); R(a, x - 2, 16, 18, 4, '#e8e4dc')
        # loudspeaker on the second pillar
        pygame.draw.polygon(a, C('#5a5a5e'), [(196, 46), (210, 40), (210, 56), (196, 50)])
        R(a, 194, 45, 3, 6, '#3a3a3e'); R(a, 197, 47, 2, 2, '#3a3a3e')
        # tiled floor
        R(a, 0, 152, HALL_W, 28, '#cfc8bc')
        for i, y in enumerate((155, 160, 166, 173)):
            R(a, 0, y, HALL_W, 1, '#b8b0a2')
        for x in range(0, HALL_W, 9):
            for y in (152, 160, 168, 176):
                P(a, x + (y // 8) % 3, y + 2, '#bdb5a8')
        # backpacks along the wall
        for x, col in ((250, '#3a3a44'), (264, '#4a3e3a'), (276, '#2e3a44'), (430, '#44383a')):
            R(a, x, 140, 11, 12, col); R(a, x + 1, 138, 9, 3, col); R(a, x + 2, 144, 7, 4, '#5a5a60')
        # stairs going down at the far end
        R(a, 600, 104, 40, 48, '#bab4a8')
        for k in range(6):
            R(a, 604 + k * 6, 112 + k * 7, 36, 2, '#9a9488')
        R(a, 598, 100, 3, 52, '#6a5a50')
    return cached('hallnear', HALL_W, H, build, alpha=True)


def draw_hall(a, cam, sc):
    a.blit(hall_far(), (-int(round(cam * 0.5)), 0))
    a.blit(hall_near(), (-cam, 0))
    a.blit(cached('dreamhaze', W, H, lambda s: soft_glow(s, 200, 60, 130, '#fff0d0', 0.3), alpha=True), (0, 0))


def hallway():
    """Leaving 9/1: a short walk down the corridor in front of the class, then down the stairs."""
    async def intro(sc):
        await fade_to(0, 1.0)
        await say(L('The corridor in front of 9/1. Same tiles, same railing, same view of the other block.', 'Hành lang trước lớp 9/1. Vẫn nền gạch ấy, lan can ấy, vẫn dãy lớp bên kia sân.'))

    async def rail(sc):
        await say(L('Every break time, the whole class crowded along this railing.', 'Giờ ra chơi nào cả lớp cũng túm tụm dọc lan can này.'))

    async def speaker(sc):
        await say(L('The old loudspeaker. It always crackled right before the bell.', 'Chiếc loa cũ. Lúc nào cũng rè rè ngay trước khi trống điểm.'))

    async def bags(sc):
        await say(L('Bags lined up against the wall, like always. Nobody ever took them inside.', 'Cặp sách xếp dọc chân tường, như mọi khi. Chẳng ai chịu mang vào lớp.'))

    async def stairs(sc):
        sc.end()

    async def z1(sc):
        await say(L('...I used to walk this corridor without thinking. Now every step feels like the last.', '...Ngày trước mình đi qua hành lang này chẳng nghĩ ngợi gì. Giờ mỗi bước như bước cuối cùng.'))

    return explore(dict(
        width=HALL_W, floorY=166, startX=20, facing=1, speed=56, maxX=612,
        draw=draw_hall,
        look=lambda sc: dict(LOOK['meWarm']),
        hotspots=[
            dict(x=110, y=96, w=40, h=20, label=L('The railing', 'Lan can'), act=rail, at=130),
            dict(x=190, y=38, w=24, h=22, label=L('The loudspeaker', 'Chiếc loa'), act=speaker, at=200),
            dict(x=248, y=136, w=42, h=18, label=L('The bags', 'Cặp sách'), act=bags, at=270),
            dict(x=598, y=100, w=42, h=52, label=L('Go down to the schoolyard', 'Xuống sân trường'), act=stairs, at=606),
        ],
        zones=[dict(x=340, act=z1)],
        init=lambda sc: sc.run(intro)))
