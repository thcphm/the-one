"""THE ONE: entry point: window, title screen and chapter flow."""
import asyncio
import os
import sys
import pygame

import font as FONT
import engine as E
from engine import (G, R, P, C, W, H, SW, SH, UI, L, tr, Scene, run_scene, fade_to, spawn, panel, save_game,
                    load_game, fresh_state, load_settings, toggle_lang, handle_event, update, render, save_settings)
from art import cached, grad_v, dith, rng, soft_glow, sparkle, lotus_icon
from audio import Audio
import story


def title_bg(a):
    R(a, 0, 0, W, H, '#6f6644'); dith(a, 0, 0, W, H, '#7c7350', 0.35)
    dith(a, 0, 0, 40, H, '#5a5236', 0.5); dith(a, 280, 0, 40, H, '#5a5236', 0.5)
    R(a, 52, 14, 216, 112, '#4f4830'); R(a, 56, 18, 208, 104, '#5f5838')
    grad_v(a, 60, 22, 200, 98, ['#c7d3d6', '#e2dcc8', '#efd5b0', '#f2cb9c'])
    r = rng(4)
    for _ in range(9):
        x, y = 60 + r() * 180, 30 + r() * 30
        R(a, x, y, 18 + r() * 20, 3, '#f6efe2'); R(a, x + 4, y - 2, 10, 2, '#f6efe2')
    x = 60
    while x < 260:
        w, h = 8 + int(r() * 14), 10 + int(r() * 24)
        R(a, x, 120 - h, min(w, 260 - x), h, '#a6b6b8' if r() < 0.5 else '#98aaae')
        x += w
    for i in range(4):
        R(a, 60, 22 + i * 4, 200, 2, '#8a8462')
    R(a, 158, 22, 4, 98, '#5f5838')
    R(a, 48, 122, 224, 6, '#4f4830')
    R(a, 0, 134, W, 46, '#5d6a86'); R(a, 0, 134, W, 3, '#7d8aa6'); dith(a, 0, 140, W, 40, '#4f5a74', 0.4)
    R(a, 70, 112, 12, 22, '#9aa8c0'); R(a, 71, 113, 10, 20, '#b8c4d8'); R(a, 75, 104, 2, 12, '#4a7a4a')
    lotus_icon(a, 69, 92, 2)
    R(a, 102, 128, 14, 6, '#c99a46'); R(a, 103, 127, 12, 1, '#e2bc6a'); R(a, 108, 126, 2, 1, '#a8823c')
    import math
    for i in range(18):
        P(a, 116 + i, 131 + round(math.sin(i / 3)), '#a8823c')
    soft_glow(a, 76, 100, 34, '#fff4dc', 0.4)


PARTS = [L('A Usual Day', 'Một ngày bình thường'), L('The Encounter', 'Cuộc gặp gỡ'),
         L('Her Wedding', 'Đám cưới của cô ấy'), L('Fragments of 9/1', 'Mảnh vỡ của lớp 9/1'),
         L('The Choice', 'Lựa chọn')]


class TitleScreen(Scene):
    """Series title layout: big title, subtitle, series line, menu list (see Nostalgia/SERIES.md)."""

    def init(self):
        self.save = load_game()
        self.mode = 'main'
        self.sel = 1 if self.save else 0
        self.rects = []
        G.hud['show'] = False
        G.fade['col'] = '#000'
        spawn(_fade_in())
        E.AU.music('title')

    def items(self):
        if self.mode == 'parts':
            l = [(('part', i + 1), L('Chapter %d  %s' % (i + 1, p['en']),
                                     'Chương %d  %s' % (i + 1, p['vi'])))
                 for i, p in enumerate(PARTS)]
            l.append(('back', L('Back', 'Quay lại')))
            return l
        l = [('new', L('Start', 'Bắt đầu'))]
        if self.save:
            ch = self.save['chapter']
            l.append(('cont', L('Continue, chapter %d' % ch, 'Tiếp tục chương %d' % ch)))
        l.append(('parts', L('Chapter select', 'Chọn chương')))
        l.append(('lang', L('Language: English', 'Ngôn ngữ: Tiếng Việt')))
        l.append(('quit', L('Quit', 'Thoát')))
        return l

    def locked(self):
        if self.mode != 'parts':
            return ()
        return tuple(i for i in range(len(PARTS)) if i + 1 > G.reached)

    def draw(self, a):
        a.blit(cached('title', W, H, title_bg), (0, 0))
        if int(G.t * 1.5) % 2:
            sparkle(a, 109, 126, G.t)

    def draw_ui(self, s):
        E.NUI.title_block(s, 1, 'THE ONE', None,
                          'Nostalgia', 46)
        labels = [tr(x[1]) for x in self.items()]
        self.rects = E.NUI.choice_list(s, 1, labels, self.sel, SW - 36, SH - 34, self.locked())
        if self.mode == 'parts':
            hint = tr(L('Up/Down choose   Enter play   Esc back', '↑ ↓ chọn   Enter chơi   Esc quay lại'))
        else:
            hint = tr(L('Up/Down choose   Enter   L language   M sound   F11 fullscreen',
                        '↑ ↓ chọn   Enter   L ngôn ngữ   M âm thanh   F11 toàn màn hình'))
        E.NUI.hint_bar(s, 1, hint)
        if G.endings:
            e = tr(L('Endings found: ', 'Kết thúc đã mở: ')) + '%d/3' % len(G.endings)
            FONT.draw(s, e, 14, 48, UI['dim'], 1)

    def back(self):
        self.mode, self.sel = 'main', 2 if self.save else 1

    def pick(self, i):
        l = self.items()
        if i >= len(l) or i in self.locked():
            E.AU.play('move')
            return
        E.AU.play('confirm')
        id_ = l[i][0]
        if id_ == 'lang':
            toggle_lang()
            return
        if id_ == 'parts':
            self.mode, self.sel = 'parts', 0
            return
        if id_ == 'back':
            self.back()
            return
        self.end(id_)

    def key(self, k):
        n = len(self.items())
        if k == 'up':
            self.sel = (self.sel + n - 1) % n
            E.AU.play('move')
        elif k in ('down', 'tab'):
            self.sel = (self.sel + 1) % n
            E.AU.play('move')
        elif k == 'ok':
            self.pick(self.sel)
        elif k == 'back' and self.mode == 'parts':
            self.back()
        elif k in ('left', 'right') and self.items()[self.sel][0] == 'lang':
            toggle_lang()

    def hover(self, x, y):
        for i, r in enumerate(self.rects):
            if r.collidepoint(x * 2, y * 2) and i != self.sel:
                self.sel = i
                E.AU.play('move')

    def click(self, x, y):
        for i, r in enumerate(self.rects):
            if r.collidepoint(x * 2, y * 2):
                self.sel = i
                self.pick(i)


async def _fade_in():
    await fade_to(0, 1.2)


def reset_fx():
    for k in G.fx:
        G.fx[k] = 0
    G.caption = None
    G.dlg = None
    G.menu = None
    G.hud['frags'] = False


async def play(frm):
    for c in range(frm, 6):
        G.state['chapter'] = c
        if c > G.reached:
            G.reached = c
            save_settings()
        save_game()
        reset_fx()
        await story.CHAPTERS[c - 1]()


async def flow(start_part=None, mp3=None):
    if mp3 is not None:  # test hook: open her music player directly (--mp3 / --mp3=N plays song N)
        import dream
        p = dream.MP3Player()
        G.fade['a'] = 0
        f = run_scene(p)
        if mp3 >= 0:
            p.start(mp3)
        await f
    if start_part:
        G.state = load_game() or fresh_state()
        await play(start_part)
    while True:
        reset_fx()
        r = await run_scene(TitleScreen())
        if r == 'quit':
            G.quit = True
            return
        await fade_to(1, 0.8)
        if r == 'new':
            G.state = fresh_state()
            await play(1)
        elif isinstance(r, tuple):  # chapter select
            G.state = fresh_state()
            await play(r[1])
        else:
            G.state = load_game() or fresh_state()
            await play(G.state['chapter'])


def make_icon():
    """Series app icon: the game's guiding object on 32x32 (THE TICKET: the 11:11 ticket).
    THE ONE: her lotus pocket watch."""
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    ink, gold, gold_l, paper = C('#2a2230'), C('#c99a46'), C('#e2bc6a'), C('#f3e6c4')
    s.fill(ink, (13, 0, 6, 5))
    s.fill(gold, (14, 1, 4, 3))
    s.fill(gold_l, (14, 1, 4, 1))
    pygame.draw.circle(s, ink, (16, 18), 14)
    pygame.draw.circle(s, gold, (16, 18), 13)
    pygame.draw.circle(s, gold_l, (15, 17), 12)
    pygame.draw.circle(s, ink, (16, 18), 11)
    pygame.draw.circle(s, paper, (16, 18), 10)
    for x, y in ((16, 9), (16, 27), (7, 18), (25, 18)):
        s.set_at((x, y), C('#9a7a55'))
    lotus_icon(s, 9, 11, 2)
    return s


async def main():
    pygame.init()
    pygame.display.set_caption('THE ONE')
    display = None
    if sys.platform == 'emscripten':  # browser: draw at 640x360, then scale to whatever canvas the page gives
        display = pygame.display.set_mode((SW * 2, SH * 2))  # the page's canvas is 1280x720
        screen = display if display.get_size() == (SW, SH) else pygame.Surface((SW, SH))
        E.MOUSE_SCALE[:] = [SW / display.get_width(), SH / display.get_height()]
    else:
        screen = pygame.display.set_mode((SW, SH), pygame.SCALED | pygame.RESIZABLE)
    try:  # series rule: open at 1280x720 (art 320x180 x4) when the desktop has room
        dw, dh = pygame.display.get_desktop_sizes()[0]
        if dw >= 1300 and dh >= 780:
            win = pygame.Window.from_display_module()
            win.size = (SW * 2, SH * 2)
            win.position = pygame.WINDOWPOS_CENTERED
    except (AttributeError, IndexError, pygame.error):
        pass
    try:
        pygame.display.set_icon(make_icon())
    except pygame.error:
        pass
    clean_temp()
    E.AU = Audio()
    load_settings()
    start = None
    mp3 = None
    for arg in sys.argv[1:]:
        if arg.startswith('--mp3'):
            mp3 = int(arg.split('=')[1]) if '=' in arg else -1
        if arg.startswith('--part='):
            start = int(arg.split('=')[1])
        elif arg == '--vi':
            G.lang = 'vi'
    if sys.platform == 'emscripten':  # browser: the same switches from the address, e.g. #part=4 or #mp3
        import web as WEB
        try:
            tag = str(WEB.window().location.hash or '').lstrip('#')
        except Exception:
            tag = ''
        if tag.startswith('part='):
            try:
                start = int(tag.split('=')[1])
            except ValueError:
                pass
        elif tag == 'mp3':
            mp3 = -1
    spawn(flow(start, mp3))
    clock = pygame.time.Clock()
    while not G.quit:
        dt = min(0.05, clock.tick(60) / 1000)
        for e in pygame.event.get():
            handle_event(e)
        update(dt)
        if G.restart:  # pause menu: drop the running chapter and show the title again
            back_to_title()
        render(screen, dt)
        if display is not None and screen is not display:
            pygame.transform.scale(screen, display.get_size(), display)
        pygame.display.flip()
        await asyncio.sleep(0)  # hand the frame back to the browser
    if hasattr(G.scene, 'stop'):
        G.scene.stop()  # closes a playing video and deletes its temp audio
    save_settings()
    pygame.quit()


def back_to_title():
    G.restart = False
    if hasattr(G.scene, 'stop'):
        G.scene.stop()
    E.TASKS.clear()
    G.tweens.clear()
    reset_fx()
    G.scene = None
    G.hud['show'] = False
    G.fade['a'] = 1.0
    G.fade['col'] = '#000'
    E.AU.stop_music(True)
    E.AU.rain(False)
    spawn(flow())


def clean_temp():
    """Remove soundtrack WAVs left behind if the game was killed mid-song."""
    import glob
    import tempfile
    for f in glob.glob(os.path.join(tempfile.gettempdir(), 'theone_*.wav')):
        try:
            os.remove(f)
        except OSError:
            pass


if __name__ == '__main__':
    asyncio.run(main())
