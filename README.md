# Rừng phong hương · Ào ào lá đỏ · rungphonghuong.com

Trang thông tin du lịch rừng phong hương hồ Rào Quán (Khe Sanh, Quảng Trị), khung nội dung theo ubo.vn: sa bàn 3D, tin tức báo chí tự quét, trải nghiệm, hành trình, điểm đến (số điện thoại, Google Maps), dịch vụ và giá, an toàn, hỏi đáp, liên hệ.

| Đường dẫn | Nội dung |
|---|---|
| `index.html` | Trang chủ, một file tĩnh (GitHub Pages). Dựng bằng `python3 tools/build_site.py` |
| `sa-ban/index.html` | Sa bàn 3D, nhúng ở trang chủ bằng iframe; chạy riêng tại `/sa-ban/`. Dựng bằng `python3 tools/build.py` |
| `data/press.json` | Danh sách bài báo, tự cập nhật 6 giờ/lần bởi `.github/workflows/press.yml` + `tools/press_scan.py` |
| `tools/site-template.html` | Giao diện và nội dung trang chủ; dữ liệu điểm đến, giá, lịch trình ở `tools/data/site.json` |
| `tools/sa-ban-template.html` | Giao diện và logic sa bàn; dữ liệu ở `tools/data/` |
| `brand/` | Logo Tháp phong |

Sửa giá: `PRICE` trong `tools/data/site.json` (và hằng `PRICE` trong sa bàn). Sửa tình trạng lá: `STATUS`.
Dữ liệu: SRTM (AWS Terrain Tiles); © OpenStreetMap contributors (ODbL). Chữ: SVN Branding. Thư viện: three.js, d3-contour (CDN jsdelivr).

## Trang con và quy trình dựng
- `python3 tools/build_site.py` dựng `index.html`; `python3 tools/build_pages.py` dựng `tin-tuc/`, `gioi-thieu/`, `en/`, `feed.xml`, `sitemap.xml`.
- `data/status.json`: tình trạng lá (sửa tay mỗi tuần: date, pct, short, text, source). Quá 14 ngày trang tự cảnh báo số liệu cũ.
- `tools/press_scan.py` (workflow `press.yml`, 6 giờ/lần): quét báo, tải ảnh bìa thu nhỏ vào `assets/press/`, rồi dựng lại các trang.
