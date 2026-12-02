"""Copy the pygbag build into docs/ (the published site) and adjust its page.

    python -m pygbag --build --app_name the-one --title "THE ONE" --package the-one.thcphm game
    python tools/finish_site.py

docs/music/ (the four song videos) is kept as it is.
"""
import os
import shutil

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BUILD = os.path.join(ROOT, "game", "build", "web")
DOCS = os.path.join(ROOT, "docs")

os.makedirs(DOCS, exist_ok=True)
for name in ("game.tar.gz", "game.apk"):
    shutil.copy2(os.path.join(BUILD, name), os.path.join(DOCS, name))
# The game's own icon (her lotus pocket watch, drawn by make_icon() in main.py) instead of pygbag's.
TOOLS = os.path.join(ROOT, "tools")
shutil.copy2(os.path.join(TOOLS, "icon-64.png"), os.path.join(DOCS, "favicon.png"))
# A new file name too: browsers keep an old favicon for a long time under the same name.
shutil.copy2(os.path.join(TOOLS, "icon-64.png"), os.path.join(DOCS, "the-one-icon.png"))
shutil.copy2(os.path.join(TOOLS, "icon-192.png"), os.path.join(DOCS, "icon-192.png"))

page = open(os.path.join(BUILD, "index.html"), encoding="utf-8").read()
style = """<style>
  /* Keep the game at 16:9 and as large as the window allows; pixel art stays sharp. */
  html, body { background: #0d0b10 !important; }
  canvas.emscripten#canvas {
    width: min(100vw, 177.78vh) !important;
    height: min(56.25vw, 100vh) !important;
    image-rendering: pixelated;
  }
</style>
"""
if "Keep the game at 16:9" not in page:
    page = page.replace("</head>", style + "</head>", 1)
page = page.replace('<html lang="en-us">', '<html lang="vi">', 1)
page = page.replace(
    '<link rel="icon" type="image/png" href="favicon.png" sizes="16x16">',
    '<link rel="icon" type="image/png" href="the-one-icon.png?v=2" sizes="64x64">\n'
    '    <link rel="apple-touch-icon" href="icon-192.png">',
    1,
)
# Browsers keep game.tar.gz in their cache: name each build by its content so an update reaches players.
import hashlib  # noqa: E402

with open(os.path.join(DOCS, "game.tar.gz"), "rb") as f:
    version = hashlib.md5(f.read()).hexdigest()[:10]
page = page.replace('platform.fopen("game.tar.gz", "rb")', 'platform.fopen("game.tar.gz?v=%s", "rb")' % version, 1)
open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8", newline="").write(page)
print("archive version", version)
open(os.path.join(DOCS, ".nojekyll"), "w").close()
print("docs ready:", sorted(os.listdir(DOCS)))
