"""Video playback for the in-game MP3 player.

ffmpeg decodes the video into raw RGB frames (background thread) and the
soundtrack into a temporary WAV that pygame.mixer.music plays. Frames are
shown in sync with the music clock. If ffmpeg is missing, the video opens
in the system's default player instead.
"""
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import pygame

from engine import app_dir

VW, VH, FPS = 640, 360, 24
NO_WINDOW = 0x08000000 if sys.platform == 'win32' else 0  # CREATE_NO_WINDOW


def music_dir():
    """music/ next to the exe (or next to main.py when running from source)."""
    return os.path.join(app_dir(), 'music')


def find_ffmpeg():
    for p in (os.path.join(music_dir(), 'ffmpeg.exe'), os.path.join(app_dir(), 'ffmpeg.exe')):
        if os.path.exists(p):
            return p
    try:
        import imageio_ffmpeg
        p = imageio_ffmpeg.get_ffmpeg_exe()
        if p and os.path.exists(p):
            return p
    except Exception:
        pass
    return shutil.which('ffmpeg')


def open_external(path):
    try:
        os.startfile(path)  # Windows default player
        return True
    except (AttributeError, OSError):
        return False


class VideoStream:
    """state: 'loading' -> 'playing' / 'paused' -> 'ended'; or 'error'."""

    def __init__(self, path):
        self.path = path
        self.state = 'loading'
        self.error = ''
        self.frame = None
        self.idx = -1
        self.t = 0.0
        self.duration = 0.0
        self.frames = queue.Queue(maxsize=48)
        self.vproc = None
        self.wav = None
        self.eof = False
        self.alive = True
        self.ff = find_ffmpeg()
        if not self.ff:
            self.state = 'error'
            self.error = 'ffmpeg'
            return
        threading.Thread(target=self._prepare, daemon=True).start()

    def _prepare(self):
        try:
            fd, self.wav = tempfile.mkstemp(prefix='theone_', suffix='.wav')
            os.close(fd)
            subprocess.run([self.ff, '-y', '-v', 'error', '-i', self.path, '-vn', '-ac', '2', '-ar', '44100', self.wav],
                           check=True, creationflags=NO_WINDOW, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if not self.alive:
                os.remove(self.wav)
                return
            vf = ('scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,fps=%d'
                  % (VW, VH, VW, VH, FPS))
            self.vproc = subprocess.Popen([self.ff, '-v', 'error', '-i', self.path, '-an', '-vf', vf,
                                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                                          creationflags=NO_WINDOW, bufsize=VW * VH * 3 * 4)
            threading.Thread(target=self._reader, daemon=True).start()
            self.state = 'ready'
        except Exception as e:  # decoding failed
            self.error = str(e)
            self.state = 'error'

    def _reader(self):
        size = VW * VH * 3
        out = self.vproc.stdout
        while self.alive:
            buf = b''
            while len(buf) < size:
                chunk = out.read(size - len(buf))
                if not chunk:
                    break
                buf += chunk
            if len(buf) < size:
                break
            while self.alive:
                try:
                    self.frames.put(buf, timeout=0.2)
                    break
                except queue.Full:
                    continue
        self.eof = True

    def update(self, dt):
        if self.state == 'ready':
            try:
                pygame.mixer.music.load(self.wav)
                pygame.mixer.music.play()
                self.duration = max(0, os.path.getsize(self.wav) - 44) / (44100 * 4)
            except pygame.error as e:
                self.error = str(e)
                self.state = 'error'
                return
            self.state = 'playing'
            self.t = 0.0
        if self.state != 'playing':
            return
        self.t += dt
        target = int(self.t * FPS)
        buf = None
        while self.idx < target:
            try:
                buf = self.frames.get_nowait()
            except queue.Empty:
                break
            self.idx += 1
        if buf is not None:
            self.frame = pygame.image.frombuffer(buf, (VW, VH), 'RGB').copy()
        if self.eof and self.frames.empty() and not pygame.mixer.music.get_busy():
            self.state = 'ended'

    def toggle_pause(self):
        if self.state == 'playing':
            pygame.mixer.music.pause()
            self.state = 'paused'
        elif self.state == 'paused':
            pygame.mixer.music.unpause()
            self.state = 'playing'

    def close(self):
        self.alive = False
        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
        except pygame.error:
            pass
        if self.vproc:
            try:
                self.vproc.kill()
            except OSError:
                pass
        if self.wav:
            try:
                os.remove(self.wav)
            except OSError:
                pass
