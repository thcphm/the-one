"""Backgrounds for the real world: room, street, office, schoolyard."""
import math
import re
import pygame
from engine import R, P, C, G, W, H
from art import cached, grad_v, dith, glow, soft_glow, cone, rng, bayer, LOOK, person

# ---------------- ROOM ----------------
ROOM_PAL = {
    'dawn': dict(wall='#59606f', wall2='#535968', base='#3e4350', floor='#46423f', floor2='#3d3937', sky=['#7f889b', '#9ba1b0', '#bcbec5'], city='#69707e', frame='#3a3f4a', blind='#c3c6cc', wood='#5f5450', woodD='#4b4240', sheet='#8d93a0', blanket='#6d7a8f', blanketD='#5a6578', pillow='#a9aeb8', door='#4d5260', poster='#6f7685', posterB='#868c99'),
    'night': dict(wall='#282b3b', wall2='#242636', base='#1b1d29', floor='#211f25', floor2='#1c1a20', sky=['#0e1120', '#171b30', '#242840'], city='#151927', frame='#1b1d28', blind='#41465a', wood='#302b2d', woodD='#252123', sheet='#3a3e4c', blanket='#33405a', blanketD='#2a3449', pillow='#4a4e5c', door='#252836', poster='#30344a', posterB='#3a3f56'),
    'sun': dict(wall='#cfae8f', wall2='#c4a385', base='#937660', floor='#8c6b52', floor2='#7f604a', sky=['#f4c39a', '#f8d9b6', '#fcefd8'], city='#e2bfa3', frame='#7d6250', blind='#f6e9d8', wood='#9c6f50', woodD='#7f5940', sheet='#efe4d4', blanket='#d98b6a', blanketD='#bf7556', pillow='#f6eee2', door='#93705a', poster='#e2a77e', posterB='#f0c69a'),
}


def room_base(mode):
    def build(a):
        p = ROOM_PAL[mode]
        R(a, 0, 0, W, 150, p['wall'])
        dith(a, 0, 0, W, 40, p['wall2'], 0.5)
        R(a, 0, 146, W, 4, p['base'])
        R(a, 0, 150, W, 30, p['floor'])
        for i in range(6):
            R(a, 0, 154 + i * 5, W, 1, p['floor2'])
        for i in range(12):
            R(a, (i * 37 + (i % 2) * 15) % W, 151 + (i % 6) * 5, 1, 4, p['floor2'])
        R(a, 126, 32, 64, 66, p['frame'])
        grad_v(a, 129, 35, 58, 60, p['sky'])
        r = rng(7)
        x = 129
        while x < 187:
            w, h = 5 + int(r() * 9), 8 + int(r() * 22)
            R(a, x, 95 - h, min(w, 187 - x), h, p['city'])
            if mode == 'night':
                for _ in range(3):
                    if r() < 0.6:
                        P(a, x + 1 + int(r() * max(1, w - 2)), 95 - h + 2 + int(r() * max(1, h - 3)), '#d9b56a')
            x += w + 1
        R(a, 157, 35, 2, 60, p['frame']); R(a, 129, 64, 58, 2, p['frame'])
        for i in range(6):
            R(a, 129, 35 + i * 3, 58, 2, p['blind'])
        R(a, 124, 96, 68, 3, p['wood'])
        R(a, 62, 58, 22, 28, p['poster']); R(a, 64, 60, 18, 14, p['posterB']); R(a, 64, 77, 12, 2, p['posterB']); R(a, 64, 81, 16, 1, p['posterB'])
        R(a, 157, 0, 1, 10, p['base']); R(a, 151, 10, 13, 4, p['frame']); R(a, 153, 14, 9, 1, p['blind'])
        R(a, 250, 76, 32, 74, p['woodD']); R(a, 252, 78, 28, 70, p['wood']); R(a, 265, 78, 1, 70, p['woodD']); R(a, 262, 108, 2, 6, p['woodD']); R(a, 268, 108, 2, 6, p['woodD'])
        R(a, 290, 88, 26, 62, p['frame']); R(a, 292, 90, 22, 60, p['door']); R(a, 295, 94, 16, 22, p['wall2']); R(a, 295, 120, 16, 24, p['wall2']); R(a, 309, 118, 3, 3, p['blind'])
        R(a, 284, 110, 4, 7, p['blind']); R(a, 285, 112, 2, 3, p['frame'])
        R(a, 8, 110, 7, 40, p['woodD']); R(a, 9, 112, 5, 36, p['wood'])
        R(a, 14, 128, 92, 10, p['sheet']); R(a, 14, 136, 92, 2, p['blanketD'])
        R(a, 14, 138, 92, 8, p['wood']); R(a, 14, 146, 3, 4, p['woodD']); R(a, 102, 146, 4, 4, p['woodD'])
        R(a, 16, 121, 18, 8, p['pillow']); R(a, 16, 128, 18, 1, p['blanketD'])
        R(a, 108, 132, 18, 18, p['woodD']); R(a, 109, 133, 16, 16, p['wood']); R(a, 110, 139, 14, 1, p['woodD']); R(a, 115, 136, 4, 1, p['woodD'])
        R(a, 196, 126, 50, 4, p['woodD']); R(a, 196, 125, 50, 1, p['wood']); R(a, 198, 130, 3, 20, p['woodD']); R(a, 241, 130, 3, 20, p['woodD'])
        R(a, 226, 112, 3, 38, p['woodD']); R(a, 216, 134, 13, 3, p['woodD']); R(a, 217, 137, 2, 13, p['woodD'])
        R(a, 236, 120, 5, 6, p['blind']); R(a, 241, 122, 2, 2, p['blind'])
        room_details(a, mode)
    return cached('room_' + mode, W, H, build)


def tone(c, mode):
    """Room prop colour for the time of day: dim at night, warm in the morning sun."""
    c = C(c)
    k = {'night': 0.42, 'dawn': 0.78, 'sun': 1.0}[mode]
    warm = 1.06 if mode == 'sun' else 1.0
    return (min(255, int(c[0] * k * warm)), min(255, int(c[1] * k)), min(255, int(c[2] * k / warm)), 255)


def room_details(a, mode):
    p = ROOM_PAL[mode]
    t = lambda c: tone(c, mode)
    # shelf over the bed: books, a small plant, a photo frame turned face down
    R(a, 22, 94, 74, 3, p['woodD']); R(a, 22, 93, 74, 1, p['wood'])
    R(a, 26, 97, 2, 4, p['woodD']); R(a, 90, 97, 2, 4, p['woodD'])
    x = 26
    for w, h, c in ((3, 12, '#b85c4a'), (4, 14, '#4a6a8a'), (3, 11, '#d8c08a'), (2, 13, '#6a8a5a'), (4, 10, '#8a6a9a'), (3, 14, '#c89a5a')):
        R(a, x, 93 - h, w, h, t(c)); R(a, x, 93 - h, w, 1, t('#f0e6d4'))
        x += w
    R(a, x + 1, 83, 10, 10, t('#e6e0d4')); R(a, x + 1, 83, 10, 1, t('#c4bcae'))  # leaning notebook
    R(a, 60, 86, 8, 7, t('#b06a48')); R(a, 61, 85, 6, 1, t('#8a5038'))  # plant pot
    for dx, dy in ((0, -6), (-3, -4), (3, -5), (-1, -9), (2, -8)):
        R(a, 63 + dx, 85 + dy, 2, 5, t('#5a8a4a'))
    R(a, 74, 90, 14, 3, t('#3a3030')); R(a, 75, 89, 12, 1, t('#5a4a40'))  # photo frame, face down
    # calendar by the door, this month crossed off
    R(a, 196, 52, 22, 28, t('#ece6da')); R(a, 196, 52, 22, 5, t('#c25a4a')); R(a, 206, 50, 2, 3, t('#3a3a3a'))
    for j in range(4):
        for k in range(5):
            if j * 5 + k < 13:
                R(a, 198 + k * 4, 59 + j * 5, 3, 3, t('#9a948a'))
            else:
                R(a, 198 + k * 4, 59 + j * 5, 3, 3, t('#d6d0c4'))
    # rug, slippers, backpack by the door
    R(a, 120, 152, 70, 6, t('#7a5a6a')); R(a, 122, 153, 66, 1, t('#9a7a8a')); R(a, 122, 156, 66, 1, t('#6a4a5a'))
    R(a, 272, 147, 6, 3, t('#4a6a8a')); R(a, 279, 148, 6, 2, t('#4a6a8a'))
    R(a, 236, 134, 12, 14, t('#3c4a5c')); R(a, 237, 131, 10, 4, t('#4c5a6c')); R(a, 239, 139, 6, 4, t('#2c3a4c'))
    # desk: mug, papers, phone charger cable down to the socket
    R(a, 232, 119, 4, 6, t('#e8e2d6')); R(a, 236, 121, 1, 2, t('#e8e2d6'))
    R(a, 199, 122, 7, 3, t('#f2ede2')); R(a, 200, 121, 6, 1, t('#dcd6ca'))
    R(a, 244, 126, 1, 18, t('#2a2a2e')); R(a, 244, 143, 4, 1, t('#2a2a2e')); R(a, 247, 140, 4, 5, t('#d6d2c8'))


def draw_room(a, mode, st):
    p = ROOM_PAL[mode]
    a.blit(room_base(mode), (0, 0))
    if st.get('inBed'):
        R(a, 20, 120, 8, 7, LOOK['me']['skin']); R(a, 18, 119, 10, 3, LOOK['me']['hair']); R(a, 18, 120, 3, 6, LOOK['me']['hair'])
        if st.get('eyesOpen'):
            P(a, 25, 123, '#1a1414')
        else:
            R(a, 24, 123, 2, 1, '#3a2626')
        R(a, 26, 124, 78, 13, p['blanket']); R(a, 30, 122, 40, 3, p['blanket']); R(a, 40, 128, 50, 1, p['blanketD']); R(a, 60, 131, 30, 1, p['blanketD'])
    else:
        R(a, 74, 124, 30, 6, p['blanket']); R(a, 80, 122, 18, 3, p['blanket']); R(a, 76, 127, 26, 1, p['blanketD']); R(a, 70, 128, 10, 8, p['blanketD'])
    R(a, 111, 124, 12, 8, '#26262c'); R(a, 112, 125, 10, 5, '#111114')
    on = not st.get('clockOff')
    blink = st.get('ringing') and int(G.t * 4) % 2
    dc = ('#ffb0a0' if blink else '#e0503a') if on else '#3a2a2a'
    for r in ((113, 126, 1, 3), (115, 126, 2, 1), (115, 128, 2, 1), (115, 126, 1, 3), (116, 126, 1, 3),
              (118, 126, 2, 1), (118, 128, 2, 1), (118, 126, 1, 3), (119, 126, 1, 3)):
        R(a, *r, dc)
    if st.get('laptopOpen'):
        R(a, 206, 123, 26, 3, '#2c2d34'); R(a, 209, 105, 20, 18, '#2c2d34')
        R(a, 210, 106, 18, 15, '#9fb4d8')
        for i in range(4):
            R(a, 212, 109 + i * 3, 8 + (i * 5) % 7, 1, '#d8e2f2')
    else:
        R(a, 207, 122, 22, 3, '#3a3b44'); R(a, 207, 124, 22, 1, '#2a2a30')
    if st.get('doorOpen'):
        R(a, 292, 90, 22, 60, '#0a0b10' if mode == 'night' else '#dcd6c6'); R(a, 292, 90, 4, 60, p['door'])
    if st.get('sunbeam'):
        a.blit(cached('sunsky', 58, 18, lambda s: grad_v(s, 0, 0, 58, 18, p['sky'][:2])), (129, 35))
        R(a, 157, 35, 2, 18, p['frame'])
        a.blit(cached('sunbeam', W, H, _sunbeam, alpha=True), (0, 0))


def _sunbeam(s):
    pygame.draw.polygon(s, (255, 242, 204, 46), [(129, 35), (187, 35), (240, 150), (150, 150)])


def room_light(a, mode, st):
    if mode == 'dawn' and not st.get('light'):
        R(a, 0, 0, W, H, 'rgba(10,12,30,0.45)')
        a.blit(room_base(mode), (126, 32), (126, 32, 64, 66))
        for i in range(6):
            R(a, 129, 35 + i * 3, 58, 2, ROOM_PAL['dawn']['blind'])
        a.blit(cached('dawnbeam', W, H, lambda s: cone(s, 158, 98, 52, 1.0, '#9aa3b8', 0.35), alpha=True), (0, 0))
    elif mode == 'dawn' and st.get('light'):
        a.blit(cached('lamplight', W, H, lambda s: cone(s, 157, 14, 136, 0.9, '#f3e6c4', 0.18), alpha=True), (0, 0))
    elif mode == 'night':
        R(a, 0, 0, W, H, 'rgba(5,6,16,0.15)')
        if st.get('laptopOpen'):
            a.blit(cached('laptopglow', W, H, lambda s: soft_glow(s, 219, 116, 40, '#7f98c8', 0.35), alpha=True), (0, 0))


# ---------------- STREET ----------------
STREET = {
    'day': dict(sky=['#8a909a', '#9fa3aa', '#b5b7bb'], far='#8b8f97', farWin='#7f838b', near=['#646973', '#6c717b', '#5a5e68'], edge='#4e525b', win='#50545d', winLit='#7c818a', side='#7d7e82', sideLine='#727377', curb='#5d5e62', road='#48494e', lane='#8b8b87', pole='#3c3e44', lamp=None, poster='#9da2aa'),
    'night': dict(sky=['#0d1020', '#151a2e', '#22273e'], far='#191d2d', farWin='#262b43', near=['#21253a', '#25293f', '#1d2134'], edge='#161927', win='#2a2f46', winLit='#d9b56a', side='#2b2f3f', sideLine='#252836', curb='#1d202c', road='#191c28', lane='#3b3e4a', pole='#14161f', lamp='#f2c46d', poster='#3a4058'),
    'warm': dict(sky=['#f0b496', '#f5cbab', '#fae2c4'], far='#e3c3aa', farWin='#d8b49a', near=['#c99f86', '#d4ae92', '#bf947c'], edge='#a67f6a', win='#9fb7c2', winLit='#f6e2b8', side='#cfbaa6', sideLine='#c2ac96', curb='#a8917e', road='#8f8580', lane='#ece0cf', pole='#6a5448', lamp=None, poster='#f2a6a0'),
}


def street_sky(mode):
    def build(a):
        grad_v(a, 0, 0, W, 150, STREET[mode]['sky'])
        if mode == 'warm':
            glow(a, 250, 60, 30, '#fff3d6', 0.9)
    return cached('ssky_' + mode, W, 150, build)


def street_far(mode):
    def build(a):
        p, r = STREET[mode], rng(31)
        x = 0
        while x < 480:
            w, h = 18 + int(r() * 26), 40 + int(r() * 60)
            R(a, x, 150 - h, w, h, p['far'])
            for j in range(150 - h + 4, 146, 6):
                for k in range(x + 3, x + w - 3, 5):
                    if r() < 0.5:
                        R(a, k, j, 2, 3, p['farWin'])
            x += w + int(r() * 4)
    return cached('sfar_' + mode, 480, 150, build, alpha=True)


def street_near(mode):
    def build(a):
        p, r = STREET[mode], rng(77)
        x = 0
        while x < 560:
            w, h, c = 36 + int(r() * 40), 50 + int(r() * 50), p['near'][int(r() * 3)]
            ww = min(w, 560 - x)
            R(a, x, 140 - h, ww, h, c); R(a, x, 140 - h, ww, 2, p['edge'])
            for j in range(140 - h + 6, 128, 10):
                for k in range(x + 4, x + ww - 6, 9):
                    lit = r() < (0.15 if mode == 'day' else 0.35)
                    R(a, k, j, 5, 6, p['winLit'] if lit else p['win'])
                    if mode == 'warm' and r() < 0.2:
                        R(a, k - 1, j + 6, 7, 2, '#6aa86a')
            R(a, x + 6, 128, 10, 12, p['edge'])
            x += w
        R(a, 560, 20, 80, 120, p['near'][0]); R(a, 560, 20, 80, 3, p['edge'])
        for j in range(28, 108, 10):
            for k in range(566, 634, 10):
                R(a, k, j, 6, 7, p['winLit'] if (j + k) % 3 == 0 else p['win'])
        R(a, 594, 110, 32, 30, p['edge']); R(a, 598, 114, 24, 26, '#e8c47a' if mode == 'night' else p['win']); R(a, 609, 114, 2, 26, p['edge'])
        R(a, 0, 140, 640, 16, p['side'])
        for i in range(0, 640, 16):
            R(a, i, 140, 1, 16, p['sideLine'])
        R(a, 0, 156, 640, 3, p['curb'])
        R(a, 0, 159, 640, 21, p['road'])
        for i in range(8, 640, 40):
            R(a, i, 169, 18, 2, p['lane'])
        R(a, 296, 102, 48, 3, p['pole']); R(a, 298, 105, 2, 35, p['pole']); R(a, 340, 105, 2, 35, p['pole'])
        R(a, 316, 108, 18, 28, p['pole']); R(a, 318, 110, 14, 24, p['poster'])
        R(a, 320, 113, 10, 8, '#4a5272' if mode == 'night' else '#c4c7cc'); R(a, 320, 124, 10, 1, '#555a66'); R(a, 320, 127, 7, 1, '#555a66')
        R(a, 302, 130, 12, 2, p['pole'])
        if mode == 'night':
            # flat night details (series rule: no glow): shop signs, wet road, puddles
            for sx, sw_, col, ink in ((40, 30, '#b8543e', '#f3e2c4'), (196, 24, '#3f7d70', '#e8efe4'),
                                      (372, 34, '#c49a3e', '#2a2230'), (470, 22, '#7b4a6a', '#f1e4ea')):
                R(a, sx, 112, sw_, 10, '#14161f'); R(a, sx + 1, 113, sw_ - 2, 8, col)
                for k in range(sx + 4, sx + sw_ - 4, 4):
                    R(a, k, 116, 2, 2, ink)
                R(a, sx + 2, 122, sw_ - 4, 6, '#2a2c38'); R(a, sx + 3, 123, sw_ - 6, 4, '#3a3a40')
            for px, pw in ((60, 26), (180, 18), (330, 30), (470, 22), (560, 16)):
                R(a, px, 162, pw, 3, '#232838'); R(a, px + 3, 163, pw - 6, 1, '#2e3448')
        for lx in (90, 250, 410, 530):
            if p['lamp']:
                # lamp light as flat shapes: a lit pool on the pavement and a broken reflection on the wet road
                R(a, lx - 10, 141, 24, 3, '#3a3a44'); R(a, lx - 6, 144, 16, 2, '#343542')
                for i in range(0, 16, 3):
                    R(a, lx + 3 + (i % 2), 160 + i, 4 - (i // 6), 1, p['lamp'])
            R(a, lx, 90, 2, 50, p['pole']); R(a, lx, 90, 9, 2, p['pole'])
            R(a, lx + 5, 92, 7, 3, p['lamp'] or '#a5a8ad')
            if p['lamp']:
                R(a, lx + 6, 95, 5, 1, '#fff1c8')
    return cached('snear_' + mode, 640, 180, build, alpha=True)


def draw_street(a, cam, mode):
    a.blit(street_sky(mode), (0, 0))
    a.blit(street_far(mode), (-int(round(cam * 0.4)), 0))
    a.blit(street_near(mode), (-cam, 0))


def make_peds(mode, n):
    r = rng(5 if mode == 'warm' else 11)
    greys = ['#2c3044', '#33374a', '#272a3b'] if mode == 'night' else ['#6e727b', '#7c8089', '#5f636c', '#888b92']
    warm_tops = ['#d98b6a', '#7fa8c9', '#e8c56a', '#9cc58a', '#c98fb0']
    out = []
    for i in range(n):
        warm = mode == 'warm'
        if warm:
            v = (16 + r() * 14) * (1 if r() < 0.5 else -1)
            look = dict(top=warm_tops[i % 5], bottom='#5a5048', skin=['#e0b48c', '#c99a76', '#f0c3a0'][i % 3], hair='#3a2522', smile=i % 2 == 0)
        else:
            v = -(34 + r() * 26)
            look = dict(top=greys[i % len(greys)], bottom='#4a4d55', skin='#4a4a55' if mode == 'night' else '#9a9aa0', hair='#3a3c44', faceless=True)
        out.append(dict(x=r() * 640, v=v, t=r() * 3, look=look))
    return out


def upd_peds(lst, dt):
    for p in lst:
        p['x'] += p['v'] * dt
        p['t'] += dt
        if p['x'] < -20:
            p['x'] = 660
        if p['x'] > 660:
            p['x'] = -20


def draw_peds(a, cam, lst):
    for p in lst:
        x = int(round(p['x'] - cam))
        if -12 < x < W + 12:
            o = dict(facing=-1 if p['v'] < 0 else 1, frame=int(p['t'] * 8) % 4)
            o.update(p['look'])
            person(a, x, 146, o)


# ---------------- OFFICE ----------------
def office_base():
    def build(a):
        R(a, 0, 0, W, 22, '#9ea2a8')
        for i in range(4):
            R(a, 30 + i * 76, 6, 40, 6, '#dfe2df'); R(a, 30 + i * 76, 12, 40, 1, '#8a8e94')
        R(a, 0, 22, W, 118, '#7b7f87'); R(a, 0, 22, W, 2, '#6a6e76'); R(a, 0, 96, W, 2, '#72767e')
        R(a, 0, 140, W, 40, '#4f5259'); dith(a, 0, 140, W, 40, '#585b62', 0.3)
        R(a, 196, 40, 50, 30, '#5f636a'); R(a, 198, 42, 46, 26, '#d7d9dc'); R(a, 202, 47, 20, 1, '#8a8e9a'); R(a, 202, 52, 30, 1, '#8a8e9a'); R(a, 202, 57, 14, 1, '#b07a7a')
        R(a, 60, 42, 26, 32, '#5f636a'); R(a, 62, 44, 22, 18, '#8d9199'); R(a, 64, 65, 18, 2, '#9da1a8')
        R(a, 10, 104, 24, 46, '#55585f'); R(a, 13, 108, 18, 12, '#3a3c42'); R(a, 15, 110, 5, 3, '#c25a4a'); R(a, 17, 126, 10, 8, '#2c2e33'); R(a, 19, 130, 6, 4, '#c7c9cc')
        for i in range(4):
            R(a, 40 + i * 64, 98, 56, 26, '#8e929a'); R(a, 40 + i * 64, 98, 56, 2, '#a6a9af')
        R(a, 288, 86, 28, 64, '#5a5e66'); R(a, 290, 88, 24, 62, '#6c7079'); R(a, 293, 92, 18, 14, '#9aa5b0'); R(a, 309, 118, 3, 3, '#c7c9cc')
        R(a, 248, 132, 10, 10, '#6a5a4c'); R(a, 252, 116, 1, 16, '#7a6a52'); R(a, 248, 118, 4, 1, '#7a6a52'); R(a, 253, 122, 4, 1, '#7a6a52'); R(a, 247, 117, 2, 2, '#8a7a5a')
        R(a, 100, 124, 120, 4, '#9a9ea5'); R(a, 100, 128, 120, 22, '#7e828a'); R(a, 100, 150, 120, 2, '#5a5e66')
        R(a, 134, 120, 54, 4, '#a9a39a'); R(a, 150, 100, 24, 18, '#2e3036'); R(a, 159, 118, 6, 2, '#2e3036'); R(a, 142, 117, 14, 3, '#3c3e44')
        R(a, 166, 103, 6, 5, '#f2df7a')
        # the "same" poster, binders on a shelf, a water cooler, cables, paper stacks
        R(a, 100, 34, 30, 40, '#5f636a'); R(a, 102, 36, 26, 36, '#c9ccd0'); R(a, 104, 40, 22, 14, '#9aa3ad')
        R(a, 106, 44, 18, 2, '#d7d9dc'); R(a, 104, 58, 22, 2, '#7a7e86'); R(a, 104, 62, 16, 2, '#7a7e86'); R(a, 104, 66, 20, 1, '#9a9ea5')
        R(a, 258, 44, 44, 3, '#5a5e66')
        for i, c in enumerate(('#6a7a8a', '#8a6a5a', '#7a8a6a', '#6a6a8a', '#8a8a6a', '#5a6a7a')):
            R(a, 260 + i * 6, 32, 5, 12, c); R(a, 261 + i * 6, 35, 3, 3, '#d7d9dc')
        R(a, 270, 104, 12, 36, '#c7cbd0'); R(a, 271, 92, 10, 12, '#9ec4dc'); R(a, 271, 92, 10, 2, '#bcd8ea'); R(a, 273, 110, 6, 3, '#8a8e94'); R(a, 268, 140, 16, 2, '#5a5e66')
        for i in range(3):
            R(a, 44 + i * 4, 94 - i * 2, 12, 2, '#e6e8ea'); R(a, 44 + i * 4, 96 - i * 2, 12, 1, '#b8bcc2')
        R(a, 212, 92, 4, 6, '#d8dadc'); R(a, 216, 94, 1, 2, '#d8dadc')
        for x in (64, 128, 192, 256):
            R(a, x, 124, 1, 16, '#3a3c42')
        R(a, 34, 124, 6, 16, '#6a8a5a'); R(a, 33, 134, 8, 6, '#8a6a52'); R(a, 31, 122, 3, 5, '#7a9a6a'); R(a, 38, 120, 3, 6, '#7a9a6a')
    return cached('office', W, H, build)


def parse_clock(s):
    m = re.match(r'(\d+):(\d+)\s*(AM|PM)', s or '')
    if not m:
        return 9, 0
    h = int(m.group(1)) % 12
    if m.group(3) == 'PM':
        h += 12
    return h, int(m.group(2))


def draw_office(a, v):
    a.blit(office_base(), (0, 0))
    cx, cy = 160, 46
    pygame.draw.circle(a, C('#3a3c42'), (cx, cy), 8)
    pygame.draw.circle(a, C('#eceeec'), (cx, cy), 7)
    hh, mm = parse_clock(G.state['clock'])
    ha = (hh % 12 + mm / 60) / 12 * math.pi * 2 - math.pi / 2
    ma = mm / 60 * math.pi * 2 - math.pi / 2
    for i in range(4):
        P(a, cx + round(math.cos(ha) * i), cy + round(math.sin(ha) * i), '#222222')
    for i in range(6):
        P(a, cx + round(math.cos(ma) * i), cy + round(math.sin(ma) * i), '#444444')
    for i, (x, c) in enumerate(((70, '#8a8a90'), (200, '#7f7f86'), (262, '#909096'))):
        bob = int(G.t * 3 + i) % 2
        R(a, x, 88 + bob, 8, 8, c); R(a, x, 87 + bob, 8, 2, '#4a4c52'); R(a, x - 1, 96, 10, 4, '#6a6e78')
    R(a, 152, 102, 20, 13, '#a6c0d0' if v.get('working') else '#8a9aa6')
    if v.get('working'):
        for i in range(4):
            R(a, 154, 104 + i * 3, 4 + ((i * 7 + int(G.t * 6)) % 12), 1, '#5a6a7a')


# ---------------- SCHOOLYARD (dream) ----------------
def yard_base(mode):
    def build(a):
        vivid = mode == 'vivid'
        grad_v(a, 0, 0, W, 130, ['#e2a457', '#f0bf74', '#f8d895', '#fbeab8'] if vivid else ['#c99a6e', '#deb487', '#efcd9f', '#f5e0bc'])
        soft_glow(a, 290, 40, 60, '#fff0c8', 0.5 if vivid else 0.3)
        glow(a, 290, 40, 16, '#fff8c0' if vivid else '#fff0c8', 1)
        R(a, 150, 60, 170, 72, '#f0a888' if vivid else '#d8a088'); R(a, 150, 58, 170, 3, '#a86a58')
        for f in range(3):
            for i in range(9):
                R(a, 158 + i * 18, 66 + f * 20, 10, 12, '#ffe7b8' if vivid else '#f4d6b0')
        R(a, 150, 120, 170, 12, '#c48a72')
        R(a, 222, 46, 40, 14, '#a86a58'); R(a, 224, 48, 36, 10, '#f6e2c4')
        R(a, 0, 130, W, 50, '#f6cf9a' if vivid else '#e8c49a'); dith(a, 0, 130, W, 50, '#ffdcaa' if vivid else '#dcb68c', 0.25)
        R(a, 0, 130, W, 2, '#c99c76')
        for i in range(0, W, 20):
            R(a, i, 160, 10, 1, '#d6ae86')
        R(a, 54, 60, 8, 72, '#6a4436'); R(a, 46, 76, 10, 4, '#6a4436'); R(a, 62, 70, 14, 4, '#6a4436')
        r = rng(3)
        for _ in range(110):
            x = 10 + r() * 110
            y = 20 + r() * 50 + abs(x - 60) * 0.25
            s = 3 + int(r() * 5)
            R(a, x, y, s, max(2, s - 2), ('#ff5038' if vivid else '#e0503a') if r() < 0.5 else ('#ff8040' if vivid else '#e8743e'))
            if r() < 0.3:
                R(a, x + 1, y + 1, 2, 1, '#ffb070')
        for _ in range(18):
            R(a, 20 + r() * 100, 132 + r() * 30, 2, 1, '#e0503a')
        R(a, 92, 142, 34, 3, '#8a5a40'); R(a, 94, 145, 2, 7, '#6a4436'); R(a, 122, 145, 2, 7, '#6a4436')
    return cached('yard_' + mode, W, H, build)
