"""Render the game's synthesized sound effects and music loops to OGG files for the web build.

The desktop game builds every sound in Python when it starts. In the browser that takes far too
long, so the web build loads these files instead.

    python tools/export_audio.py <path to ffmpeg>

Writes game/sounds/*.ogg and game/sounds/index.json.
"""
import json
import os
import subprocess
import sys
import wave

os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "..", "game")
sys.path.insert(0, GAME)

import pygame  # noqa: E402

pygame.init()
import audio  # noqa: E402

FFMPEG = sys.argv[1] if len(sys.argv) > 1 else "ffmpeg"
OUT = os.path.join(GAME, "sounds")
os.makedirs(OUT, exist_ok=True)

pygame.mixer.init(audio.OUT_RATE, -16, 2, 1024)
freq, size, channels = pygame.mixer.get_init()


def export(sound, name, quality):
    wav = os.path.join(OUT, name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(abs(size) // 8)
        w.setframerate(freq)
        w.writeframes(sound.get_raw())
    ogg = os.path.join(OUT, name + ".ogg")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", str(quality), ogg], check=True)
    os.remove(wav)
    return name + ".ogg"


player = audio.Audio.__new__(audio.Audio)
player.sfx = {}
player._build_sfx()

index = {"sfx": {}, "tracks": {}, "rain": None}
for name, variants in player.sfx.items():
    index["sfx"][name] = [export(s, "sfx_%s_%d" % (name, i), 4) for i, s in enumerate(variants)]
index["rain"] = export(player.rain_snd, "rain", 3)
for name in audio.TRACK_ORDER:
    index["tracks"][name] = export(audio.render_track(audio.TRACKS[name]), "track_" + name, 4)
    print("track", name)

with open(os.path.join(OUT, "index.json"), "w", encoding="utf-8") as f:
    json.dump(index, f, indent=1)
total = sum(os.path.getsize(os.path.join(OUT, n)) for n in os.listdir(OUT))
print("done", len(os.listdir(OUT)), "files", round(total / 1024), "KB")
