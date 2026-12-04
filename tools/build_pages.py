#!/usr/bin/env python3
"""Dựng các trang con: gioi-thieu/, tin-tuc/, en/, feed.xml, sitemap.xml (chạy sau build_site.py)."""
import json, os, re, html, datetime as dt, urllib.parse as up
T = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(T)
e = html.escape
SITE = 'https://rungphonghuong.com'
idx = open(f'{ROOT}/index.html', encoding='utf-8').read()
PRESS = json.load(open(f'{ROOT}/data/press.json', encoding='utf-8'))
items = sorted(PRESS['items'], key=lambda a: a.get('date') or '', reverse=True)
STATUS = json.load(open(f'{ROOT}/data/status.json', encoding='utf-8'))
style = re.search(r'<style>.*?</style>', idx, re.S).group(0)
def fix(s, pre='../'):
    s = re.sub(r'href="#', f'href="{pre}#', s)
    s = re.sub(r'href="(gioi-thieu|tin-tuc|sa-ban|en)/', rf'href="{pre}\1/', s)
    s = s.replace('href="feed.xml', f'href="{pre}feed.xml').replace('src="brand/', f'src="{pre}brand/')
    return s
nav = fix(re.search(r'<nav id="nav">.*?</nav>', idx, re.S).group(0))
foot = fix(re.search(r'<footer>.*?</footer>', idx, re.S).group(0))
icon_link = '<link rel="icon" type="image/svg+xml" href="../brand/icon-moi.svg">'
extra_css = '''<style>
.pg{padding:120px 0 70px}.pg h1{font-size:clamp(40px,8vw,84px);margin:8px 0 18px}.pg .lead{max-width:760px}
.pg h2{font-size:clamp(26px,4.4vw,40px);margin:46px 0 12px}.pg p{margin:0 0 12px;max-width:760px}.pg ul{max-width:760px;padding-left:20px}.pg li{margin:6px 0}
.pg a:not(.btn):not(.art):not(.ol){color:var(--do)}
.flt{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0}.flt select,.flt input{font:inherit;font-size:15px;padding:10px 14px;border:1px solid var(--line);border-radius:999px;background:#fff;color:var(--dem)}
.arts{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}@media(max-width:900px){.arts{grid-template-columns:1fr 1fr}}@media(max-width:560px){.arts{grid-template-columns:1fr}}
.arts .art.hide{display:none}.cnt{color:#667a75;font-size:14px}
.tbl{width:100%;max-width:760px;border-collapse:collapse;font-size:14.5px}.tbl td,.tbl th{border-bottom:1px solid var(--line);padding:9px 6px;text-align:left;vertical-align:top}
</style>'''
def head(title, desc, canon, lang='vi', extra=''):
    return f'''<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta name="robots" content="index, follow, max-image-preview:large"><meta name="theme-color" content="#0A2622">
<link rel="canonical" href="{SITE}{canon}"><meta property="og:type" content="website"><meta property="og:locale" content="{'vi_VN' if lang=='vi' else 'en_US'}"><meta property="og:site_name" content="Rừng phong hương · Ào ào lá đỏ">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE}{canon}"><meta property="og:image" content="{SITE}/og.jpg"><meta name="twitter:card" content="summary_large_image">
{icon_link}<link rel="alternate" type="application/rss+xml" title="Tin báo chí về rừng phong hương" href="../feed.xml">{extra}
{style}{extra_css}</head><body>'''
tail = '''<script>
(function(){var nav=document.getElementById('nav'),bg=document.getElementById('burger');if(bg)bg.onclick=function(){var o=nav.classList.toggle('open');bg.setAttribute('aria-expanded',o)};
document.querySelectorAll('#menu a').forEach(function(a){a.addEventListener('click',function(){nav.classList.remove('open')})});
var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})});document.querySelectorAll('.rv').forEach(function(el){io.observe(el)});%s})();
</script></body></html>'''
def fd(d):
    try: y,m,dd = d.split('-'); return f'{dd}/{m}/{y}'
    except Exception: return d or ''
def card(a, i=0):
    im = a.get('thumb') or a.get('image')
    if im and not im.startswith('http'): im = '../' + im
    ph = ['thuyen-rung-phong','loi-mon-rung','dong-nuoc-la-do','toan-canh-ho'][i % 4]
    img = f'<img src="{e(im)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.classList.add(\'nf\')">' if im else ''
    by = ' · '.join(x for x in [a.get('author') if a.get('author') != a.get('outlet') else None, a.get('outlet')] if x)
    return (f'<a class="art" data-o="{e(a.get("domain",""))}" data-m="{(a.get("date") or "")[:7]}" data-t="{e((a["title"]+" "+a.get("outlet","")).lower())}" href="{e(a["url"])}" target="_blank" rel="noopener">'
            f'<span class="th{"" if im else " nf"}" style="background-image:url(../assets/photos/{ph}-s.jpg)">{img}<span class="src">{e(a.get("outlet",""))}</span></span>'
            f'<span class="bd"><time datetime="{a.get("date","")}">{fd(a.get("date",""))}</time><b>{e(a["title"])}</b><span class="by">{e(by)}</span><span class="rd">Đọc bài ↗</span></span></a>')
def write(path, s):
    os.makedirs(os.path.dirname(os.path.join(ROOT, path)), exist_ok=True)
    open(os.path.join(ROOT, path), 'w', encoding='utf-8').write(s)

# ---------- tin-tuc ----------
outs = sorted({(a['outlet'], a['domain']) for a in items})
months = sorted({(a.get('date') or '')[:7] for a in items if a.get('date')}, reverse=True)
ld = json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Tin báo chí về rừng phong hương", "url": SITE + "/tin-tuc/",
  "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i+1, "url": a['url'], "name": a['title']} for i, a in enumerate(items[:50])]}}, ensure_ascii=False)
body = f'''{nav}<main class="pg"><div class="wrap">
<div class="eyebrow">Tin tức &amp; báo chí</div><h1>Báo chí viết<br>về rừng phong.</h1>
<p class="lead">Tổng hợp tiêu đề, ảnh bìa và đường dẫn bài đăng trên báo chính thống về rừng phong hương hồ Rào Quán, Khe Sanh. Bấm vào bài để đọc bản gốc tại toà soạn. Máy quét chạy mỗi 6 giờ; cập nhật gần nhất: {e(PRESS.get('updated','')[:16].replace('T',' '))}.</p>
<div class="flt"><input id="q" type="search" placeholder="Tìm trong tiêu đề" aria-label="Tìm bài"><select id="so" aria-label="Lọc theo nguồn"><option value="">Tất cả nguồn</option>{''.join(f'<option value="{e(d)}">{e(o)}</option>' for o, d in outs)}</select>
<select id="sm" aria-label="Lọc theo tháng"><option value="">Mọi tháng</option>{''.join(f'<option value="{m}">{m[5:]}/{m[:4]}</option>' for m in months)}</select><a class="btn line" style="color:var(--dem);border-color:var(--dem)" href="../feed.xml">RSS</a></div>
<p class="cnt" id="cnt"></p>
<div class="arts" id="arts">{''.join(card(a, i) for i, a in enumerate(items))}</div>
<p style="margin-top:22px"><button class="btn red" id="more" type="button">Xem thêm</button></p>
<p class="note" style="margin-top:22px">Bài báo thuộc bản quyền từng toà soạn; trang này chỉ tổng hợp tiêu đề, ảnh bìa thu nhỏ và liên kết. Xem <a href="../gioi-thieu/">quy chế biên tập</a>.</p>
</div></main>{foot}'''
js = '''var all=[].slice.call(document.querySelectorAll('#arts .art')),lim=12;
function ap(){var q=document.getElementById('q').value.toLowerCase().trim(),o=document.getElementById('so').value,m=document.getElementById('sm').value,n=0,tot=0;
all.forEach(function(a){var ok=(!q||a.dataset.t.indexOf(q)>-1)&&(!o||a.dataset.o===o)&&(!m||a.dataset.m===m);if(ok)tot++;var show=ok&&n<lim;if(show)n++;a.classList.toggle('hide',!show)});
document.getElementById('cnt').textContent=tot+' bài';document.getElementById('more').style.display=tot>lim?'':'none'}
['q','so','sm'].forEach(function(i){document.getElementById(i).addEventListener('input',function(){lim=12;ap()})});
document.getElementById('more').onclick=function(){lim+=12;ap()};ap();'''
write('tin-tuc/index.html', head('Tin báo chí về rừng phong hương · Tổng hợp từ báo chính thống', 'Tổng hợp bài báo chính thống về rừng phong hương hồ Rào Quán, Khe Sanh, Quảng Trị: lọc theo nguồn và tháng, tự cập nhật mỗi 6 giờ.', '/tin-tuc/', extra=f'<script type="application/ld+json">{ld}</script>') + body + tail % js)

# ---------- gioi-thieu ----------
ALLOWN = ['Tuổi Trẻ', 'VnExpress', 'Dân trí', 'Tiền Phong', 'Nhân Dân', 'Thanh Niên', 'Lao Động', 'VietNamNet', 'VOV', 'VTV', 'VietnamPlus', 'Báo Quảng Trị', 'Báo Đà Nẵng', 'Báo Lâm Đồng', 'Báo Chính phủ', 'Báo Văn hoá', 'Vietnam.vn']
about = f'''{nav}<main class="pg"><div class="wrap">
<div class="eyebrow">Giới thiệu</div><h1>Thông tin<br>có nguồn.</h1>
<p class="lead">rungphonghuong.com là trang thông tin độc lập về rừng phong hương hồ Rào Quán (xã Hướng Phùng và Khe Sanh, Quảng Trị): tổng hợp tin báo chí, chỉ đường và lưu ý an toàn cho người đi xem lá đỏ. Trang không phải của cơ quan nhà nước hay ban quản lý rừng.</p>
<h2>Trang này làm gì, không làm gì</h2>
<ul><li>Làm: tổng hợp bài báo chính thống, chỉ đường bằng Google Maps và OpenStreetMap, giới thiệu điểm đến, nhắc quy tắc an toàn, hiển thị sa bàn 3D từ dữ liệu địa hình thật.</li>
<li>Không làm: không bán tour, không báo giá, không nhận đặt dịch vụ, không thu hoa hồng từ bất kỳ điểm nào, không chạy quảng cáo.</li></ul>
<h2>Quy chế biên tập</h2>
<ul><li><b>Nguồn tin:</b> chỉ nhận các toà soạn trong danh sách tin cậy ({e(', '.join(ALLOWN))} và một số báo địa phương). Mỗi bài phải nhắc đến rừng phong, lá phong hoặc hồ Rào Quán trong tiêu đề hoặc mô tả.</li>
<li><b>Cách quét:</b> máy quét chạy mỗi 6 giờ, đọc nguồn tin công khai, mở từng bài để lấy tiêu đề, ngày, ảnh bìa; loại bài trùng và bài ngoài danh sách nguồn.</li>
<li><b>Thông báo mới nhất:</b> viết lại ngắn gọn từ bài báo, luôn kèm liên kết về bài gốc; không thêm nhận định riêng.</li>
<li><b>Tình trạng lá:</b> hiển thị kèm ngày cập nhật và nguồn. Nếu quá 2 tuần chưa cập nhật, trang tự cảnh báo là số liệu có thể đã cũ.</li>
<li><b>Quy định đi lại và thuyền:</b> lấy theo thông báo của chính quyền địa phương, được dẫn qua báo chí. Quy định thay đổi nhanh; hãy đối chiếu trước khi đi.</li></ul>
<h2>Sửa lỗi</h2>
<p>Thấy thông tin sai, cũ hoặc thiếu nguồn, xin gửi email kèm đường dẫn mục liên quan. Nội dung sai sẽ được sửa và ghi chú cập nhật.</p>
<h2 id="ban-quyen">Bản quyền và gỡ nội dung</h2>
<ul><li>Bài báo thuộc bản quyền từng toà soạn. Trang chỉ hiển thị tiêu đề, ảnh bìa thu nhỏ và liên kết về bài gốc. Toà soạn muốn gỡ hoặc đổi cách hiển thị, xin báo qua email, sẽ xử lý trong thời gian sớm nhất.</li>
<li>Ảnh trong mục Ảnh là ảnh minh hoạ do chủ trang cung cấp. Tác giả muốn ghi tên hoặc gỡ ảnh, xin báo qua email.</li>
<li>Địa điểm và toạ độ đối chiếu Google Maps; liên kết điểm đến từ <a href="https://xanhmap.vn/ban-do" target="_blank" rel="noopener">Xanh Map</a> thuộc nội dung của xanhmap.vn.</li></ul>
<p>Email báo lỗi, bản quyền và gỡ nội dung: <a href="mailto:khanhdesignvn@gmail.com">khanhdesignvn@gmail.com</a>. Địa chỉ này không dùng để đặt tour hay tư vấn dịch vụ.</p>
<h2>Dữ liệu và công nghệ</h2>
<table class="tbl"><tr><th>Dữ liệu</th><th>Nguồn</th></tr>
<tr><td>Địa hình sa bàn 3D</td><td>SRTM (AWS Terrain Tiles)</td></tr><tr><td>Đường, hồ, bản đồ nền</td><td>© OpenStreetMap contributors (ODbL)</td></tr>
<tr><td>Toạ độ điểm đến, chỉ đường</td><td>Google Maps</td></tr><tr><td>Điểm du lịch liên kết</td><td>xanhmap.vn</td></tr><tr><td>Tin tức</td><td>Báo chí chính thống, có liên kết bài gốc</td></tr></table>
<h2>Quyền riêng tư</h2>
<p>Trang không có form, không yêu cầu thông tin cá nhân, không đặt cookie quảng cáo. Khi mở bản đồ, trình duyệt tải ô bản đồ từ OpenStreetMap; khi bấm chỉ đường, bạn rời sang Google Maps. Hộp hỏi đáp chạy ngay trong trình duyệt, câu hỏi không được gửi đi đâu.</p>
<h2>Miễn trừ</h2>
<p>Thông tin mang tính tham khảo. Tình trạng lá, mực nước, thời tiết và quy định thay đổi theo ngày. Khi vào rừng, hồ và vùng biên giới, hãy tuân thủ quy định và hướng dẫn của địa phương, tự chịu trách nhiệm về an toàn của mình.</p>
</div></main>{foot}'''
org = {"@context": "https://schema.org", "@type": "AboutPage", "name": "Giới thiệu và quy chế biên tập", "url": SITE + "/gioi-thieu/", "inLanguage": "vi"}
write('gioi-thieu/index.html', head('Giới thiệu và quy chế biên tập · Rừng phong hương', 'Trang thông tin độc lập về rừng phong hương hồ Rào Quán: nguồn tin, quy chế biên tập, cách sửa lỗi, bản quyền và quyền riêng tư.', '/gioi-thieu/', extra=f'<script type="application/ld+json">{json.dumps(org, ensure_ascii=False)}</script>') + about + tail % '')

# ---------- en ----------
def L(p, a=None, b=None): return f'https://www.google.com/maps/dir/?api=1&destination={p}&travelmode=driving' + (f'&origin={up.quote(a)}' if a else '')
BEN = '16.7128354,106.6757503'
en_items = ''.join(f'<li><a href="{e(a["url"])}" target="_blank" rel="noopener"><b>{e(a["title"])}</b></a> <span class="cnt">· {e(a.get("outlet",""))} · {fd(a.get("date",""))} (Vietnamese)</span></li>' for a in items[:12])
faq = [('Where is the maple forest?', 'Around Rào Quán reservoir in Hướng Phùng and Khe Sanh communes, Quảng Trị Province, Vietnam, beside the western Hồ Chí Minh road. The boat landing at Km 13 is the access point. About 65 km from Đông Hà, 150 km from Huế and 250 km from Đà Nẵng.'),
 ('When are the leaves red?', 'Leaves turn yellow, orange and then red from October to January, usually best from mid-December to early January. The peak lasts only 2–3 weeks and changes with the weather.'),
 ('Are boats running?', 'Per Vietnamese press: on 1 Dec 2026 authorities ordered unlicensed boats to stop; Hướng Phùng commune is piloting reopening from 4 Dec with life jackets and passenger limits. Rules change quickly, so check the latest notice and the linked articles.'),
 ('Is it safe?', 'Wear a life jacket on the water, never swim or wade among the trees, avoid thunderstorms, and stay on marked paths: Quảng Trị still has unexploded ordnance.'),
 ('Do you sell tours?', 'No. This is an independent information and directions site. It does not sell tours or quote prices.')]
en_body = f'''{nav.replace('href="../#', 'href="#')}<main class="pg"><div class="wrap">
<div class="eyebrow">English · Khe Sanh, Quảng Trị, Vietnam</div><h1>The red<br>maple forest.</h1>
<p class="lead">An independent guide to the Phong Huong (sweet-gum / maple) forest around Rào Quán reservoir: press coverage, Google Maps directions and safety notes. <a href="../">Tiếng Việt</a></p>
<h2>Latest notice (3 Dec 2026)</h2>
<ul><li><b>1 Dec:</b> provincial police and Hướng Phùng authorities ordered unlicensed boats on Rào Quán reservoir to stop (VnExpress, Dân trí).</li>
<li><b>From 4 Dec:</b> a pilot lets boats resume with life jackets and passenger limits (Tuổi Trẻ).</li>
<li><b>Forest status:</b> the forest is under the Hướng Hóa – Đakrông protection forest board; no wading, no SUP, no littering (Tiền Phong).</li></ul>
<p class="cnt">Leaf status ({fd(STATUS['date'])}): about {STATUS['pct']}% of leaves have started to turn. Expected peak: {e(STATUS['best'])}.</p>
<h2>Directions</h2>
<div class="mapbtns"><a class="btn red" href="{L(BEN)}" target="_blank" rel="noopener">From your location</a><a class="btn line" style="color:var(--dem);border-color:var(--dem)" href="{L(BEN,'Đông Hà, Quảng Trị')}" target="_blank" rel="noopener">From Đông Hà</a><a class="btn line" style="color:var(--dem);border-color:var(--dem)" href="{L(BEN,'Huế')}" target="_blank" rel="noopener">From Huế</a><a class="btn line" style="color:var(--dem);border-color:var(--dem)" href="{L(BEN,'Đà Nẵng')}" target="_blank" rel="noopener">From Đà Nẵng</a></div>
<h2>Press coverage</h2><ul>{en_items}</ul><p><a href="../tin-tuc/">All articles (Vietnamese) →</a></p>
<h2>FAQ</h2>{''.join(f'<details><summary>{e(q)}<i>+</i></summary><p>{e(a)}</p></details>' for q, a in faq)}
<p class="note" style="margin-top:30px">Independent site, not an official source. See <a href="../gioi-thieu/">editorial policy</a> (Vietnamese). Map data © OpenStreetMap contributors.</p>
</div></main>{foot}'''
fld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}, ensure_ascii=False)
write('en/index.html', head('Phong Huong red maple forest, Khe Sanh · News, directions, safety', 'Independent English guide to the Phong Huong red-leaf forest at Rào Quán reservoir, Quảng Trị: press coverage, Google Maps directions, boat status and safety.', '/en/', 'en',
  extra=f'<script type="application/ld+json">{fld}</script><link rel="alternate" hreflang="vi" href="{SITE}/"><link rel="alternate" hreflang="en" href="{SITE}/en/">') + en_body + tail % '')

# ---------- feed + sitemap ----------
def rfc(d):
    try: return dt.datetime.fromisoformat(d).strftime('%a, %d %b %Y 00:00:00 +0700')
    except Exception: return ''
rss = ['<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Tin báo chí về rừng phong hương</title>', f'<link>{SITE}/tin-tuc/</link><description>Tổng hợp bài báo chính thống về rừng phong hương hồ Rào Quán, Khe Sanh</description><language>vi</language>']
for a in items[:50]:
    rss.append(f'<item><title>{e(a["title"])}</title><link>{e(a["url"])}</link><guid>{e(a["url"])}</guid><source url="{e(a["url"])}">{e(a.get("outlet",""))}</source><pubDate>{rfc(a.get("date",""))}</pubDate></item>')
rss.append('</channel></rss>')
write('feed.xml', ''.join(rss))
today = dt.date.today().isoformat()
urls = [('/', '1.0', 'daily'), ('/tin-tuc/', '0.9', 'daily'), ('/sa-ban/', '0.8', 'weekly'), ('/gioi-thieu/', '0.5', 'monthly'), ('/en/', '0.6', 'weekly')]
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod><changefreq>{c}</changefreq><priority>{p}</priority></url>\n' for u, p, c in urls) + '</urlset>\n')
print('pages ok:', len(items), 'bài')
