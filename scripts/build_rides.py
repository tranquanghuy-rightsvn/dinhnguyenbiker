#!/usr/bin/env python3
"""Generate the ride detail pages (html/rides/<slug>/index.html) from html/index.html.

Header, footer, floating chat buttons and CSS are copied from the homepage so the pages
stay in sync. Edit RIDES below, then run:  python3 scripts/build_rides.py --force

⚠ Từ khi có trang quản trị (xem GAS.md), file HTML trong html/ là NGUỒN CHÂN LÝ nội dung: chữ/ảnh
khách sửa qua CMS chỉ nằm trong html/rides/*/index.html, KHÔNG nằm trong RIDES bên dưới. Chạy
script này sẽ GHI ĐÈ mất các chỉnh sửa đó — nên mới bắt buộc --force. Chỉ dùng khi tạo trang
ride mới; sau đó chạy  python3 scripts/cms_tag.py  để gắn mốc cho CMS.
"""
import html as H, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'html')
BASE = 'https://www.xedapdinhnguyen.com'
ZALO = 'https://zalo.me/0918776817'
WA = 'https://wa.me/84854645129'

RIDES = [
    dict(slug='private-family-ride', title='Private Family Ride',
         sub='Relaxed, safe rides for parents and kids of all ages.',
         img='gallery-family-group.webp', hpos='center 50%', w=1200, h=900, alt='Family cycling group with their bicycles', pos='center 40%',
         paras=['A gentle, private ride designed around your family. We choose quiet village lanes and flat countryside roads away from traffic, so everyone — from young children to grandparents — can enjoy Hoi An at a comfortable pace.',
                'Your local guide rides with you the whole way, sharing stories about rice farming, village life and local food, with plenty of stops for photos, drinks and rest.'],
         inc=['Child seats, kids\' bikes and helmets in all sizes', 'Flat, quiet routes chosen for safety',
              'Flexible stops for snacks, photos and rest', 'Hotel pick-up and drop-off of bikes on request'],
         ideal='Families with children, multi-generation trips and first-time riders.', tourist='Families'),
    dict(slug='private-group-ride', title='Private Group Ride',
         sub='Your own guide and route for friends, teams and clubs.',
         img='gallery-rice-field-group.webp', hpos='center 55%', w=800, h=1067, alt='Cycling group stopping beside the rice fields', pos='center 48%',
         paras=['Cycle together with your friends, colleagues or club on a ride that is reserved only for your group. We plan the route, pace and stops around what your group wants to see — rice paddies, riverside paths, craft villages or the coast.',
                'We supply matched, well-maintained bikes for everyone and a local guide to lead the way, so you can focus on enjoying the ride together.'],
         inc=['Private guide and route reserved for your group', 'Quality bikes and helmets for every rider',
              'Routes tailored to your group\'s fitness and interests', 'Support for hotels, tour operators and events'],
         ideal='Groups of friends, corporate teams, cycling clubs and tour groups.', tourist='Groups'),
    dict(slug='solo-ride', title='Solo Ride',
         sub='One-to-one guided riding at exactly your pace.',
         img='gallery-palm-road.webp', hpos='center 45%', w=1200, h=730, alt='Cycling down a palm-lined country lane near Hoi An', pos='center 45%',
         paras=['Travelling alone? Ride one-to-one with a local guide who knows the back roads around Hoi An. Go slow and take in the scenery, or pick up the pace on longer countryside loops — the ride is entirely yours.',
                'It is an easy way to explore safely, meet local people and discover places you would not find on your own.'],
         inc=['Your own local guide, one-to-one', 'Pace and distance set by you',
              'Hidden lanes, villages and viewpoints', 'Bike fitted to your size and riding style'],
         ideal='Solo travellers and riders who want a personal, flexible experience.', tourist='Solo travellers'),
    dict(slug='self-guided-ride', title='Self-Guided Ride',
         sub='Quality bikes and local tips — explore on your own.',
         img='gallery-ebike-couple.webp', hpos='center 55%', w=1200, h=952, alt='Couple on e-bikes by the green rice paddies', pos='center 45%',
         paras=['Prefer to explore independently? Rent a quality bicycle or e-bike from us and set off at your own pace. Before you go, we share our favourite routes, maps and local tips so you can find the best of Hoi An\'s countryside with confidence.',
                'If you need anything along the way, our team is just a Zalo or WhatsApp message away.'],
         inc=['Bicycles and e-bikes in good condition, with helmet and lock', 'Suggested routes and offline map tips',
              'Help and support by Zalo or WhatsApp', 'Daily and multi-day rentals'],
         ideal='Independent travellers, couples and confident riders.', tourist='Independent travellers'),
]

PAGE_CSS = '''
/* ===== Ride detail page ===== */
.ride-hero{position:relative;isolation:isolate;overflow:hidden;min-height:calc(100vh - 88px);min-height:calc(100svh - 88px);display:grid;align-items:end;color:#fff;}
.ride-hero-bg,.ride-hero-bg img{position:absolute;inset:0;width:100%;height:100%;z-index:-2}
.ride-hero-bg img{object-fit:cover}
.ride-hero::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(0deg,rgba(12,35,29,.88),rgba(12,35,29,.25) 70%)}
.ride-hero .wrap{position:relative;padding:60px 0 54px}
.ride-hero h1{font-size:clamp(40px,5.94vw,68px);line-height:1.05;margin:10px 0 12px}
.ride-hero p{font-size:23px;max-width:600px;margin:0 0 6px;color:#f1f2eb}
.ride-main{display:grid;grid-template-columns:1fr 340px;gap:60px;align-items:start}
.ride-copy>p{color:var(--muted);font-size:22px;margin:0 0 16px}
.ride-copy h2{font-size:clamp(29px,3.30vw,33px);margin:36px 0 14px}
.ride-copy ul.check{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:1fr 1fr;gap:12px}
.ride-copy ul.check li{background:var(--paper);border:1px solid var(--line);padding:14px 16px 14px 44px;position:relative;font-size:20px}
.ride-copy ul.check li::before{content:"";position:absolute;left:16px;top:18px;width:14px;height:8px;border-left:2.5px solid #5f8a4e;border-bottom:2.5px solid #5f8a4e;transform:rotate(-45deg)}
.ride-copy .ideal{margin-top:28px;background:var(--sand);border-left:3px solid #78956d;padding:18px 22px;color:var(--ink)}
.steps{counter-reset:s;list-style:none;padding:0;margin:0;display:grid;gap:12px}
.steps li{counter-increment:s;display:flex;gap:16px;align-items:flex-start;color:var(--muted)}
.steps li::before{content:counter(s);flex:none;width:32px;height:32px;border-radius:50%;background:var(--green);color:#fff;font-weight:800;display:grid;place-items:center;font-size:18px}
.steps b{color:var(--ink)}
.book-box{position:sticky;top:112px;background:var(--paper);border:1px solid var(--line);padding:28px}
.book-box h3{margin:0 0 6px;font-size:26px}.book-box p{margin:0 0 16px;color:var(--muted);font-size:18px}
.book-box .btn{display:flex;justify-content:center;margin:0 0 10px}
.book-box dl{margin:18px 0 0;padding-top:16px;border-top:1px solid var(--line);font-size:18px}
.book-box dt{font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);font-weight:700;margin-top:10px}
.book-box dd{margin:2px 0 0;font-weight:700}.book-box dd a:hover{color:#78956d}
.other{background:var(--sand)}.other-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.other-card{background:var(--paper);border:1px solid var(--line);display:block;transition:transform .2s ease,box-shadow .2s ease}
.other-card:hover{transform:translateY(-4px);box-shadow:0 14px 30px rgba(20,44,38,.12)}
.other-card img{width:100%;height:200px;object-fit:cover;display:block}
.other-card div{padding:20px 22px}.other-card b{font-size:25px;display:block;margin-bottom:4px}.other-card small{color:var(--muted);font-size:18px}
.other-card .more{display:block;margin-top:12px;font-size:16px;font-weight:800;letter-spacing:.14em;color:#5f8a4e}
@media(max-width:760px){.ride-hero{min-height:calc(100svh - 76px - 62px)}.ride-main{grid-template-columns:1fr;gap:36px}.ride-copy ul.check{grid-template-columns:1fr}.book-box{position:static}.other-grid{grid-template-columns:1fr}.ride-hero p{font-size:21px}}
'''


def grab(src, start, end):
    a = src.index(start)
    return src[a:src.index(end, a) + len(end)]


def absolutize(fragment):
    fragment = fragment.replace('src="images/', 'src="/images/').replace('href="images/', 'href="/images/')
    fragment = fragment.replace('href="#home"', 'href="/"')
    return re.sub(r'href="#(about|services|rides|gallery|partners|contact)"', r'href="/#\1"', fragment)


def main():
    if '--force' not in sys.argv:
        sys.exit('Script này ghi đè html/rides/*/index.html (mất chỉnh sửa từ trang quản trị). '
                 'Đọc docstring đầu file; chắc chắn thì chạy lại với --force.')
    home = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
    style = grab(home, '<style>', '</style>').replace('</style>', PAGE_CSS + '</style>')
    style = style.replace("url('images/", "url('/images/")
    header = absolutize(grab(home, '<header>', '</header>'))
    footer = absolutize(grab(home, '<footer>', '</footer>'))
    chat = grab(home, '<div class="chat-float"', '</div>\n')
    loader = grab(home, '<script>/* trang quản trị', '</script>\n')
    for r in RIDES:
        url = f'{BASE}/rides/{r["slug"]}/'
        title = f'{r["title"]} in Hoi An | XE ĐẠP ĐINH NGUYỄN'
        desc = f'{r["title"]} in Hoi An, Vietnam with XE ĐẠP ĐINH NGUYỄN. {r["sub"]} Book on Zalo or WhatsApp.'
        img_url = f'{BASE}/images/{r["img"]}'
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "TouristTrip", "@id": url + '#trip', "name": r['title'], "description": ' '.join(r['paras']),
             "url": url, "image": img_url, "touristType": r['tourist'],
             "provider": {"@id": BASE + '/#business'},
             "itinerary": {"@type": "Place", "name": "Hoi An countryside, Quang Nam, Vietnam"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + '/'},
                {"@type": "ListItem", "position": 2, "name": "Rides", "item": BASE + '/#rides'},
                {"@type": "ListItem", "position": 3, "name": r['title'], "item": url}]},
            {"@type": "BikeStore", "@id": BASE + '/#business', "name": "XE ĐẠP ĐINH NGUYỄN", "url": BASE + '/',
             "telephone": "+84918776817",
             "address": {"@type": "PostalAddress", "addressLocality": "Hoi An", "addressRegion": "Quang Nam", "addressCountry": "VN"}}]}
        others = [o for o in RIDES if o is not r]
        other_html = '\n'.join(
            f'''    <a class="other-card" href="/rides/{o["slug"]}/"><img src="/images/{o["img"]}" alt="{H.escape(o["alt"])}" width="{o["w"]}" height="{o["h"]}" loading="lazy" style="object-position:{o["pos"]}"><div><b>{o["title"]}</b><small>{o["sub"]}</small><span class="more">VIEW RIDE &rarr;</span></div></a>'''
            for o in others)
        paras = '\n      '.join(f'<p>{p}</p>' for p in r['paras'])
        inc = ''.join(f'<li>{i}</li>' for i in r['inc'])
        base = r['img'][:-5]
        page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{H.escape(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#315b49">
<meta name="format-detection" content="telephone=no">
<meta property="og:type" content="article">
<meta property="og:site_name" content="XE ĐẠP ĐINH NGUYỄN">
<meta property="og:locale" content="en_US">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{H.escape(desc)}">
<meta property="og:image" content="{BASE}/images/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{H.escape(desc)}">
<meta name="twitter:image" content="{BASE}/images/og-image.jpg">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
{style}
</head>
<body>
{header}
<main>
<section class="ride-hero"><picture class="ride-hero-bg"><source media="(max-width: 760px)" srcset="/images/hero/{base}-m.webp"><img src="/images/hero/{base}-1920.webp" srcset="/images/hero/{base}-1920.webp 1920w, /images/hero/{base}.webp 2560w" sizes="100vw" alt="{H.escape(r["alt"])}" width="1920" height="1080" fetchpriority="high" style="object-position:{r["hpos"]}"></picture><div class="wrap">
  <div class="eyebrow">Made for life on two wheels</div>
  <h1>{r["title"]}</h1>
  <p>{r["sub"]}</p>
</div></section>
<section><div class="wrap ride-main">
  <article class="ride-copy">
      {paras}
    <h2>How it works</h2>
    <ol class="steps">
      <li><span><b>Message us</b> on Zalo or WhatsApp with your date and number of riders.</span></li>
      <li><span><b>We plan your ride</b> — route, bikes and timing to suit you.</span></li>
      <li><span><b>Enjoy the ride</b> with friendly local support the whole way.</span></li>
    </ol>
    <p class="ideal"><b>Ideal for:</b> {r["ideal"]}</p>
  </article>
  <aside class="book-box">
    <h3>Book this ride</h3>
    <p>Your ride. Your pace. Our support. Message us for availability and a quote.</p>
    <a class="btn zalo" href="{ZALO}" target="_blank" rel="noopener">CHAT ON ZALO</a>
    <a class="btn wa" href="{WA}" target="_blank" rel="noopener">CHAT ON WHATSAPP</a>
    <a class="btn" href="mailto:hello@xedapdinhnguyen.com">EMAIL US</a>
    <dl>
      <dt>Phone / Zalo</dt><dd><a href="tel:+84918776817">0918 776 817</a> · <a href="tel:+84935345034">0935 345 034</a></dd>
      <dt>WhatsApp</dt><dd><a href="{WA}" target="_blank" rel="noopener">+84 854 645 129</a></dd>
      <dt>Opening hours</dt><dd>Mon – Sun: 7:00 – 19:00</dd>
    </dl>
  </aside>
</div></section>
<section class="other"><div class="wrap">
  <div class="section-head"><div class="eyebrow">More ways to ride</div><h2>Explore our other rides.</h2></div>
  <div class="other-grid">
{other_html}
  </div>
</div></section>
</main>
{footer}
{chat}{loader}</body></html>
'''
        out = os.path.join(SITE, 'rides', r['slug'])
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
        print('wrote', os.path.relpath(os.path.join(out, 'index.html'), ROOT))


if __name__ == '__main__':
    main()
