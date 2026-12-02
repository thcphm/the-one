"""Core: coroutine scheduler, loop helpers, dialogue, menus, HUD, effects,
save/load and the side-view `explore` scenes."""
import json
import math
import os
import random
import sys
import pygame

import font as FONT

W, H, SW, SH = 320, 180, 640, 360

# ---------------- paths ----------------
def app_dir():
    """Folder next to the exe (or the script) for save files."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def res_path(rel):
    """Bundled resource path (PyInstaller unpacks into sys._MEIPASS)."""
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


import nostalgia_ui as NUI  # series UI kit (GAME/Nostalgia/shared)

# series rule: saves live in %APPDATA%/Nostalgia/THE ONE (old saves next to the exe are copied once)
DATA_DIR = NUI.data_dir('THE ONE', [app_dir()], ['save.json', 'settings.json'])
SAVE_FILE = os.path.join(DATA_DIR, 'save.json')
SETTINGS_FILE = os.path.join(DATA_DIR, 'settings.json')

import web as WEB  # browser build: saves live in localStorage
if WEB.IS_WEB:
    DATA_DIR = '/tmp/the-one'
    WEB.restore_files(DATA_DIR, ['save.json', 'settings.json'])
    SAVE_FILE = os.path.join(DATA_DIR, 'save.json')
    SETTINGS_FILE = os.path.join(DATA_DIR, 'settings.json')

# ---------------- colours ----------------
_ccache = {}


def C(c):
    """'#rrggbb' or 'rgba(r,g,b,a)' or tuple -> RGBA tuple."""
    if isinstance(c, tuple):
        return c if len(c) == 4 else (c[0], c[1], c[2], 255)
    v = _ccache.get(c)
    if v:
        return v
    if c.startswith('#'):
        n = int(c[1:], 16)
        v = (n >> 16 & 255, n >> 8 & 255, n & 255, 255)
    else:
        parts = c[c.index('(') + 1:c.index(')')].split(',')
        a = float(parts[3]) if len(parts) > 3 else 1
        v = (int(parts[0]), int(parts[1]), int(parts[2]), int(round(a * 255)))
    _ccache[c] = v
    return v



UI = dict(navy=NUI.PAL['ink'], navy2=NUI.PAL['ink2'], line=NUI.PAL['paper'], text=NUI.PAL['text'], dim=NUI.PAL['dim'],
          gold=NUI.PAL['gold'], red=NUI.PAL['red'], green=NUI.PAL['green'], dark=NUI.PAL['shadow'])


def R(s, x, y, w, h, c):
    c = C(c)
    x, y, w, h = int(round(x)), int(round(y)), int(round(w)), int(round(h))
    if w <= 0 or h <= 0:
        return
    if c[3] >= 255:
        s.fill(c[:3], (x, y, w, h))
    else:
        key = (w, h, c)
        t = _acache.get(key)
        if t is None:
            t = pygame.Surface((w, h), pygame.SRCALPHA)
            t.fill(c)
            if len(_acache) > 400:
                _acache.clear()
            _acache[key] = t
        s.blit(t, (x, y))


_acache = {}


def P(s, x, y, c):
    R(s, x, y, 1, 1, c)


# ---------------- text ----------------
def L(en, vi):
    return {'en': en, 'vi': vi}


def tr(x):
    if x is None:
        return ''
    if isinstance(x, str):
        return x
    return x.get(G.lang) or x['en']


def clamp(v, a, b):
    return a if v < a else b if v > b else v


def lerp(a, b, k):
    return a + (b - a) * k


def ease(k):
    return 2 * k * k if k < 0.5 else 1 - (-2 * k + 2) ** 2 / 2


def rnd(a, b):
    return a + random.random() * (b - a)


def sign(v):
    return (v > 0) - (v < 0)


# ---------------- coroutine scheduler ----------------
class Fut:
    __slots__ = ('done', 'value')

    def __init__(self):
        self.done = False
        self.value = None

    def set(self, v=None):
        if not self.done:
            self.done = True
            self.value = v

    def __await__(self):
        while not self.done:
            yield self
        return self.value


class Task:
    def __init__(self, coro):
        self.coro = coro
        self.wait = None
        self.fut = Fut()


TASKS = []


def spawn(coro):
    t = Task(coro)
    TASKS.append(t)
    _step_task(t)
    return t.fut


def _step_task(t):
    progressed = False
    while True:
        if t.wait is not None and not t.wait.done:
            return progressed
        try:
            t.wait = t.coro.send(None)
            progressed = True
        except StopIteration as e:
            if t in TASKS:
                TASKS.remove(t)
            t.fut.set(e.value)
            return True
        except Exception:
            import traceback
            traceback.print_exc()
            log_error(traceback.format_exc())
            if t in TASKS:
                TASKS.remove(t)
            t.fut.set(None)
            return True


def run_tasks():
    for _ in range(20):
        any_prog = False
        for t in list(TASKS):
            if _step_task(t):
                any_prog = True
        if not any_prog:
            break


ERRORS = []


def log_error(msg):
    ERRORS.append(msg)
    try:
        with open(os.path.join(app_dir(), 'error-log.txt'), 'a', encoding='utf-8') as f:
            f.write(msg + '\n')
    except OSError:
        pass


# ---------------- global state ----------------
class _G:
    pass


G = _G()
G.t = 0.0
G.keys = {}
G.mouse = [-99, -99, -99, -99]  # art x, art y, screen x, screen y
G.tweens = []
G.floats = []
G.fx = dict(glitch=0, dim=0, rain=0, snow=0, blur=0, sat=0, shake=0, flash=0)
G.hud = dict(show=False, shown=53, frags=False)
G.scene = None
G.dlg = None
G.menu = None
G.caption = None
G.fade = dict(a=1.0, col='#000')
G.lang = 'vi'  # series rule: Vietnamese first
G.endings = []
G.reached = 1  # highest chapter reached, unlocks Chapter select
G.restart = False  # set by the pause menu: main loop goes back to the title
G.vol_t = 0.0  # seconds left to show the volume chip
G.quit = False
AU = None  # set by main


def fresh_state():
    return dict(battery=53, day=1, fragment_count=0, choice=None, chapter=1, clock='7:00 AM',
                frags=dict(lotus=False, green=False, xmas=False, straw=False))


G.state = fresh_state()


def save_game():
    try:
        with open(SAVE_FILE, 'w', encoding='utf-8') as f:
            json.dump(G.state, f, ensure_ascii=False, indent=1)
    except OSError:
        pass
    WEB.keep_file(SAVE_FILE)


def load_game():
    try:
        with open(SAVE_FILE, encoding='utf-8') as f:
            s = json.load(f)
        if s and s.get('chapter'):
            st = fresh_state()
            st.update(s)
            fr = fresh_state()['frags']
            fr.update(s.get('frags') or {})
            st['frags'] = fr
            return st
    except (OSError, ValueError):
        pass
    return None


def save_settings():
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(dict(lang=G.lang, endings=G.endings, reached=G.reached, muted=AU.muted if AU else False,
                           volume=AU.master if AU else 1.0), f)
    except OSError:
        pass
    WEB.keep_file(SETTINGS_FILE)


def load_settings():
    try:
        with open(SETTINGS_FILE, encoding='utf-8') as f:
            s = json.load(f)
        G.lang = 'en' if s.get('lang') == 'en' else 'vi'
        G.endings = s.get('endings') or []
        G.reached = int(s.get('reached') or 1)
        if AU:
            AU.master = max(0.0, min(1.0, float(s.get('volume', 1.0))))
            AU.set_muted(bool(s.get('muted')))
    except (OSError, ValueError):
        pass


# ---------------- tweens ----------------
def tween(dur, fn=None):
    f = Fut()
    G.tweens.append([0.0, max(0.0001, dur), fn, f])
    if fn:
        fn(0)
    return f


def wait(s):
    return tween(s)


def fade_to(a, dur=0.8, col=None):
    if col:
        G.fade['col'] = col
    fr = G.fade['a']

    def fn(k):
        G.fade['a'] = lerp(fr, a, ease(k))
    return tween(dur, fn)


def fx_to(name, v, dur):
    fr = G.fx[name]

    def fn(k):
        G.fx[name] = lerp(fr, v, k)
    return tween(dur, fn)


async def gather(*futs):
    for f in futs:
        await f


# ---------------- battery / clock ----------------
def set_battery(v):
    G.state['battery'] = int(clamp(round(v), 0, 100))


def float_text(text, x, y, col):
    G.floats.append([text, x, y, 0.0, col])


def drain(n):
    if not n:
        return
    set_battery(G.state['battery'] - n)
    AU.play('drain')
    float_text('-%d%%' % n, SW - 46, 40, UI['red'])


def charge(n):
    set_battery(G.state['battery'] + n)
    AU.play('charge')
    float_text('+%d%%' % n, SW - 46, 40, UI['green'])


def set_clock(s):
    G.state['clock'] = s


# ---------------- dialogue ----------------
def say(text, name=None, pos='bottom', speed=42):
    f = Fut()
    G.dlg = dict(text=text, name=name, pos=pos, n=0.0, t=0.0, fut=f, speed=speed, blip=0)
    return f


async def talk(lines):
    for l in lines:
        if isinstance(l, (list, tuple)):
            await say(l[1], name=l[0])
        else:
            await say(l)


def advance_dlg():
    d = G.dlg
    if not d or d['t'] < 0.12:
        return
    n = FONT.length(tr(d['text']))
    if d['n'] < n:
        d['n'] = n
    else:
        G.dlg = None
        AU.play('click')
        d['fut'].set()


def choose(opts, question=None, name=None):
    f = Fut()
    G.menu = dict(opts=opts, sel=0, fut=f, q=question, name=name, t=0.0, rects=[])
    return f


def menu_pick(i):
    m = G.menu
    if not m or m['t'] < 0.15:
        return
    G.menu = None
    AU.play('confirm')
    m['fut'].set(i)


async def title_card(big, small, hold=1.8):
    await fade_to(1, 0.8)
    G.caption = dict(big=big, small=small, a=0.0)

    def fin(k):
        G.caption['a'] = k
    await tween(0.8, fin)
    await wait(hold)

    def fout(k):
        G.caption['a'] = 1 - k
    await tween(0.7, fout)
    G.caption = None


# ---------------- scenes ----------------
def hv(h, k, default=None):
    v = h.get(k, default)
    return v() if callable(v) and k in ('x', 'y', 'w', 'h', 'at') else v


class Scene:
    """Base class for scenes. Subclasses override draw/draw_ui/update/key/click."""
    ended = False

    def __init__(self):
        self.fut = Fut()

    def end(self, v=None):
        self.ended = True
        self.fut.set(v)

    def update(self, dt): pass
    def draw(self, a): pass
    def draw_ui(self, s): pass
    def key(self, k): pass
    def click(self, x, y): pass
    def hover(self, x, y): pass


def run_scene(sc):
    G.scene = sc
    if hasattr(sc, 'init'):
        sc.init()
    return sc.fut


class Explore(Scene):
    """Side-view room: walk with arrows/click, use hotspots with Space/click."""

    def __init__(self, d):
        super().__init__()
        self.d = d
        self.px = d.get('startX', 40)
        self.py = d.get('floorY', 150)
        self.facing = d.get('facing', 1)
        self.frame = 0
        self.ft = 0.0
        self.target = None
        self.target_f = None
        self.busy = False
        self.cam = 0
        self.walked = 0.0
        self.width = d.get('width', W)
        self.v = d.get('vars', {})
        self.minX = d.get('minX', 8)
        self.maxX = d.get('maxX', self.width - 8)
        for z in d.get('zones', []):
            z['fired'] = False

    def walk_to(self, x):
        f = Fut()
        self.target = clamp(x, self.minX, self.maxX)
        self.target_f = f
        return f

    def hots(self):
        return [h for h in self.d.get('hotspots', []) if not h.get('show') or h['show'](self)]

    def hot_cost(self, h):
        c = h.get('cost', 0)
        return (c(self) if callable(c) else c) or 0

    def nearest(self):
        best, bd = None, 1e9
        for h in self.hots():
            dd = abs(hv(h, 'x') + hv(h, 'w') / 2 - self.px)
            if dd < h.get('range', 24) and dd < bd:
                bd, best = dd, h
        return best

    def hot_at(self, x, y):
        wx = x + self.cam
        for h in reversed(self.hots()):
            hx, hy, hw, hh = hv(h, 'x'), hv(h, 'y'), hv(h, 'w'), hv(h, 'h')
            if hx <= wx < hx + hw and hy <= y < hy + hh:
                return h
        return None

    def run(self, fn):
        async def wrapper():
            self.busy = True
            self.target = None
            try:
                await fn(self)
            except Exception:
                import traceback
                log_error(traceback.format_exc())
            self.busy = False
        return spawn(wrapper())

    def use(self, h):
        if self.busy or self.ended:
            return

        async def act(sc):
            at = hv(h, 'at')
            if at is None:
                at = hv(h, 'x') + hv(h, 'w') / 2
            if not h.get('noWalk') and abs(at - self.px) > 2:
                await self.walk_to(at)
            cx = hv(h, 'x') + hv(h, 'w') / 2
            self.facing = h.get('face') or (1 if cx >= self.px else -1)
            self.frame = 0
            c = self.hot_cost(h)
            if c:
                drain(c)
            if h.get('act'):
                await h['act'](self)
        self.run(act)

    def update(self, dt):
        d = self.d
        mv = 0
        if self.target is not None:
            diff = self.target - self.px
            if abs(diff) < 1.5:
                self.px = self.target
                self.target = None
                f, self.target_f = self.target_f, None
                if f:
                    f.set()
            else:
                mv = sign(diff)
        elif not self.busy and not self.ended and not G.dlg and not G.menu and not d.get('noWalk'):
            if G.keys.get('left'):
                mv = -1
            elif G.keys.get('right'):
                mv = 1
        if mv:
            nx = clamp(self.px + mv * d.get('speed', 52) * dt, self.minX, self.maxX)
            moved = abs(nx - self.px)
            self.px = nx
            self.facing = mv
            self.ft += dt
            fr = int(self.ft * 8) % 4
            if fr != self.frame and fr in (1, 3):
                AU.play('step')
            self.frame = fr
            if d.get('walkDrain') and not self.busy:
                self.walked += moved
                if self.walked >= d['walkDrain']:
                    self.walked -= d['walkDrain']
                    drain(1)
            if moved == 0 and self.target is not None:
                f, self.target_f = self.target_f, None
                self.target = None
                if f:
                    f.set()
        else:
            self.frame = 0
            self.ft = 0
        if not self.busy and not self.ended:
            for z in d.get('zones', []):
                if z['fired']:
                    continue
                hit = self.px <= z['x'] if z.get('dir', 1) < 0 else self.px >= z['x']
                if hit and (not z.get('when') or z['when'](self)):
                    z['fired'] = True
                    self.run(z['act'])
                    break
        self.cam = int(round(clamp(self.px - W / 2, 0, self.width - W)))
        if d.get('update'):
            d['update'](dt, self)

    def draw(self, a):
        from art import person
        d = self.d
        d['draw'](a, self.cam, self)
        if not (d.get('hidePlayer') and d['hidePlayer'](self)):
            look = dict(d['look'](self)) if d.get('look') else {}
            o = dict(facing=self.facing, frame=self.frame)
            o.update(look)
            person(a, int(round(self.px - self.cam)), self.py, o)
        if d.get('drawFront'):
            d['drawFront'](a, self.cam, self)

    def draw_ui(self, s):
        if self.ended:
            return
        if self.d.get('drawUI'):
            self.d['drawUI'](s, self)
        if self.busy or G.dlg or G.menu:
            return
        hov = self.hot_at(G.mouse[0], G.mouse[1])
        h = hov or self.nearest()
        if not h:
            return
        x, y, w, hh = (hv(h, 'x') - self.cam) * 2, hv(h, 'y') * 2, hv(h, 'w') * 2, hv(h, 'h') * 2
        brackets(s, x, y, w, hh, UI['gold'] if hov else UI['text'])
        c = self.hot_cost(h)
        label = tr(h['label']) + ('  -%d%%' % c if c else '')
        if not hov:
            label = '[Space] ' + label
        lw = FONT.width(label, 2) + 12
        lx = clamp(x + w / 2 - lw / 2, 4, SW - lw - 4)
        ly = max(40, y - 26)
        panel(s, lx, ly, lw, 22, False)
        FONT.draw(s, label, lx + 6, ly + 7, UI['gold'] if hov else UI['text'], 2)

    def key(self, k):
        if self.busy or self.ended:
            return
        if k in ('ok', 'up'):
            h = self.nearest()
            if h:
                self.use(h)

    def click(self, x, y):
        if self.busy or self.ended:
            return
        h = self.hot_at(x, y)
        if h:
            self.use(h)
        elif not self.d.get('noWalk'):
            self.walk_to(x + self.cam)


def explore(d):
    sc = Explore(d)
    G.scene = sc
    if d.get('init'):
        d['init'](sc)
    return sc.fut


# ---------------- UI drawing ----------------
def panel(s, x, y, w, h, dashed):
    """Series panel: `dashed` (big boxes) gets the full frame, small ones the light chip."""
    if dashed:
        NUI.panel(s, x, y, w, h, 1)
    else:
        NUI.chip(s, x, y, w, h, 1)


def brackets(s, x, y, w, h, col):
    b, t = 6, 2
    blink = 1 if int(G.t * 3) % 2 else 0
    x -= 2 + blink
    y -= 2 + blink
    w += 4 + blink * 2
    h += 4 + blink * 2
    for r in ((x, y, b, t), (x, y, t, b), (x + w - b, y, b, t), (x + w - t, y, t, b),
              (x, y + h - t, b, t), (x, y + h - b, t, b), (x + w - b, y + h - t, b, t), (x + w - t, y + h - b, t, b)):
        s.fill(col, [int(v) for v in r])


def down_arrow(s, x, y, col):
    s.fill(col, (x, y, 10, 2))
    s.fill(col, (x + 2, y + 2, 6, 2))
    s.fill(col, (x + 4, y + 4, 2, 2))


def dlg_box(s, text, name, n, pos, done):
    return NUI.dialog_box(s, 1, text, tr(name) if name else None, n, done, G.t, pos=pos)


def draw_dialogue(s):
    d = G.dlg
    if not d:
        return
    full = tr(d['text'])
    dlg_box(s, full, d['name'], int(d['n']), d['pos'], d['n'] >= FONT.length(full))


def draw_menu(s):
    m = G.menu
    if not m:
        return
    top = SH - 14
    if m['q']:
        top = dlg_box(s, tr(m['q']), m['name'], 9999, 'bottom', False)
    labels = [tr(o) for o in m['opts']]
    m['rects'] = NUI.choice_list(s, 1, labels, m['sel'], SW - 28, top - 30)


def battery_icon(s, x, y, pct):
    w, h = 34, 14
    for r in ((x, y, w, 2), (x, y + h - 2, w, 2), (x, y, 2, h), (x + w - 2, y, 2, h), (x + w, y + 4, 3, h - 8)):
        s.fill(UI['text'], r)
    col = C('#8fd47a') if pct > 50 else C('#f0c85a') if pct > 20 else C('#f06a5a')
    fw = int(round((w - 6) * pct / 100))
    if fw > 0:
        s.fill(col, (x + 3, y + 3, fw, h - 6))


FRAG_ICONS = ['lotus', 'green', 'xmas', 'straw']


def draw_hud(s):
    if not G.hud['show']:
        return
    from art import frag_icon
    b = int(round(G.hud['shown']))
    clock = G.state.get('clock') or ''
    # series rule: story HUD sits top-left, system buttons top-right
    tw, pw = FONT.width(clock, 2), FONT.width('100%', 2)
    w = tw + pw + 76
    x, y = 8, 8
    panel(s, x, y, w, 26, False)
    FONT.draw(s, clock, x + 10, y + 9, UI['text'], 2)
    battery_icon(s, x + tw + 22, y + 6, b)
    low = b <= 20 and int(G.t * 2) % 2 == 0
    FONT.draw(s, '%d%%' % b, x + tw + 64, y + 9, UI['red'] if low else UI['text'], 2)
    if G.hud['frags']:
        fx = x + 6
        panel(s, fx - 6, y + 32, 4 * 26 + 10, 28, False)
        for i, k in enumerate(FRAG_ICONS):
            frag_icon(s, fx + i * 26, y + 36, k, G.state['frags'][k], 2)


BTN_SND = pygame.Rect(SW - 36, 8, 28, 26)
BTN_LANG = pygame.Rect(SW - 108, 8, 66, 26)


def draw_buttons(s):
    panel(s, BTN_LANG.x, BTN_LANG.y, BTN_LANG.w, BTN_LANG.h, False)
    FONT.draw(s, 'EN', BTN_LANG.x + 9, BTN_LANG.y + 9, UI['gold'] if G.lang == 'en' else UI['dim'], 2)
    FONT.draw(s, '/', BTN_LANG.x + 31, BTN_LANG.y + 9, UI['dim'], 2)
    FONT.draw(s, 'VI', BTN_LANG.x + 41, BTN_LANG.y + 9, UI['gold'] if G.lang == 'vi' else UI['dim'], 2)
    if G.vol_t > 0:
        t = tr(L('Volume ', 'Âm lượng ')) + '%d%%' % round(AU.master * 100 * (0 if AU.muted else 1))
        w = FONT.width(t, 1) + 16
        panel(s, SW - w - 8, 40, w, 18, False)
        FONT.draw(s, t, SW - w, 46, UI['text'], 1)
    panel(s, BTN_SND.x, BTN_SND.y, BTN_SND.w, BTN_SND.h, False)
    FONT.draw(s, '♪', BTN_SND.x + 8, BTN_SND.y + 9, C('#555872') if AU.muted else UI['text'], 2)
    if AU.muted:
        s.fill(UI['red'], (BTN_SND.x + 6, BTN_SND.y + 18, 16, 2))


def toggle_lang():
    G.lang = 'vi' if G.lang == 'en' else 'en'
    save_settings()
    AU.play('click')


def toggle_mute():
    AU.set_muted(not AU.muted)
    save_settings()


# ---------------- particles ----------------
RAIN = [[random.random() * (W + 40), random.random() * H, 3 + random.random() * 4, 220 + random.random() * 90] for _ in range(160)]
SNOW = [[random.random() * W, random.random() * H, 8 + random.random() * 14, random.random() * 6, 2 if random.random() < 0.25 else 1] for _ in range(90)]
_rain_col = None


def draw_particles(a, dt):
    global _rain_col
    if G.fx['rain'] > 0:
        if _rain_col is None:
            _rain_col = C('rgba(170,185,220,0.55)')
        n = int(len(RAIN) * G.fx['rain'])
        drop = pygame.Surface((1, 7), pygame.SRCALPHA)
        drop.fill(_rain_col)
        for i in range(n):
            r = RAIN[i]
            r[1] += r[3] * dt
            r[0] -= r[3] * 0.18 * dt
            if r[1] > H:
                r[1] = -r[2]
                r[0] = random.random() * (W + 40)
            a.blit(drop, (int(r[0]), int(r[1])), (0, 0, 1, int(r[2])))
            if 150 < r[1] < 152 + r[3] * dt:
                a.blit(drop, (int(r[0]) - 1, 156 + i % 20), (0, 0, 1, 1))
    if G.fx['snow'] > 0:
        n = int(len(SNOW) * G.fx['snow'])
        for i in range(n):
            f = SNOW[i]
            f[1] += f[2] * dt
            f[3] += dt
            if f[1] > H:
                f[1] = -2
                f[0] = random.random() * W
            a.fill((251, 246, 240), (int(f[0] + math.sin(f[3]) * 3), int(f[1]), f[4], f[4]))


# ---------------- update / render ----------------
def update(dt):
    G.t += dt
    for tw in list(G.tweens):
        tw[0] += dt
        k = min(1.0, tw[0] / tw[1])
        if tw[2]:
            tw[2](k)
        if k >= 1:
            if tw in G.tweens:
                G.tweens.remove(tw)
            tw[3].set()
    d = G.dlg
    if d:
        d['t'] += dt
        n = FONT.length(tr(d['text']))
        if d['n'] < n:
            d['n'] = min(n, d['n'] + d['speed'] * dt)
            bn = int(d['n'] / 2)
            if bn != d['blip']:
                d['blip'] = bn
                AU.play('blip')
    if d and G.dlg is d and d['t'] > 0.08 and pygame.key.get_mods() & pygame.KMOD_CTRL:
        G.dlg = None  # series rule: hold Ctrl to skip through dialogue
        d['fut'].set()
    if G.menu:
        G.menu['t'] += dt
    if G.scene:
        G.scene.update(dt)
    target, sh = G.state['battery'], G.hud['shown']
    if abs(target - sh) > 0.05:
        G.hud['shown'] = sh + clamp(target - sh, -18 * dt, 18 * dt) * (3 if abs(target - sh) > 20 else 1)
    else:
        G.hud['shown'] = target
    for f in list(G.floats):
        f[3] += dt
        if f[3] > 1.4:
            G.floats.remove(f)
    if G.fx['flash'] > 0:
        G.fx['flash'] = max(0, G.fx['flash'] - dt * 2)
    G.vol_t = max(0.0, G.vol_t - dt)
    run_tasks()
    AU.update()


ART = None
_overlay_cache = {}


def _overlay(col, alpha):
    key = (col, int(alpha * 255))
    o = _overlay_cache.get(key)
    if o is None:
        o = pygame.Surface((SW, SH))
        o.fill(col)
        o.set_alpha(int(alpha * 255))
        if len(_overlay_cache) > 600:
            _overlay_cache.clear()
        _overlay_cache[key] = o
    return o


def render(S, dt):
    global ART
    if ART is None:
        ART = pygame.Surface((W, H))
    a = ART
    a.fill((0, 0, 0))
    if G.scene:
        G.scene.draw(a)
    draw_particles(a, dt)
    S.fill((0, 0, 0))
    fx = G.fx
    big = pygame.transform.scale(a, (SW, SH))
    if fx['blur'] > 0:
        k = 1 + fx['blur'] * 5
        small = pygame.transform.smoothscale(a, (max(8, int(W / k)), max(8, int(H / k))))
        big = pygame.transform.smoothscale(small, (SW, SH))
    if fx['sat'] > 0:
        b2 = big.copy()
        # vivid: deepen colours (multiply) then add a little glow back
        big.blit(b2, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        b2.set_alpha(int(min(1, fx['sat']) * 70))
        big.blit(b2, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        tmp = b2.copy()
        tmp.set_alpha(int(255 * (1 - min(1, fx['sat']) * 0.6)))
        big.blit(tmp, (0, 0))
    ox = oy = 0
    if fx['shake'] > 0:
        ox = int(round(rnd(-1, 1) * fx['shake'])) * 2
        oy = int(round(rnd(-1, 1) * fx['shake'])) * 2
    S.blit(big, (ox, oy))
    if fx['glitch'] > 0:
        draw_glitch(S, big, fx['glitch'])
    if fx['dim'] > 0:
        S.blit(_overlay((4, 5, 14), fx['dim']), (0, 0))
    if fx['flash'] > 0:
        S.blit(_overlay((255, 250, 240), fx['flash']), (0, 0))
    if G.scene:
        G.scene.draw_ui(S)
    draw_hud(S)
    for f in G.floats:
        FONT.draw(S, f[0], f[1], f[2] + f[3] * 18, f[4], 2)
    if G.fade['a'] > 0.001:
        S.blit(_overlay(C(G.fade['col'])[:3], G.fade['a']), (0, 0))
    if G.caption:
        draw_caption(S)
    draw_dialogue(S)
    draw_menu(S)
    draw_buttons(S)


def draw_caption(S):
    c = G.caption
    alpha = int(clamp(c['a'], 0, 1) * 255)
    if alpha <= 0:
        return
    dark = C(G.fade['col'])[:3] == (0, 0, 0)
    NUI.caption(S, 1, tr(c['big']), tr(c['small']) if c.get('small') else None, alpha, light=not dark)


def draw_glitch(S, big, g):
    n = 3 + int(g * 10)
    for _ in range(n):
        if random.random() > g + 0.15:
            continue
        y = random.randrange(H)
        h = 1 + int(random.random() * 14 * g)
        off = int(round((random.random() - 0.5) * 40 * g))
        S.blit(big, (off * 2, y * 2), (0, y * 2, SW, h * 2))
    if random.random() < g * 0.6:
        b2 = big.copy()
        b2.set_alpha(int(64 * g))
        S.blit(b2, (int(rnd(-6, 6)) * 2, 0), special_flags=pygame.BLEND_RGB_ADD)
    cols = [(255, 60, 120), (60, 255, 220), (255, 255, 255)]
    for i in range(int(4 * g)):
        bar = pygame.Surface((SW, 2 + random.randrange(6) * 2))
        bar.fill(cols[i % 3])
        bar.set_alpha(55)
        S.blit(bar, (0, random.randrange(SH // 2) * 2))


# ---------------- input ----------------
KEYMAP = {pygame.K_LEFT: 'left', pygame.K_a: 'left', pygame.K_RIGHT: 'right', pygame.K_d: 'right',
          pygame.K_UP: 'up', pygame.K_w: 'up', pygame.K_DOWN: 'down', pygame.K_s: 'down',
          pygame.K_SPACE: 'ok', pygame.K_RETURN: 'ok', pygame.K_KP_ENTER: 'ok', pygame.K_z: 'ok', pygame.K_e: 'ok',
          pygame.K_ESCAPE: 'back', pygame.K_TAB: 'tab',
          pygame.K_BACKSPACE: 'back'}
for _d in range(10):
    KEYMAP[getattr(pygame, 'K_%d' % _d)] = str(_d)
    KEYMAP[getattr(pygame, 'K_KP%d' % _d)] = str(_d)


async def pause_menu():
    c = await choose([L('Keep playing', 'Chơi tiếp'), L('Back to title', 'Về màn hình tiêu đề')],
                     L('Paused. Progress is kept from the start of this chapter.',
                       'Tạm dừng. Tiến độ được lưu từ đầu chương này.'))
    if c == 1:
        G.restart = True


def dispatch_key(k):
    if (k == 'back' and not G.dlg and not G.menu and isinstance(G.scene, Explore)
            and not G.scene.busy and not G.scene.ended):
        spawn(pause_menu())
        return
    if G.dlg:
        if k == 'ok':
            advance_dlg()
        return
    if G.menu:
        m = G.menu
        n = len(m['opts'])
        if k in ('up', 'left'):
            m['sel'] = (m['sel'] + n - 1) % n
            AU.play('move')
        elif k in ('down', 'right', 'tab'):
            m['sel'] = (m['sel'] + 1) % n
            AU.play('move')
        elif k == 'ok':
            menu_pick(m['sel'])
        return
    if G.scene and not G.scene.ended:
        G.scene.key(k)


def handle_event(e):
    if e.type == pygame.QUIT:
        G.quit = True
    elif e.type == pygame.KEYDOWN:
        if e.key == pygame.K_l:
            toggle_lang()
            return
        if e.key == pygame.K_m:
            toggle_mute()
            return
        if e.key in (pygame.K_MINUS, pygame.K_KP_MINUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
            step = -0.1 if e.key in (pygame.K_MINUS, pygame.K_KP_MINUS) else 0.1
            AU.set_master(AU.master + step)
            if AU.muted and step > 0:
                AU.set_muted(False)
            G.vol_t = 1.6
            save_settings()
            return
        if e.key == pygame.K_F11 or (e.key == pygame.K_RETURN and e.mod & pygame.KMOD_ALT):
            try:
                if WEB.IS_WEB:
                    doc = WEB.window().document
                    if doc.fullscreenElement:
                        doc.exitFullscreen()
                    else:
                        doc.documentElement.requestFullscreen()
                else:
                    pygame.display.toggle_fullscreen()
            except Exception:
                pass
            return
        k = KEYMAP.get(e.key)
        if k:
            G.keys[k] = True
            dispatch_key(k)
    elif e.type == pygame.KEYUP:
        k = KEYMAP.get(e.key)
        if k:
            G.keys[k] = False
    elif e.type == pygame.WINDOWFOCUSLOST:
        G.keys = {}
    elif e.type == pygame.MOUSEMOTION:
        set_mouse(e.pos)
        m = G.menu
        if m:
            for i, r in enumerate(m['rects']):
                if r.collidepoint(G.mouse[2], G.mouse[3]) and m['sel'] != i:
                    m['sel'] = i
                    AU.play('move')
        if G.scene:
            G.scene.hover(G.mouse[0], G.mouse[1])
    elif e.type == pygame.MOUSEWHEEL:
        if G.scene and hasattr(G.scene, 'wheel') and not G.dlg and not G.menu:
            G.scene.wheel(e.y)
    elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
        set_mouse(e.pos)
        click_at(G.mouse[2], G.mouse[3])


MOUSE_SCALE = [1.0, 1.0]  # browser: canvas pixels -> 640x360 game pixels (set in main)


def set_mouse(pos):
    sx, sy = pos[0] * MOUSE_SCALE[0], pos[1] * MOUSE_SCALE[1]
    G.mouse[:] = [sx / 2, sy / 2, sx, sy]


def click_at(sx, sy):
    G.mouse[:] = [sx / 2, sy / 2, sx, sy]
    if BTN_LANG.collidepoint(sx, sy):
        toggle_lang()
        return
    if BTN_SND.collidepoint(sx, sy):
        toggle_mute()
        return
    if G.dlg:
        advance_dlg()
        return
    if G.menu:
        for i, r in enumerate(G.menu['rects']):
            if r.collidepoint(sx, sy):
                menu_pick(i)
        return
    if G.scene and not G.scene.ended:
        G.scene.click(sx / 2, sy / 2)
