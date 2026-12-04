#!/usr/bin/env python3
"""Dựng trang chủ rungphonghuong.com (khung nội dung theo ubo.vn, nhận diện Tháp phong).
Chạy: python3 tools/build_site.py  ->  index.html
Dữ liệu: tools/data/site.json (trích từ sa bàn), data/press.json (báo chí, tự quét)."""
import json, os, html, re
T = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(T)
D = json.load(open(f'{T}/data/site.json', encoding='utf-8'))
PRESS = json.load(open(f'{ROOT}/data/press.json', encoding='utf-8'))
fonts = open(f'{T}/data/fonts.css', encoding='utf-8').read()
tpl = open(f'{T}/site-template.html', encoding='utf-8').read()
icon = open(f'{ROOT}/brand/icon-moi.svg', encoding='utf-8').read()
icon = re.sub(r'width="\d+" height="\d+"', '', icon, 1).replace('<svg ', '<svg aria-hidden="true" ', 1)
# bản biểu tượng cho nền tối: nét kem
icon_light = icon
e = html.escape
POI = {p['id']: p for p in D['POIS']}
CAT = D['CAT']; STATUS = D['STATUS']
import datetime as _dt
STATUS = dict(STATUS, **json.load(open(f'{ROOT}/data/status.json', encoding='utf-8')))

def gm(p): return f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lon']}"
def dirs(p): return f"https://www.google.com/maps/dir/?api=1&destination={p['lat']},{p['lon']}&travelmode=driving"

XM = {'phong': 'https://xanhmap.vn/dia-diem/rung-phong-huong', 'santan': 'https://xanhmap.vn/dia-diem/san-may-dien-gio'}
# ---- Điểm đến ----

ADDR = {'phong': 'Ven lòng hồ Rào Quán, xã Hướng Phùng, Quảng Trị', 'ben': 'Km 13 đường Hồ Chí Minh nhánh Tây, xã Hướng Phùng, Quảng Trị',
 'ho': 'Hồ Rào Quán, xã Hướng Phùng, Quảng Trị', 'caycodon': 'Mép hồ phía nam, sát đường Hồ Chí Minh nhánh Tây, Quảng Trị',
 'dap': 'Đầu nam lòng hồ Rào Quán, Quảng Trị', 'cuvo': 'Đỉnh Cu Vơ (đồi 881 Nam), Quảng Trị', 'santan': 'Đồi điện gió phía nam hồ Rào Quán, Quảng Trị',
 'diengio': 'Cụm điện gió Hướng Tân, Quảng Trị', 'tacon': 'Di tích sân bay Tà Cơn, Quảng Trị', 'tuongdai': 'Trung tâm thị trấn Khe Sanh, nơi QL9 gặp đường Hồ Chí Minh nhánh Tây',
 'baothap': 'Đường Hùng Vương, Khe Sanh, Quảng Trị', 'langvay': 'QL9, giữa Khe Sanh và Lao Bảo, Quảng Trị', 'laobao': 'Gần cửa khẩu Lao Bảo, Quảng Trị',
 'cuakhau': 'QL9, Lao Bảo, Quảng Trị', 'khesanh': 'Chợ Khe Sanh, đường Hùng Vương, Quảng Trị', 'huongphung': 'Trung tâm xã Hướng Phùng, đường Hồ Chí Minh nhánh Tây, Quảng Trị',
 'chenhvenh': 'Bản Chênh Vênh, xã Hướng Phùng, Quảng Trị', 'thaccv': 'Bản Chênh Vênh, xã Hướng Phùng, Quảng Trị', 'tapuong': 'Bản Tà Puồng, xã Hướng Lập, Quảng Trị', 'dongtapuong': 'Bản Tà Puồng, xã Hướng Lập, Quảng Trị', 'trosie': 'Km 2 đường Hồ Chí Minh, Quảng Trị'}
PH = {'phong': ('dong-nuoc-la-do-s.jpg', '50% 50%', 'Rừng phong ngập nước ở hồ Rào Quán'), 'ben': ('thuyen-rung-phong-s.jpg', '50% 55%', 'Thuyền chở khách ra rừng phong'),
 'ho': ('toan-canh-ho-s.jpg', '50% 50%', 'Toàn cảnh hồ Rào Quán')}
GLYPH = {'phong': '🍁', 'water': '⛵', 'cloud': '☁', 'nature': '⛰', 'history': '★', 'stay': '⌂', 'food': '☕', 'hub': '◉'}
def addr(p): return p.get('addr') or ADDR.get(p['id']) or p.get('short','') + ', Quảng Trị'
ORDER = ['phong', 'water', 'cloud', 'nature', 'history', 'stay', 'food', 'hub']
cats = [c for c in ORDER if any(p['cat'] == c for p in D['POIS'])]
chips = '<button type="button" class="on" data-c="all">Tất cả</button>' + ''.join(
    f'<button type="button" data-c="{c}"><i style="background:{CAT[c]["color"]}"></i>{e(CAT[c]["label"])}</button>' for c in cats)
cards = []
for c in cats:
    for p in D['POIS']:
        if p['cat'] != c: continue
        tel = f'<a class="b ghost" href="{XM[p["id"]]}" target="_blank" rel="noopener">Xanh Map</a>' if p['id'] in XM else ''
        meta = ' · '.join(x for x in [addr(p), p.get('rating')] if x)
        warn = ''
        if p.get('warn'):
            warn = '<ul class="warn">' + ''.join(f'<li>{e(w)}</li>' for w in p['warn'][:2]) + '</ul>'
        ph = PH.get(p['id'])
        if ph:
            media = f'<div class="pm"><img src="assets/photos/{ph[0]}" alt="{e(ph[2])}" loading="lazy" style="object-position:{ph[1]}"></div>'
        else:
            media = f'<div class="pm g" style="--c:{CAT[c]["color"]}"><span>{GLYPH.get(c,"•")}</span><em>{p["lat"]:.4f}, {p["lon"]:.4f}</em></div>'
        cards.append(f'''<article class="poi" data-c="{c}">{media}<div class="tag"><i style="background:{CAT[c]["color"]}"></i>{e(CAT[c]["label"])}</div>
<h3>{e(p['name'])}</h3>{f'<small>{e(meta)}</small>' if meta else ''}<p>{e(p.get('desc',''))}</p>{warn}
<div class="acts">{tel}<a class="b" href="{gm(p)}" target="_blank" rel="noopener">Google Maps</a><a class="b ghost" href="{dirs(p)}" target="_blank" rel="noopener">Chỉ đường</a></div></article>''')
poi_html = '\n'.join(cards)

# ---- Lịch trình ----
itin_tabs, itin_panels = [], []
for k, it in enumerate(D['ITINS']):
    itin_tabs.append(f'<button type="button" role="tab" class="{"on" if k==0 else ""}" data-k="{k}" aria-selected="{"true" if k==0 else "false"}">{e(it["name"])}</button>')
    rows = []
    for s in it['steps']:
        if len(s) == 1:
            rows.append(f'<li class="day">{e(s[0])}</li>'); continue
        p = POI.get(s[1])
        link = f' <a href="{gm(p)}" target="_blank" rel="noopener">{e(p["short"])} ↗</a> <a href="{dirs(p)}" target="_blank" rel="noopener">Chỉ đường ↗</a>' if p else ''
        rows.append(f'<li><time>{e(s[0])}</time><div><b>{e(s[2])}</b>{link}</div></li>')
    itin_panels.append(f'''<div class="itp{" on" if k==0 else ""}" data-k="{k}" role="tabpanel"><div class="ith"><h3>{e(it['title'])}</h3>
</div><ol class="steps">{''.join(rows)}</ol>
</div>''')

# ---- Lưu ý ----
rules = ''.join(f'<div class="rule{" hi" if r[3] else ""}"><span class="n">{r[0]}</span><div><b>{e(r[1])}</b><p>{e(r[2])}</p></div></div>' for r in D['RULES'])

# ---- Tháng ----
LEAFC = ['#4E7A45', '#E2B93B', '#E07A2C', '#C44125', '#8A7B66']
months = []
for m in D['MONTHS']:
    bar = ''.join(f'<i style="flex:{max(v,0.001)};background:{LEAFC[i]}"></i>' for i, v in enumerate(m['mix']))
    peak = m['m'] in ('T12', 'T1')
    months.append(f'<div class="mo{" pk" if peak else ""}"><b>{m["m"]}</b><span class="bar">{bar}</span><p>{e(m["note"])}</p></div>')
months_html = ''.join(months)

# ---- Báo chí (bản dựng sẵn để có nội dung khi chưa chạy JS) ----
def fmt_date(d):
    try:
        y, m, dd = d.split('-'); return f'{dd}/{m}/{y}'
    except Exception: return d or ''
PH = ['thuyen-rung-phong', 'loi-mon-rung', 'dong-nuoc-la-do', 'toan-canh-ho']
GAL = [('toan-canh-ho', 'g1', 'Rừng phong ven hồ, nhìn từ trên cao'), ('thuyen-rung-phong', 'g2', 'Thuyền len giữa rừng phong ngập nước'),
       ('loi-mon-rung', 'g3', 'Lối mòn đất đỏ xuyên rừng'), ('dong-nuoc-la-do', 'g4', 'Dòng nước và những tán phong đổi màu')]
gallery = ''.join(f'<figure class="{c}" data-full="assets/photos/{n}.jpg"><img src="assets/photos/{n}-s.jpg" srcset="assets/photos/{n}-s.jpg 720w, assets/photos/{n}.jpg 1600w" sizes="(max-width:760px) 50vw, 60vw" alt="{e(t)}" loading="lazy"><figcaption>{e(t)}</figcaption></figure>' for n, c, t in GAL)
def art(a, big=False, idx=0):
    im = a.get('thumb') or a.get('image')
    img = f'<img src="{e(im)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.classList.add(\'nf\')">' if im else ''
    nf = '' if im else ' nf'
    by = ' · '.join(x for x in [a.get('author') if a.get('author') != a.get('outlet') else None, a.get('outlet')] if x)
    return (f'<a class="art{" big" if big else ""}" href="{e(a["url"])}" target="_blank" rel="noopener">'
            f'<span class="th{nf}" style="background-image:url(assets/photos/{PH[idx % len(PH)]}-s.jpg)">{img}<span class="src">{e(a.get("outlet",""))}</span></span>'
            f'<span class="bd"><time datetime="{a.get("date","")}">{fmt_date(a.get("date",""))}</time><b>{e(a["title"])}</b>'
            f'<span class="by">{e(by)}</span><span class="rd">Đọc bài ↗</span></span></a>')
items = sorted(PRESS['items'], key=lambda a: a.get('date') or '', reverse=True)
N = 8 if len(items) >= 8 else 5
press_html = ''.join(art(a, i == 0, i) for i, a in enumerate(items[:N]))
outlets = []
seen = set()
for a in items:
    if a['domain'] in seen: continue
    seen.add(a['domain'])
    outlets.append(f'<a class="ol" href="https://{a["domain"]}/" target="_blank" rel="noopener"><img src="https://www.google.com/s2/favicons?domain={a["domain"]}&sz=64" alt="" width="22" height="22" loading="lazy" referrerpolicy="no-referrer"><span>{e(a["outlet"])}</span></a>')

# ---- FAQ ----
FAQ = [
 ('Rừng phong hương ở đâu, đi đường nào?', 'Quanh hồ thủy điện Rào Quán, thuộc xã Hướng Phùng, tỉnh Quảng Trị, cạnh đường Hồ Chí Minh nhánh Tây. Bến thuyền Km 13 là điểm ra rừng phong ngập nước. Từ Đông Hà khoảng 65 km, từ Huế khoảng 150 km, từ Đà Nẵng khoảng 250 km. Mục Chỉ đường có nút mở Google Maps dẫn đường.'),
 ('Đi mùa nào lá đỏ đẹp nhất?', 'Lá chuyển vàng, cam rồi đỏ từ tháng 10 đến tháng 1. Đẹp nhất thường khoảng giữa tháng 12 đến đầu tháng 1, mùa lá đẹp chỉ 2–3 tuần. Màu lá thay đổi theo năm và thời tiết.'),
 ('Hiện nay thuyền vào rừng phong có chạy không?', 'Theo báo chí: ngày 1/12/2026 công an tỉnh và UBND xã Hướng Phùng yêu cầu dừng các thuyền tự phát vì chưa đăng ký, cấp phép; xã cho thí điểm hoạt động lại từ 4/12 với điều kiện đủ áo phao, phao cứu sinh và không chở quá số người. Xem mục Thông báo mới nhất, kèm liên kết bài gốc.'),
 ('Có an toàn không, cần lưu ý gì?', 'Mặc áo phao suốt hành trình, không bơi hay lội ra các gốc phong, không đi khi mưa giông, đi đúng lối mòn vì Quảng Trị còn vật liệu nổ sót lại. Xem đủ 8 lưu ý ở mục An toàn.'),
 ('Trang này có bán tour không?', 'Không. Đây là trang thông tin và chỉ đường, tổng hợp tin báo chí, không bán tour, không báo giá, không thu hoa hồng từ các điểm liệt kê.'),
 ('Ở đâu, ăn gì quanh đó?', 'Quanh hồ có homestay, farmstay; thị trấn Khe Sanh gần đó có khách sạn, farmstay, homestay, quán ăn và cà phê. Mục Điểm đến liệt kê từng nơi kèm nút Google Maps và Chỉ đường.'),
]
faq_html = ''.join(f'<details><summary>{e(q)}<i>+</i></summary><p>{e(a)}</p></details>' for q, a in FAQ)
faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, ensure_ascii=False)

# ---- Trải nghiệm ----
MOODS = [
 ('Săn lá đỏ', 'Giữa 15/12 và 5/1', 'Đỏ cam đậm nhất ở nhánh tây bắc hồ Rào Quán. Đi sáng sớm để có ánh nắng xiên và mặt hồ lặng, tránh cuối tuần đông nếu muốn thuyền riêng.', 'tour'),
 ('Đi thuyền vào rừng', '~30 phút', 'Thuyền len giữa các gốc phong ngập nước. Chỉ đi thuyền có áo phao và do xã cho phép, ngồi yên, chụp ảnh từ thuyền thay vì lội ra gốc cây.', 'boat'),
 ('Trekking quanh hồ', 'Khoảng 14 km', 'Lối mòn tuần tra cũ qua dốc, suối, đá rêu, không có biển chỉ dẫn. Nên đi cùng hướng dẫn viên bản địa và không tách đoàn.', 'guide'),
 ('Chụp ảnh, flycam', '2–3 giờ', 'Bộ ảnh mùa lá, săn mây sáng sớm ở Cu Vơ, điện gió lúc hoàng hôn. Flycam chỉ bay ngoài khu vực cấm, đúng quy định vùng biên giới.', 'photo'),
 ('Nghỉ farm, cà phê đồi', 'Khe Sanh', 'Farmstay, homestay Vân Kiều và cà phê nhìn ra đồi. Cà phê Khe Sanh, cơm lam, đặc sản Lào là những món nên thử.', 'stay'),
]
moods_btn = ''.join(f'<button type="button" class="{"on" if i==0 else ""}" data-i="{i}">{e(m[0])}</button>' for i, m in enumerate(MOODS))
moods_js = json.dumps(MOODS, ensure_ascii=False)

def gdir(dest, origin=None):
    u = f"https://www.google.com/maps/dir/?api=1&destination={dest}&travelmode=driving"
    return u + (f"&origin={origin}" if origin else '')
BEN = f"{POI['ben']['lat']},{POI['ben']['lon']}"
ROUTES = [('Từ vị trí của bạn', None), ('Từ Đông Hà', 'Đông Hà, Quảng Trị'), ('Từ Huế', 'Huế'), ('Từ Đà Nẵng', 'Đà Nẵng')]
import urllib.parse as up
routes_html = ''.join(f'<a class="btn {"red" if i==0 else "line"}" href="{e(gdir(BEN, up.quote(o) if o else None))}" target="_blank" rel="noopener">{e(l)}</a>' for i, (l, o) in enumerate(ROUTES))
DESTS = ['phong', 'ho', 'caycodon', 'cuvo', 'diengio', 'tacon', 'tuongdai', 'cuakhau']
dests_html = ''.join(f'<a class="btn line" href="{e(dirs(POI[k]))}" target="_blank" rel="noopener">{e(POI[k]["short"])}</a>' for k in DESTS)
XANH = [
 ('Điểm du lịch', 'Rừng Phong Hương', 'Rừng phong khu vực Hướng Phùng, huyện Hướng Hóa. Mùa thay lá, tán rừng chuyển vàng, cam và đỏ.', 'https://xanhmap.vn/dia-diem/rung-phong-huong', 'Rừng phong hương Hướng Phùng Quảng Trị'),
 ('Điểm du lịch', 'Săn Mây Điện Gió', 'Điểm ngắm mây và điện gió, đi cùng chuyến sáng sớm quanh Hướng Tân.', 'https://xanhmap.vn/dia-diem/san-may-dien-gio', 'Điện gió Hướng Tân Quảng Trị'),
 ('Điểm du lịch', 'Hồ Huyện', 'Hồ thuộc xã Khe Sanh, Quảng Trị.', 'https://xanhmap.vn/dia-diem/ho-huyen', 'Hồ Huyện Khe Sanh Quảng Trị'),
 ('Tham quan, nghỉ dưỡng', 'Ochacha Farm', 'Trang trại ở Đại Thuỷ, Tân Liên, Hướng Hóa.', 'https://xanhmap.vn/dia-diem/ochacha-farm', 'Ochacha farm Tân Liên Hướng Hóa'),
 ('Tham quan', 'Phương Gia Viên', 'Địa điểm ở Hướng Hiệp, đường Lê Duẩn, Quảng Trị.', 'https://xanhmap.vn/dia-diem/phuong-gia-vien', 'Phương Gia Viên 214 Lê Duẩn Hướng Hiệp Quảng Trị'),
 ('Tham quan', 'Trosie Garden', 'Vườn tham quan, có giới thiệu trên Xanh Map.', 'https://xanhmap.vn/dia-diem/trosie-garden', 'Trosie Garden Quảng Trị'),
]
xanh_html = ''.join(f'<article class="xm"><small>{e(c)}</small><h3><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a></h3><p>{e(d)}</p><div class="acts"><a class="b" href="{e(u)}" target="_blank" rel="noopener">Xem trên Xanh Map</a><a class="b ghost" href="{e(gdir(up.quote(q)))}" target="_blank" rel="noopener">Chỉ đường</a></div></article>' for c, n, d, u, q in XANH)
rest_html = ''
if len(items) > N:
    rest_html = f'<h3>Tất cả bài viết ({len(items)})</h3>' + ''.join(f'<a href="{e(a["url"])}" target="_blank" rel="noopener"><time>{fmt_date(a.get("date",""))}</time><b>{e(a["title"])}</b><span>{e(a.get("outlet",""))} ↗</span></a>' for a in items[N:])
def nz(s):
    import unicodedata
    return unicodedata.normalize('NFD', s).replace('đ','d').replace('Đ','D').encode('ascii','ignore').decode().lower()
LINK = lambda h, t: f'<a href="{h}">{t}</a>'
KB = [
 {'q': 'Thuyền có chạy không?', 'k': ['thuyen','ghe','do ','cheo','xuong ben','4/12','giay phep','ao phao','phao'], 'a': 'Theo báo chí: ngày 1/12/2026 chính quyền yêu cầu dừng thuyền tự phát vì chưa đăng ký, cấp phép; xã Hướng Phùng cho thí điểm hoạt động lại từ 4/12 với áo phao, phao cứu sinh và không chở quá số người. Xem ' + LINK('#thong-bao', 'Thông báo mới nhất') + ' và bài gốc.'},
 {'q': 'Khi nào lá đỏ đẹp nhất?', 'k': ['mua nao','khi nao','thang may','la do','la vang','mau la','dep nhat','thoi diem','bao gio','mua la'], 'a': 'Lá chuyển vàng, cam rồi đỏ từ tháng 10 đến tháng 1, đẹp nhất khoảng ' + STATUS['best'] + '. Mùa lá đẹp chỉ 2–3 tuần và đổi theo thời tiết. Xem ' + LINK('#trai-nghiem', 'bảng màu lá theo tháng') + '.'},
 {'q': 'Đi đường nào tới đó?', 'k': ['o dau','duong di','chi duong','di nhu the nao','huong dan','google map','ban do','cach di','toi dau','dia chi','vi tri','xa bao nhieu','bao xa','cach'], 'a': 'Rừng phong ở hồ Rào Quán, xã Hướng Phùng, Quảng Trị; bến thuyền Km 13 là điểm ra rừng. Từ Đông Hà ~65 km, Huế ~150 km, Đà Nẵng ~250 km. Mở mục ' + LINK('#vi-tri', 'Chỉ đường') + ' để Google Maps dẫn đường.'},
 {'q': 'Có an toàn không?', 'k': ['an toan','nguy hiem','mua giong','bom min','vat lieu no','boi','lan','trekking','di bo','luu y','can than'], 'a': 'Mặc áo phao suốt hành trình, không bơi hay lội ra gốc phong, tránh đi khi mưa giông và đi đúng lối mòn vì còn vật liệu nổ sót lại. Xem ' + LINK('#an-toan', '8 lưu ý an toàn') + '.'},
 {'q': 'Ở đâu, ăn gì?', 'k': ['o dau nghi','khach san','homestay','farmstay','nghi','luu tru','an gi','quan an','ca phe','cafe','nha hang'], 'a': 'Hướng Phùng có homestay, farmstay; thị trấn Khe Sanh gần đó có khách sạn, farmstay, homestay, quán ăn và cà phê. Xem ' + LINK('#diem-den', 'mục Điểm đến') + ', mỗi nơi có nút Google Maps và Chỉ đường.'},
 {'q': 'Tin báo chí mới nhất?', 'k': ['bao chi','tin tuc','bao ','tin moi','moi nhat','bai viet','tuoi tre','vnexpress','dan tri','tien phong','nhan dan'], 'a': 'Trang tự quét báo chính thống mỗi 6 giờ và liệt kê ở mục ' + LINK('#tin-tuc', 'Tin tức báo chí') + ', kèm liên kết bài gốc.'},
 {'k': ['gia','bao nhieu tien','ve ','tour','dat ','mua','lien he','so dien thoai','sdt','zalo','hotline'], 'a': 'Trang này chỉ cung cấp thông tin và chỉ đường, không bán tour, không báo giá và không nhận liên hệ đặt dịch vụ. Hãy xem tin báo chí và thông báo của chính quyền địa phương.'},
 {'k': ['ho rao quan','rao quan','ho thuy dien','dap'], 'a': 'Hồ thủy điện Rào Quán rộng khoảng 6,9 km², cao khoảng 480 m, nằm ở xã Hướng Phùng. Xem ' + LINK('#top', 'sa bàn 3D') + ' và ' + LINK('#vi-tri', 'chỉ đường') + '.'},
 {'q': 'Cần mang gì?', 'k': ['mang gi','chuan bi','mac gi','giay','ao mua','thu gi','do dung','can gi'], 'a': 'Giày bám tốt, áo mưa mỏng, nước và đồ ăn nhẹ, kem chống muỗi, pin dự phòng. Sương và mưa làm đường đất đỏ trơn; không mang theo đồ có thể rơi xuống nước. Xem ' + LINK('#an-toan', 'lưu ý an toàn') + '.'},
 {'k': ['flycam','drone','bay may'], 'a': 'Flycam chỉ nên bay ngoài khu vực cấm và đúng quy định vùng biên giới; hãy hỏi chính quyền xã trước khi bay. Khu rừng thuộc phạm vi quản lý của Ban Quản lý rừng phòng hộ Hướng Hóa – Đakrông.'},
 {'k': ['ban do','map osm','diem tren ban do'], 'a': 'Bản đồ ở mục ' + LINK('#vi-tri', 'Chỉ đường') + ' có các điểm theo nhóm; bấm một điểm để mở Google Maps hoặc chỉ đường.'},
 {'k': ['tre em','tre nho','nguoi gia','em be','con nho'], 'a': 'Cung trekking quanh hồ khoảng 14 km, khá dài và trơn; trẻ nhỏ và người lớn tuổi nên chọn điểm ngắm gần bến, luôn mặc áo phao khi lên thuyền (khi thuyền được phép chạy).'},
 {'k': ['tieng anh','english','en '], 'a': 'English page: ' + LINK('en/', 'rungphonghuong.com/en') + '.'},
 {'k': ['ban quyen','go bai','sai thong tin','bao loi','loi'], 'a': 'Xem ' + LINK('gioi-thieu/', 'Giới thiệu & quy chế biên tập') + ' để biết cách báo lỗi, yêu cầu ghi nguồn hoặc gỡ nội dung.'},
 {'k': ['xanh map','xanhmap'], 'a': 'Các điểm liên kết từ Xanh Map ở mục ' + LINK('#xanhmap', 'Xanh Map') + ' hoặc mở ' + LINK('https://xanhmap.vn/ban-do', 'xanhmap.vn/ban-do') + '.'},
]
kb_js = json.dumps(KB, ensure_ascii=False)
sched = STATUS['best']
_d = _dt.date.fromisoformat(STATUS['date']); _age = (_dt.date.today() - _d).days
stale = _age > 14
leaf_rep = {'__LEAFCLS__': 'stale' if stale else '', '__LEAFSHORT__': e(STATUS['short']), '__LEAFPCT__': str(STATUS['pct']), '__LEAFTEXT__': e(STATUS['text']),
  '__LEAFDATE__': _d.strftime('%d/%m/%Y'), '__LEAFSRC__': e(STATUS['source']),
  '__LEAFSTALE__': ('Đã hơn 2 tuần chưa có cập nhật mới, tình trạng thực tế có thể khác; hãy đối chiếu tin báo chí bên dưới.' if stale else '')}
MP = [[p['id'], p['name'], p['short'], p['lat'], p['lon'], p['cat'], 1 if p['id'] in ('phong','ben','ho') else 0, addr(p)] for p in D['POIS']]
mfilt = '<button type="button" class="on" data-c="all">Tất cả</button>' + ''.join(f'<button type="button" data-c="{c}"><i style="background:{CAT[c]["color"]}"></i>{e(CAT[c]["label"])}</button>' for c in cats)
out = (tpl.replace('__FONTS__', fonts).replace('__ICON__', icon).replace('__ICON_L__', icon_light)
 .replace('__CHIPS__', chips).replace('__POIS__', poi_html).replace('__ROUTES__', routes_html).replace('__DESTS__', dests_html).replace('__XANH__', xanh_html).replace('__REST__', rest_html).replace('__KB__', kb_js)
 .replace('__ITIN_TABS__', ''.join(itin_tabs)).replace('__ITIN_PANELS__', ''.join(itin_panels))
 .replace('__GALLERY__', gallery).replace('__RULES__', rules).replace('__MONTHS__', months_html).replace('__PRESS__', press_html)
 .replace('__OUTLETS__', ''.join(outlets)).replace('__FAQ__', faq_html).replace('__FAQ_LD__', faq_ld)
 .replace('__MOODS_BTN__', moods_btn).replace('__MOODS__', moods_js)
 .replace('__BEST__', sched).replace('__NPOI__', str(len(D['POIS'])))
 .replace('__NPRESS__', str(len(items))))
for k, v in leaf_rep.items(): out = out.replace(k, v)
out = out.replace('__MFILT__', mfilt).replace('__MP__', json.dumps(MP, ensure_ascii=False)).replace('__CATC__', json.dumps({c: CAT[c]['color'] for c in cats}))
open(f'{ROOT}/index.html', 'w', encoding='utf-8').write(out)
print('index.html', len(out), 'bytes;', len(cards), 'điểm;', len(items), 'bài báo')
