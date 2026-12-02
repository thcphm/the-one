"""Runtime-synthesised sound: effects, rain loop and looping music tracks.
No audio files: every sound is generated into a pygame Sound at startup."""
import array
import math
import random
import threading
import pygame

RATE = 22050
TAB_N = 2048
_SIN = [math.sin(2 * math.pi * i / TAB_N) for i in range(TAB_N)]
_TRI = [1 - 4 * abs(i / TAB_N - 0.5) for i in range(TAB_N)]
_SQR = [0.6 if i < TAB_N // 2 else -0.6 for i in range(TAB_N)]
_SAW = [(2 * i / TAB_N - 1) * 0.6 for i in range(TAB_N)]
TABLES = {'sine': _SIN, 'triangle': _TRI, 'square': _SQR, 'sawtooth': _SAW}


def mf(m):
    return 440 * 2 ** ((m - 69) / 12)


def add_tone(buf, start, f, d, typ='square', vol=0.2, a=0.005, slide=None):
    """Mix one note into float buffer `buf` starting at time `start` (seconds)."""
    tab = TABLES[typ]
    i0 = int(start * RATE)
    n = int(d * RATE)
    if i0 + n > len(buf):
        n = len(buf) - i0
    if n <= 0:
        return
    na = max(1, int(a * RATE))
    decay_n = max(1, n - na)
    k = (0.0001 / max(vol, 0.0002)) ** (1 / decay_n)
    ph = 0.0
    inc = f * TAB_N / RATE
    inc_k = (slide / f) ** (1 / n) if slide else 1.0
    env = 0.0
    mask = TAB_N - 1
    for j in range(n):
        if j < na:
            env = vol * (j + 1) / na
        else:
            env *= k
        buf[i0 + j] += tab[int(ph) & mask] * env
        ph += inc
        inc *= inc_k


def add_noise(buf, start, d, vol=0.2, filt='lowpass', freq=1000):
    i0 = int(start * RATE)
    n = min(int(d * RATE), len(buf) - i0)
    if n <= 0:
        return
    k = (0.0001 / vol) ** (1 / n)
    alpha = min(1.0, 2 * math.pi * freq / RATE)
    lp = 0.0
    lp2 = 0.0
    env = vol
    rnd = random.random
    for j in range(n):
        x = rnd() * 2 - 1
        lp += alpha * (x - lp)
        if filt == 'lowpass':
            y = lp
        elif filt == 'highpass':
            y = x - lp
        else:
            hp = x - lp
            lp2 += alpha * (hp - lp2)
            y = lp2 * 2
        buf[i0 + j] += y * env
        env *= k


OUT_RATE = 44100  # mixer runs 44.1kHz stereo (good for the song videos); synth stays 22.05kHz


def to_sound(buf, gain=1.0):
    mono = [int(max(-1.0, min(1.0, v * gain)) * 30000) for v in buf]
    out = array.array('h', bytes(8 * len(mono)))
    out[0::4] = array.array('h', mono)
    out[1::4] = array.array('h', mono)
    out[2::4] = array.array('h', mono)
    out[3::4] = array.array('h', mono)
    return pygame.mixer.Sound(buffer=out.tobytes())


def new_buf(sec):
    return array.array('f', bytes(4 * int(sec * RATE)))


# ---------------- music ----------------
TRACKS = {
    'title': dict(bpm=70, pad='sine', padVol=0.07, arp=[0, 2, 4, 6], arpVol=0.03, bars=[
        dict(c=[53, 57, 60, 64]), dict(c=[48, 52, 55, 59]), dict(c=[50, 53, 57, 60]), dict(c=[52, 55, 59, 62])]),
    'real': dict(bpm=66, pad='triangle', padVol=0.07, arp=[0, 3, 6], arpVol=0.035, bars=[
        dict(c=[57, 60, 64]), dict(c=[52, 55, 59]), dict(c=[53, 57, 60]), dict(c=[52, 55, 59])]),
    'night': dict(bpm=60, pad='sine', padVol=0.08, arp=[], lead='triangle', bars=[
        dict(c=[50, 53, 57], m=[69, None, None, None, 65, None, None, None]),
        dict(c=[46, 50, 53], m=[None, None, 70, None, None, None, 69, None]),
        dict(c=[43, 46, 50], m=[67, None, None, None, 62, None, None, None]),
        dict(c=[45, 49, 52], m=[None, None, 64, None, 61, None, None, None])]),
    'dream': dict(bpm=80, pad='triangle', padVol=0.05, arp=[0, 1, 2, 3, 4, 5, 6, 7], arpVol=0.03, lead='sine', bars=[
        dict(c=[53, 57, 60, 64], m=[72, None, 71, None, 69, None, None, None]),
        dict(c=[52, 55, 59, 62], m=[67, None, None, 64, None, None, None, None]),
        dict(c=[50, 53, 57, 60], m=[69, None, 67, None, 65, None, 64, None]),
        dict(c=[48, 52, 55, 59], m=[62, None, None, None, 64, None, None, None])]),
    'xmas': dict(bpm=96, pad='triangle', padVol=0.05, arp=[0, 2, 4, 6], arpVol=0.03, lead='square', leadVol=0.05, bars=[
        dict(c=[48, 52, 55], m=[76, None, 76, None, 79, None, 74, None]),
        dict(c=[45, 48, 52], m=[72, None, 74, None, 76, None, None, None]),
        dict(c=[41, 45, 48], m=[77, None, 76, None, 74, None, 72, None]),
        dict(c=[43, 47, 50], m=[74, None, None, None, None, None, None, None])]),
    'happy': dict(bpm=92, pad='triangle', padVol=0.05, arp=[0, 2, 3, 4, 6], arpVol=0.03, lead='triangle', bars=[
        dict(c=[48, 52, 55, 60], m=[67, None, 72, None, 71, None, 72, None]),
        dict(c=[43, 47, 50, 55], m=[74, None, None, 71, None, 67, None, None]),
        dict(c=[45, 48, 52, 57], m=[69, None, 72, None, 76, None, 74, None]),
        dict(c=[41, 45, 48, 53], m=[72, None, None, None, 69, None, None, None])]),
}
TRACK_ORDER = ['title', 'real', 'night', 'dream', 'xmas', 'happy']


def render_track(tr):
    sd = 60 / tr['bpm'] / 2
    bars = tr['bars']
    total = sd * 8 * len(bars)
    buf = new_buf(total + 0.01)
    for b, bar in enumerate(bars):
        t0 = b * sd * 8
        for n in bar['c']:
            add_tone(buf, t0, mf(n), sd * 8 * 0.98, tr['pad'], tr['padVol'], 0.35)
        add_tone(buf, t0, mf(bar['c'][0] - 12), sd * 6, 'sine', 0.12, 0.05)
        for s in range(8):
            t = t0 + s * sd
            if s in tr['arp']:
                n = bar['c'][tr['arp'].index(s) % len(bar['c'])] + 12
                add_tone(buf, t, mf(n), sd * 3, 'sine', tr.get('arpVol', 0.03))
            m = bar.get('m')
            if m and m[s] is not None:
                add_tone(buf, t, mf(m[s]), sd * 1.8, tr.get('lead', 'triangle'), tr.get('leadVol', 0.07), 0.02)
    # wrap the tail of the last bar into the start so the loop is seamless
    return to_sound(buf, 1.6)


NOTES = [72, 74, 76, 79]


class Audio:
    def __init__(self):
        self.ok = False
        self.muted = False
        self.master = 1.0  # 0..1, keys - and = (series rule, same as THE TICKET)
        self.sfx = {}
        self.tracks = {}
        self.want = None
        self.playing = None
        self.rain_on = False
        # Browser: Python runs on the page's main thread and a frame can take longer than 1024 samples
        # (23 ms), which leaves gaps in the sound you hear as crackling. 4096 samples (93 ms) covers
        # slow frames. pygame.init() has already opened the mixer, so close it and open it again.
        import web as WEB
        chunk = 4096 if WEB.IS_WEB else 1024
        try:
            if WEB.IS_WEB and pygame.mixer.get_init():
                pygame.mixer.quit()
            pygame.mixer.pre_init(OUT_RATE, -16, 2, chunk)
            pygame.mixer.init(OUT_RATE, -16, 2, chunk)
            pygame.mixer.set_num_channels(20)
            pygame.mixer.set_reserved(2)
            self.music_ch = pygame.mixer.Channel(0)
            self.rain_ch = pygame.mixer.Channel(1)
            self.ok = True
        except pygame.error:
            return
        if WEB.IS_WEB:  # browser: sounds were rendered ahead of time (tools/export_audio.py)
            self.sfx, self.rain_snd, self.tracks = WEB.load_sounds(pygame)
            return
        self._build_sfx()
        threading.Thread(target=self._build_tracks, daemon=True).start()

    def _mk(self, name, sec, fn, gain=1.0):
        b = new_buf(sec)
        fn(b)
        self.sfx.setdefault(name, []).append(to_sound(b, gain))

    def _build_sfx(self):
        mk = self._mk
        for f in (480, 510, 540):
            mk('blip', 0.05, lambda b, f=f: add_tone(b, 0, f, 0.035, 'square', 0.05))
        mk('click', 0.07, lambda b: add_tone(b, 0, 660, 0.05, 'square', 0.07))
        mk('move', 0.05, lambda b: add_tone(b, 0, 520, 0.03, 'square', 0.06))
        mk('confirm', 0.25, lambda b: (add_tone(b, 0, 523, 0.08, 'square', 0.08), add_tone(b, 0.08, 784, 0.14, 'square', 0.08)))
        mk('drain', 0.3, lambda b: add_tone(b, 0, 440, 0.28, 'triangle', 0.25, slide=210))
        mk('charge', 0.5, lambda b: (add_tone(b, 0, 330, 0.3, 'triangle', 0.25, slide=660), add_tone(b, 0.2, 660, 0.25, 'triangle', 0.15)))
        mk('tick', 0.05, lambda b: add_noise(b, 0, 0.03, 0.4, 'highpass', 3000))
        mk('switch', 0.08, lambda b: (add_noise(b, 0, 0.05, 0.5, 'highpass', 1500), add_tone(b, 0, 200, 0.04, 'square', 0.06)))

        def alarm(b):
            for i in range(8):
                add_tone(b, i * 0.13 + (0.3 if i > 3 else 0), 1040 if i % 2 else 880, 0.09, 'square', 0.1)
        mk('alarm', 1.5, alarm)
        mk('step', 0.05, lambda b: add_noise(b, 0, 0.04, 0.25, 'lowpass', 500))
        mk('heart', 0.5, lambda b: (add_tone(b, 0, 70, 0.18, 'sine', 0.9, slide=40), add_tone(b, 0.22, 62, 0.2, 'sine', 0.7, slide=38)))
        for i in range(3):
            mk('glitch', 0.3, lambda b, i=i: (add_noise(b, 0, 0.25, 0.3, 'bandpass', 900 + i * 600), add_tone(b, 0, 150 + i * 250, 0.12, 'sawtooth', 0.08)))
        mk('chime', 1.5, lambda b: (add_tone(b, 0, 1046, 1.4, 'sine', 0.18, 0.01), add_tone(b, 0.05, 1568, 1.1, 'sine', 0.07)))
        mk('success', 0.6, lambda b: [add_tone(b, i * 0.09, f, 0.25, 'triangle', 0.14) for i, f in enumerate((523, 659, 784, 1046))])
        mk('wrong', 0.25, lambda b: add_tone(b, 0, 160, 0.22, 'square', 0.08, slide=110))
        mk('swap', 0.12, lambda b: (add_tone(b, 0, 392, 0.05, 'square', 0.07), add_tone(b, 0.05, 523, 0.06, 'square', 0.07)))
        mk('thud', 0.3, lambda b: add_noise(b, 0, 0.25, 0.9, 'lowpass', 220))
        mk('door', 0.35, lambda b: (add_noise(b, 0, 0.3, 0.4, 'lowpass', 600), add_tone(b, 0, 110, 0.2, 'sine', 0.2)))
        mk('sparkle', 0.4, lambda b: [add_tone(b, i * 0.06, 1400 + random.random() * 900, 0.15, 'sine', 0.06) for i in range(4)])
        mk('pick', 0.15, lambda b: (add_tone(b, 0, 700, 0.06, 'triangle', 0.12), add_tone(b, 0.05, 940, 0.08, 'triangle', 0.09)))
        for n in NOTES:
            mk('note', 0.65, lambda b, n=n: (add_tone(b, 0, mf(n), 0.6, 'triangle', 0.18), add_tone(b, 0, mf(n + 12), 0.4, 'sine', 0.06)))
        mk('type', 0.03, lambda b: add_noise(b, 0, 0.02, 0.2, 'highpass', 2500))
        rb = new_buf(2.0)
        # steady rain: flat-envelope noise
        lp = 0.0
        for i in range(len(rb)):
            x = random.random() * 2 - 1
            lp += 0.35 * (x - lp)
            rb[i] = (x - lp) * 0.18
        self.rain_snd = to_sound(rb)

    def _build_tracks(self):
        for name in TRACK_ORDER:
            try:
                self.tracks[name] = render_track(TRACKS[name])
            except Exception:  # never let music break the game
                pass

    # --- public api ---
    def play(self, name, arg=None):
        if not self.ok or self.muted:
            return
        lst = self.sfx.get(name)
        if not lst:
            return
        s = lst[arg] if arg is not None and arg < len(lst) else random.choice(lst)
        s.set_volume(self.master)
        s.play()

    def music(self, name):
        if not self.ok:
            return
        if self.want == name and self.playing == name:
            return
        self.want = name

    def stop_music(self, abrupt=False):
        self.want = None
        if not self.ok:
            return
        if abrupt:
            self.music_ch.stop()
        else:
            self.music_ch.fadeout(1500)
        self.playing = None

    def rain(self, on):
        self.rain_on = on
        if not self.ok:
            return
        if on:
            if not self.rain_ch.get_busy():
                self.rain_ch.play(self.rain_snd, loops=-1, fade_ms=1500)
        else:
            self.rain_ch.fadeout(1200)

    def set_master(self, v):
        self.master = max(0.0, min(1.0, round(v, 2)))
        self.set_muted(self.muted)

    def set_muted(self, m):
        self.muted = m
        if not self.ok:
            return
        vol = 0 if m else self.master
        self.music_ch.set_volume(vol * 0.9)
        try:
            pygame.mixer.music.set_volume(vol)
        except pygame.error:
            pass
        self.rain_ch.set_volume(vol * 0.6)

    def update(self):
        """Start the wanted track once it has finished rendering."""
        if not self.ok:
            return
        if self.want and self.playing != self.want and self.want in self.tracks:
            self.music_ch.play(self.tracks[self.want], loops=-1, fade_ms=1500)
            self.music_ch.set_volume(0 if self.muted else 0.9 * self.master)
            self.playing = self.want
