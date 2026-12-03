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
icon = open(f'{ROOT}/brand/icon-B-thap-phong.svg', encoding='utf-8').read()
icon = re.sub(r'width="\d+" height="\d+"', '', icon, 1).replace('<svg ', '<svg aria-hidden="true" ', 1)
# bản biểu tượng cho nền tối: nét kem
icon_light = icon.replace('#15584F', '#F6E7C9')
e = html.escape
POI = {p['id']: p for p in D['POIS']}
CAT = D['CAT']; PRICE = D['PRICE']; STATUS = D['STATUS']

def gm(p): return f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lon']}"
def dirs(p): return f"https://www.google.com/maps/dir/?api=1&destination={p['lat']},{p['lon']}&travelmode=driving"

# ---- Điểm đến ----
ORDER = ['phong', 'water', 'cloud', 'nature', 'history', 'stay', 'food', 'hub']
cats = [c for c in ORDER if any(p['cat'] == c for p in D['POIS'])]
chips = '<button type="button" class="on" data-c="all">Tất cả</button>' + ''.join(
    f'<button type="button" data-c="{c}"><i style="background:{CAT[c]["color"]}"></i>{e(CAT[c]["label"])}</button>' for c in cats)
cards = []
for c in cats:
    for p in D['POIS']:
        if p['cat'] != c: continue
        tel = ''
        if p.get('phone'):
            ph = p['phone']; tel = f'<a class="b tel" href="tel:{ph}">Gọi {ph}</a>'
        meta = ' · '.join(x for x in [p.get('addr'), p.get('rating')] if x)
        warn = ''
        if p.get('warn'):
            warn = '<ul class="warn">' + ''.join(f'<li>{e(w)}</li>' for w in p['warn'][:2]) + '</ul>'
        cards.append(f'''<article class="poi" data-c="{c}"><div class="tag"><i style="background:{CAT[c]["color"]}"></i>{e(CAT[c]["label"])}</div>
<h3>{e(p['name'])}</h3>{f'<small>{e(meta)}</small>' if meta else ''}<p>{e(p.get('desc',''))}</p>{warn}
<div class="acts">{tel}<a class="b" href="{gm(p)}" target="_blank" rel="noopener">Google Maps</a><a class="b ghost" href="{dirs(p)}" target="_blank" rel="noopener">Chỉ đường</a></div></article>''')
poi_html = '\n'.join(cards)

# ---- Dịch vụ ----
def price_line(sid):
    if sid == 'tour':
        return f"Từ <b>{PRICE['tour1']['from']}</b>/người (1 ngày) · <b>{PRICE['tour2']['from']}</b>/người (2N1Đ)"
    q = PRICE.get(sid)
    if not q: return ''
    if q.get('text'): return f"<b>{q['text']}</b>"
    return f"Từ <b>{q['from']}</b>{q['unit']}" + (f" · {e(q['note'])}" if q.get('note') else '')
BTN = {'tour': 'Đặt tour', 'boat': 'Hỏi lịch thuyền', 'guide': 'Thuê hướng dẫn viên', 'photo': 'Đặt chụp ảnh', 'car': 'Đặt xe', 'stay': 'Giữ chỗ nghỉ', 'contact': 'Nhắn cho chúng tôi'}
svc = []
for s in D['SERVICES']:
    if s['id'] == 'contact': s = dict(s, h='Hỏi nhanh, tư vấn miễn phí')
    ic = D['ICO'].get(s['id'], '')
    svc.append(f'''<article class="svc{' hot' if s.get('hot') else ''}" id="dv-{s['id']}"><div class="ic">{ic}</div><h3>{e(s['h'])}</h3>
<p>{e(s['p'])}</p><ul>{''.join(f'<li>{e(x)}</li>' for x in s['inc'])}</ul>
<div class="pr">{price_line(s['id'])}<small>Giá tham khảo, báo chính xác theo ngày đi và số người.</small></div>
<button type="button" class="btn red" data-svc="{s['id']}">{e(BTN.get(s['id'], 'Liên hệ'))}</button></article>''')
svc_html = '\n'.join(svc)

# ---- Lịch trình ----
itin_tabs, itin_panels = [], []
for k, it in enumerate(D['ITINS']):
    itin_tabs.append(f'<button type="button" role="tab" class="{"on" if k==0 else ""}" data-k="{k}" aria-selected="{"true" if k==0 else "false"}">{e(it["name"])}</button>')
    rows = []
    for s in it['steps']:
        if len(s) == 1:
            rows.append(f'<li class="day">{e(s[0])}</li>'); continue
        p = POI.get(s[1])
        link = f' <a href="{gm(p)}" target="_blank" rel="noopener">{e(p["short"])} ↗</a>' if p else ''
        rows.append(f'<li><time>{e(s[0])}</time><div><b>{e(s[2])}</b>{link}</div></li>')
    itin_panels.append(f'''<div class="itp{" on" if k==0 else ""}" data-k="{k}" role="tabpanel"><div class="ith"><h3>{e(it['title'])}</h3>
<div class="pr">Từ <b>{it['price']['from']}</b>{it['price']['unit']}</div></div><ol class="steps">{''.join(rows)}</ol>
<a class="btn red" href="#lien-he" data-pre="{e(it['chip'])}">Đặt lịch này</a></div>''')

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
    img = f'<img src="{e(a["image"])}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.classList.add(\'nf\')">' if a.get('image') else ''
    nf = '' if a.get('image') else ' nf'
    by = ' · '.join(x for x in [a.get('author'), a.get('outlet')] if x)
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
 ('Rừng phong hương ở đâu?', 'Quanh hồ thủy điện Rào Quán, thuộc các xã Hướng Phùng và Khe Sanh, tỉnh Quảng Trị, cạnh đường Hồ Chí Minh nhánh Tây. Bến thuyền Km 13 là điểm xuống thuyền ra rừng phong ngập nước. Từ Đông Hà khoảng 65 km, từ Huế khoảng 150 km, từ Đà Nẵng khoảng 250 km.'),
 ('Đi mùa nào lá đỏ đẹp nhất?', 'Lá chuyển vàng, cam rồi đỏ từ tháng 10 đến tháng 1. Đẹp nhất thường khoảng giữa tháng 12 đến đầu tháng 1, mùa lá đẹp chỉ 2–3 tuần. Màu lá thay đổi theo năm và thời tiết, nên nhắn trước để hỏi tình trạng lá.'),
 ('Vào rừng phong bằng cách nào?', 'Bằng thuyền của người dân từ bến Km 13, mỗi chuyến khoảng 30 phút theo báo chí. Ngày 1/12/2026 chính quyền yêu cầu dừng các thuyền tự phát vì chưa đăng ký, cấp phép; xã Hướng Phùng cho thí điểm hoạt động lại từ 4/12 với áo phao đầy đủ và không chở quá số người. Hãy xem mục Thông báo mới nhất và hỏi lại trước khi đi. Cung trekking quanh hồ dài khoảng 14 km, nên đi cùng hướng dẫn viên.'),
 ('Có an toàn không, cần lưu ý gì?', 'Mặc áo phao suốt hành trình, không bơi hay lội ra các gốc phong, không đi khi mưa giông, đi đúng lối mòn vì Quảng Trị còn vật liệu nổ sót lại. Xem đủ 8 lưu ý ở mục An toàn bên dưới.'),
 ('Giá tour và thuê thuyền thế nào?', 'Giá tham khảo: tour 1 ngày từ 1.200.000đ/người, 2N1Đ từ 2.900.000đ/người. Báo chí ghi giá đi thuyền khoảng 100.000đ/người cho chuyến 30 phút; mức giá chưa chính thức nên hãy hỏi rõ giá và số người trước khi xuống bến.'),
 ('Ở đâu, ăn gì quanh đó?', 'Khe Sanh và Hướng Phùng có khách sạn, farmstay, homestay và nhiều quán ăn, cà phê. Mục Điểm đến có số điện thoại và nút chỉ đường cho từng nơi. Mùa lá đỏ phòng hết nhanh, nên giữ chỗ sớm.'),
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

sched = STATUS['best']
out = (tpl.replace('__FONTS__', fonts).replace('__ICON__', icon).replace('__ICON_L__', icon_light)
 .replace('__CHIPS__', chips).replace('__POIS__', poi_html).replace('__SVC__', svc_html)
 .replace('__ITIN_TABS__', ''.join(itin_tabs)).replace('__ITIN_PANELS__', ''.join(itin_panels))
 .replace('__GALLERY__', gallery).replace('__RULES__', rules).replace('__MONTHS__', months_html).replace('__PRESS__', press_html)
 .replace('__OUTLETS__', ''.join(outlets)).replace('__FAQ__', faq_html).replace('__FAQ_LD__', faq_ld)
 .replace('__MOODS_BTN__', moods_btn).replace('__MOODS__', moods_js)
 .replace('__BEST__', sched).replace('__NPOI__', str(len(D['POIS'])))
 .replace('__NPRESS__', str(len(items))))
open(f'{ROOT}/index.html', 'w', encoding='utf-8').write(out)
print('index.html', len(out), 'bytes;', len(cards), 'điểm;', len(items), 'bài báo')
