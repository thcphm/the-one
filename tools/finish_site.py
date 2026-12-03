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

# Lock screen: the game archive is not downloaded until the right code is entered.
# The page keeps only a SHA-256 hash of the code. This only keeps casual visitors out: the files stay
# public on GitHub Pages, and a short numeric code can be guessed from its hash.
CODE = "012345"
code_hash = hashlib.sha256(CODE.encode()).hexdigest()
wait = """async def custom_site():
    import embed
    while not platform.window.theOneUnlocked:
        await asyncio.sleep(.1)
"""
if "theOneUnlocked" not in page:
    page = page.replace("async def custom_site():\n    import embed\n", wait, 1)
lock = """<style>
  #lock { position: fixed; inset: 0; z-index: 2147483647;display: flex; align-items: center; justify-content: center;
          background: #0d0b10; color: #efe6d8; font: 16px/1.5 system-ui, "Segoe UI", Roboto, sans-serif; }
  #lock form { width: min(320px, calc(100vw - 32px)); text-align: center; }
  #lock img { width: 64px; height: 64px; image-rendering: pixelated; }
  #lock h1 { margin: 12px 0 4px; font-size: 24px; font-weight: 600; }
  #lock p { margin: 0 0 20px; color: #b9ad9c; }
  #lock input { box-sizing: border-box; width: 100%%; padding: 10px 12px; font-size: 20px; text-align: center;
                letter-spacing: 4px; color: #efe6d8; background: #1b1720; border: 1px solid #4a4150; border-radius: 6px; }
  #lock input:focus { outline: 2px solid #d9a441; outline-offset: 1px; }
  #lock button { margin-top: 12px; width: 100%%; padding: 10px; font-size: 16px; font-weight: 600; cursor: pointer;
                 color: #1b1408; background: #d9a441; border: 0; border-radius: 4px; }
  #lock .err { min-height: 24px; margin: 10px 0 0; color: #f08a7a; }
</style>
<div id="lock">
  <form autocomplete="off">
    <img src="the-one-icon.png?v=2" alt="">
    <h1>THE ONE</h1>
    <p>Game đang khoá. Nhập mã để chơi.</p>
    <label for="lock-code" hidden>Mã mở khoá</label>
    <input id="lock-code" type="password" inputmode="numeric" maxlength="20" required autofocus>
    <button type="submit">Mở khoá</button>
    <p class="err" role="alert"></p>
  </form>
</div>
<script>
(function () {
  var HASH = "%s", KEY = "the-one:unlocked";
  var lock = document.getElementById("lock");
  window.theOneUnlocked = false;
  function open() { window.theOneUnlocked = true; lock.remove(); }
  try { if (localStorage.getItem(KEY) === HASH) { open(); return; } } catch (e) {}
  lock.querySelector("form").addEventListener("submit", async function (ev) {
    ev.preventDefault();
    var input = document.getElementById("lock-code");
    var data = new TextEncoder().encode(input.value.trim());
    var buf = await crypto.subtle.digest("SHA-256", data);
    var hex = Array.from(new Uint8Array(buf), function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    if (hex === HASH) {
      try { localStorage.setItem(KEY, HASH); } catch (e) {}
      open();
    } else {
      lock.querySelector(".err").textContent = "Sai mã, thử lại.";
      input.select();
    }
  });
})();
</script>
""" % code_hash
if 'id="lock"' not in page:
    page = page.replace("<body>\n", "<body>\n" + lock, 1)
open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8", newline="").write(page)
print("archive version", version)
open(os.path.join(DOCS, ".nojekyll"), "w").close()
print("docs ready:", sorted(os.listdir(DOCS)))
