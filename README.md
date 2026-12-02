# THE ONE: A Usual Day (bản web)

Game pixel kể chuyện 5 phần của Thuc Pham Studio, thuộc series Nostalgia, chơi ngay trên trình duyệt.

Chơi: https://thcphm.github.io/the-one/

Một ngày bình thường, "pin" cơ thể còn 40%. Một người lạ trao món đồ ước được, và một giấc mơ
ghép lại tấm ảnh lớp 9/1 qua những minigame nhỏ.

## Điều khiển

| Phím | Tác dụng |
|---|---|
| ← → hoặc A D | đi |
| Space, Enter, E hoặc chuột trái | tương tác, qua thoại, chọn |
| ↑ ↓ | chọn trong menu và minigame |
| 0–9 | gõ số ở hộp khoá |
| Esc | menu tạm dừng, quay lại |
| - / = | giảm, tăng âm lượng |
| L | đổi English / Tiếng Việt |
| M | tắt, bật âm thanh |
| F11 | toàn màn hình |

Game tự lưu ở đầu mỗi chương, trong bộ nhớ của trình duyệt.

## Cấu trúc

- `game/`: mã Python + pygame của bản web. Bản này lấy từ bản Windows, thay đổi ghi trong `tools/web.patch`:
  vòng lặp chạy kiểu `async`, âm thanh nạp từ file dựng sẵn, video bài hát phát bằng trình duyệt,
  lưu game vào `localStorage`, chân dung cô gái vẽ bằng code.
- `game/sounds/`: hiệu ứng và nhạc nền dựng sẵn (`tools/export_audio.py`).
- `docs/`: trang được đăng lên GitHub Pages, gồm bản build và 4 video bài hát trong `docs/music/`.

## Build

```
pip install pygbag pygame-ce
python tools/export_audio.py <đường dẫn ffmpeg>
python -m pygbag --build --app_name the-one --title "THE ONE" --package the-one.thcphm game
python tools/finish_site.py
```

Thử ở máy: chạy `python -m http.server` trong `docs/` rồi mở http://localhost:8000.
Thêm `#part=4` vào địa chỉ để vào thẳng một phần, `#mp3` để mở máy nghe nhạc.
