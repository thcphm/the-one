"""Browser build (pygbag): storage, pre-rendered sounds and the song video player.

On the desktop IS_WEB is False and nothing here is used.
"""
import json
import os
import sys

IS_WEB = sys.platform == "emscripten"
PREFIX = "the-one:"
HERE = os.path.dirname(os.path.abspath(__file__))


def window():
    import platform

    return platform.window


# ---------------- saves: files in the virtual disk, mirrored to localStorage ----------------
def restore_files(folder, names):
    """Copy saved files from localStorage into `folder` (the browser forgets its virtual disk)."""
    os.makedirs(folder, exist_ok=True)
    for name in names:
        try:
            text = window().localStorage.getItem(PREFIX + name)
        except Exception:
            text = None
        if text:
            with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
                f.write(str(text))


def keep_file(path):
    """After the game writes a save file, keep a copy in localStorage."""
    if not IS_WEB:
        return
    try:
        with open(path, encoding="utf-8") as f:
            window().localStorage.setItem(PREFIX + os.path.basename(path), f.read())
    except Exception:
        pass


# ---------------- sounds rendered ahead of time (tools/export_audio.py) ----------------
def load_sounds(pygame):
    """Returns (sfx dict of lists, rain sound, tracks dict) from game/sounds/."""
    folder = os.path.join(HERE, "sounds")
    with open(os.path.join(folder, "index.json"), encoding="utf-8") as f:
        index = json.load(f)
    load = lambda name: pygame.mixer.Sound(os.path.join(folder, name))  # noqa: E731
    sfx = {key: [load(n) for n in names] for key, names in index["sfx"].items()}
    tracks = {key: load(n) for key, n in index["tracks"].items()}
    return sfx, load(index["rain"]), tracks


# ---------------- song videos: an HTML <video> laid over the game canvas ----------------
BAR = 34 / 360  # the game's own title and progress bar stays visible under the video


class VideoStream:
    """Same interface as video.VideoStream on the desktop.
    state: 'loading' -> 'playing' / 'paused' -> 'ended'; or 'error'."""

    def __init__(self, url, volume=1.0):
        self.state = "loading"
        self.error = ""
        self.frame = None
        self.t = 0.0
        self.duration = 0.0
        doc = window().document
        el = doc.createElement("video")
        el.setAttribute("playsinline", "")
        el.setAttribute("preload", "auto")
        el.style.cssText = (
            "position:fixed;z-index:20;background:#000;object-fit:contain;pointer-events:none;left:0;top:0;width:0;height:0"
        )
        el.src = url
        el.volume = max(0.0, min(1.0, volume))
        doc.body.appendChild(el)
        self.el = el
        self.place()
        try:
            el.play()
        except Exception:
            pass

    def place(self):
        """Cover the canvas, leaving the bottom bar of the game visible."""
        try:
            canvas = window().document.getElementById("canvas")
            r = canvas.getBoundingClientRect()
            s = self.el.style
            s.left = "%dpx" % r.left
            s.top = "%dpx" % r.top
            s.width = "%dpx" % r.width
            s.height = "%dpx" % (r.height * (1 - BAR))
        except Exception:
            pass

    def update(self, dt):
        el = self.el
        self.place()
        if el.error:
            self.state = "error"
            self.error = "video"
            return
        try:
            d = float(el.duration)
            if d == d and d not in (float("inf"),):
                self.duration = d
            self.t = float(el.currentTime)
        except Exception:
            pass
        if el.ended:
            self.state = "ended"
        elif self.state == "loading" and int(el.readyState) >= 2:
            self.state = "playing"

    def toggle_pause(self):
        if self.state == "playing":
            self.el.pause()
            self.state = "paused"
        elif self.state == "paused":
            self.el.play()
            self.state = "playing"

    def close(self):
        try:
            self.el.pause()
            self.el.remove()
        except Exception:
            pass


def log(*parts):
    """Print to the browser console (and to stdout on the desktop)."""
    text = " ".join(str(p) for p in parts)
    if IS_WEB:
        try:
            window().console.log(text)
            return
        except Exception:
            pass
    print(text)
