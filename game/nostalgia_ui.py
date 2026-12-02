"""NOSTALGIA series UI kit: palette, panels, dialogue box, choice list, captions.

Master copy: GAME/Nostalgia/shared/nostalgia_ui.py (see SERIES.md, section "Giao diện").
Edit it there, then run Nostalgia/sync_shared.bat.

Every size is given in UI units `u`:
- u = 1 on a 640x360 UI surface (THE ONE draws its UI there, the window doubles it)
- u = 2 on a 1280x720 surface (THE TICKET draws its UI on the window itself)
One art pixel (320x180 canvas) is always 2u, so borders and text pixels line up with the art.
"""
import os
import shutil

import pygame

import nostalgia_font as FONT


def data_dir(game, legacy=(), files=()):
    """Series save folder: %APPDATA%/Nostalgia/<game>. On first run, copies `files` over from
    the old folders in `legacy` so players keep their progress."""
    base = os.environ.get('APPDATA') or os.path.expanduser('~')
    d = os.path.join(base, 'Nostalgia', game)
    try:
        os.makedirs(d, exist_ok=True)
        for name in files:
            new = os.path.join(d, name)
            if os.path.exists(new):
                continue
            for old_dir in legacy:
                old = os.path.join(old_dir, name)
                if os.path.exists(old):
                    shutil.copy2(old, new)
                    break
    except OSError:
        pass
    return d


def hexc(c):
    if isinstance(c, tuple):
        return c if len(c) == 4 else (c[0], c[1], c[2], 255)
    n = int(c[1:], 16)
    return (n >> 16 & 255, n >> 8 & 255, n & 255, 255)


# ---------------- palette ----------------
# Lấy từ ánh đèn sợi đốt và giấy ảnh cũ: nền mực tím than, viền giấy ngà, điểm nhấn vàng đèn.
PAL = dict(
    ink=hexc('#1e1b29'),        # nền khung thoại, bảng
    ink2=hexc('#2e2a3b'),       # dòng đang chọn
    inner=hexc('#463e52'),      # đường viền trong
    shadow=hexc('#120f19'),     # bóng 1 px dưới bảng
    paper=hexc('#ecdfc2'),      # viền khung, thẻ tên
    paper_edge=hexc('#a88a62'),
    text=hexc('#f4eee0'),
    thought=hexc('#bcc6e6'),    # lời nghĩ trong đầu
    thought_edge=hexc('#94a3cf'),
    gold=hexc('#f0c46c'),       # lựa chọn, điểm nhấn
    dim=hexc('#9b95a8'),
    red=hexc('#e57a64'),
    green=hexc('#93c47d'),
    name_ink=hexc('#2a2230'),
)
OUTLINE = (26, 30, 44)  # viền 1 px quanh mọi nhân vật


def panel(s, x, y, w, h, u, border=None, fill=None, alpha=None):
    """Bảng chuẩn: nền mực, viền giấy 1 art px, viền trong mảnh, bóng dưới."""
    x, y, w, h = int(round(x)), int(round(y)), int(round(w)), int(round(h))
    b = 2 * u
    fill = fill or PAL['ink']
    if alpha is not None:
        layer = pygame.Surface((w, h), pygame.SRCALPHA)
        layer.fill((fill[0], fill[1], fill[2], alpha))
        s.blit(layer, (x, y))
    else:
        s.fill(fill, (x, y, w, h))
    s.fill(PAL['shadow'], (x + b, y + h, w - b, b))
    col = border or PAL['paper']
    for r in ((x, y, w, b), (x, y + h - b, w, b), (x, y, b, h), (x + w - b, y, b, h)):
        s.fill(col, r)
    if w > 12 * u and h > 12 * u:
        i = 3 * u
        for r in ((x + i, y + i, w - 2 * i, u), (x + i, y + h - i - u, w - 2 * i, u),
                  (x + i, y + i, u, h - 2 * i), (x + w - i - u, y + i, u, h - 2 * i)):
            s.fill(PAL['inner'], r)


def chip(s, x, y, w, h, u):
    """Bảng nhỏ không viền trong (nút hệ thống, nhãn vật thể)."""
    x, y, w, h = int(round(x)), int(round(y)), int(round(w)), int(round(h))
    b = u
    s.fill(PAL['ink'], (x, y, w, h))
    s.fill(PAL['shadow'], (x + b, y + h, w - b, b))
    for r in ((x, y, w, b), (x, y + h - b, w, b), (x, y, b, h), (x + w - b, y, b, h)):
        s.fill(PAL['paper'], r)


def name_tag(s, x, y, name, u):
    """Thẻ tên giấy ngà, chữ mực, nằm đè lên mép trên khung thoại."""
    sc = 2 * u
    w = FONT.width(name, sc) + 20 * u
    h = 24 * u
    s.fill(PAL['paper_edge'], (x, y, w, h))
    s.fill(PAL['paper'], (x + u, y + u, w - 2 * u, h - 2 * u))
    FONT.draw(s, name, x + 10 * u, y + 8 * u, PAL['name_ink'], sc)
    return w


def down_arrow(s, x, y, u, col):
    s.fill(col, (x, y, 5 * u, u))
    s.fill(col, (x + u, y + u, 3 * u, u))
    s.fill(col, (x + 2 * u, y + 2 * u, u, u))


def dialog_layout(text, u, sw):
    sc = 2 * u
    bx, bw = 28 * u, sw - 56 * u
    lines = FONT.wrap(text, bw - 44 * u, sc)
    bh = max(2, len(lines)) * 24 * u + 26 * u
    return bx, bw, bh, lines


def dialog_box(s, u, text, name=None, shown=None, done=True, t=0.0, thought=False, pos='bottom'):
    """Khung thoại chuẩn của series. `shown` = số ký tự đã hiện (chữ chạy). Trả về y mép trên."""
    sw, sh = s.get_size()
    sc = 2 * u
    bx, bw, bh, lines = dialog_layout(text, u, sw)
    by = 30 * u if pos == 'top' else sh - bh - 14 * u
    panel(s, bx, by, bw, bh, u, border=PAL['thought_edge'] if thought else None)
    if name:
        name_tag(s, bx + 16 * u, by - 14 * u, name, u)
    col = PAL['thought'] if thought else PAL['text']
    left = FONT.length(text) + 9999 if shown is None else int(shown)
    ty = by + (18 if name else 16) * u
    for i, ln in enumerate(lines):
        if left <= 0:
            break
        FONT.draw(s, ln, bx + 22 * u, ty + i * 24 * u, col, sc, left)
        left -= FONT.length(ln) + 1
    if done and int(t * 2.5) % 2 == 0:
        down_arrow(s, bx + bw - 18 * u, by + bh - 10 * u, u, PAL['gold'])
    return by


def choice_list(s, u, labels, sel, right, bottom, disabled=()):
    """Danh sách lựa chọn dọc, canh phải, đáy tại `bottom`. Trả về các Rect để bắt chuột."""
    sc = 2 * u
    mw = max(FONT.width(l, sc) for l in labels) + 60 * u
    mh = len(labels) * 28 * u + 20 * u
    mx, my = right - mw, bottom - mh
    panel(s, mx, my, mw, mh, u)
    rects = []
    for i, l in enumerate(labels):
        y = my + 14 * u + i * 28 * u
        rects.append(pygame.Rect(mx, y - 4 * u, mw, 28 * u))
        on = i == sel
        off = i in disabled
        if on:
            s.fill(PAL['ink2'], (mx + 6 * u, y - 4 * u, mw - 12 * u, 24 * u))
            FONT.draw(s, '▶', mx + 14 * u, y + 4 * u, PAL['gold'], sc)
        col = PAL['dim'] if off else (PAL['gold'] if on else PAL['text'])
        FONT.draw(s, l, mx + 34 * u, y + 4 * u, col, sc)
    return rects


def caption(s, u, big, small=None, alpha=255, light=False):
    """Thẻ chương / thẻ kết: dòng nhỏ phía trên (Chương 2), dòng lớn ở giữa."""
    sw, sh = s.get_size()
    layer = pygame.Surface((sw, sh), pygame.SRCALPHA)
    col = hexc('#2b2a33') if light else PAL['text']
    sub = hexc('#6d6a78') if light else PAL['dim']
    sc = 4 * u if FONT.width(big, 4 * u) <= sw - 40 * u else 3 * u
    lines = FONT.wrap(big, sw - 60 * u, sc)
    mid = sh / 2 - 6 * u
    lh = 14 * sc // 1
    top = mid - (len(lines) - 1) / 2 * lh
    if small:
        FONT.draw(layer, small, (sw - FONT.width(small, 2 * u)) / 2, top - 30 * u, sub, 2 * u)
    for i, ln in enumerate(lines):
        FONT.draw(layer, ln, (sw - FONT.width(ln, sc)) / 2, top + i * lh, col, sc)
    layer.set_alpha(int(alpha))
    s.blit(layer, (0, 0))


def title_block(s, u, title, subtitle, series, y):
    """Tên game lớn có bóng, dòng phụ (có thể bỏ), tên series. Không ghi số tập."""
    sw = s.get_width()
    sc = 5 * u
    tx = (sw - FONT.width(title, sc)) / 2
    FONT.draw(s, title, tx + 2 * u, y + 2 * u, PAL['shadow'], sc)
    FONT.draw(s, title, tx, y, PAL['text'], sc)
    sy = y + 50 * u
    # every line gets a 1 art px ink shadow so it reads on light skies too
    if subtitle:
        sx = (sw - FONT.width(subtitle, 2 * u)) / 2
        FONT.draw(s, subtitle, sx + u, sy + u, PAL['shadow'], 2 * u)
        FONT.draw(s, subtitle, sx, sy, PAL['gold'], 2 * u)
        ey = sy + 22 * u
    else:  # no subtitle: the series line sits right under the title
        ey = sy
    ex = (sw - FONT.width(series, u)) / 2
    FONT.draw(s, series, ex + u, ey + u, PAL['shadow'], u)
    FONT.draw(s, series, ex, ey, PAL['text'], u)


def hint_bar(s, u, text, y=None, scale=None):
    """Dòng hướng dẫn phím ở đáy màn hình. Tự xuống dòng nếu dài. `scale` mặc định = u."""
    sw, sh = s.get_size()
    sc = scale or u
    lines = FONT.wrap(text, sw - 60 * u, sc)
    lh = 12 * sc
    w = max(FONT.width(l, sc) for l in lines) + 20 * u
    h = len(lines) * lh + 8 * u
    x = (sw - w) / 2
    y = sh - h - 6 * u if y is None else y
    chip(s, x, y, w, h, u)
    for i, l in enumerate(lines):
        FONT.draw(s, l, (sw - FONT.width(l, sc)) / 2, y + 4 * u + 3 * sc // 2 + i * lh, PAL['text'], sc)
