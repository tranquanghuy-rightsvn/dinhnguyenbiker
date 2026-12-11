#!/usr/bin/env python3
"""Generate the ride / bike detail pages (html/<rides|bikes>/<slug>/index.html) from html/index.html.

Header, footer, floating chat buttons and CSS are copied from the homepage so the pages
stay in sync. Edit RIDES below, then run:  python3 scripts/build_rides.py --force --only <slug>[,<slug>...]

⚠ Từ khi có trang quản trị (xem GAS.md), file HTML trong html/ là NGUỒN CHÂN LÝ nội dung: chữ/ảnh
khách sửa qua CMS chỉ nằm trong html/rides/*/index.html, KHÔNG nằm trong RIDES bên dưới. Chạy
script này sẽ GHI ĐÈ mất các chỉnh sửa đó — nên mới bắt buộc --force. Chỉ dùng khi tạo trang
mới, kèm --only <slug> để không đụng trang cũ; sau đó thêm trang vào PAGES của scripts/cms_tag.py
và gas/Code.js rồi chạy  python3 scripts/cms_tag.py  để gắn mốc cho CMS.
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
    dict(slug='join-in-group-ride', title='Join-in Group Ride',
         sub='Ride with fellow travellers and a friendly local guide.',
         eyebrow='Meet new friends on two wheels',
         hero='join-in-group', img='rides/join-in-1.webp', hpos='center 55%', w=1200, h=900,
         alt='Small group of cyclists with their bikes by the trees', pos='center 50%',
         paras=['Travelling solo or as a couple and love meeting new people? Join one of our small-group rides and explore the countryside around Hoi An together with other travellers and a friendly local guide. It is a fun, sociable and great-value way to ride.',
                'We follow quiet back roads through rice paddies, vegetable villages and riverside paths, with stops for local drinks, snacks and plenty of photos along the way.'],
         pics=[('rides/join-in-2.webp', 'Riders enjoying iced coffee together at a local café'),
               ('rides/join-in-3.webp', 'Group of cyclists stopping on a riverside path'),
               ('rides/join-in-4.webp', 'Bikes loaded on a boat back to Hoi An old town'),
               ('rides/join-in-1.webp', 'Small group of cyclists with their bikes by the trees')],
         steps=[('Message us', 'on Zalo or WhatsApp with your date and number of riders.'),
                ('We confirm your spot', '— we let you know which group ride is departing and where to meet.'),
                ('Ride together', 'with fellow travellers and friendly local support the whole way.')],
         ideal='Solo travellers, couples and anyone who enjoys meeting new people.', tourist='Small groups'),
]

BIKES = [
    dict(slug='electric-bikes', sec='bikes', title='Electric Bikes',
         sub='Enjoy every journey with ease.',
         eyebrow='Our bicycles',
         hero='electric-bikes', img='about-ebike.webp', hpos='center 60%', w=550, h=550,
         alt='Two riders with their e-bikes on a quiet forest road', pos='center 50%',
         paras=['The Fiido C11 e-bike is designed for both men and women. It has a lightweight frame, modern features and a stylish design, and its electric pedal assistance makes longer distances, headwinds and small hills feel easy.',
                'It is a great choice if you want to explore further without getting tired — ride out to the rice paddies, the coast or the islands and still arrive fresh and smiling.'],
         h2='What we offer',
         inc=['Fiido C11 e-bikes with pedal assistance', 'Lightweight frame for men and women',
              'Charged and checked before every ride', 'Helmet and lock included',
              'Seat height adjusted to fit you', 'Daily and multi-day rentals'],
         ideal='Couples, relaxed riders and anyone who wants to go further with less effort.', tourist='Cyclists',
         others=['self-guided-ride', 'solo-ride', 'join-in-group-ride']),
    dict(slug='mountain-bikes', sec='bikes', title='Mountain Bikes',
         sub='For adventure and active riders.',
         eyebrow='Our bicycles',
         hero='mountain-bikes', img='rides/mountain-bikes.webp', hpos='center 55%', w=1200, h=900,
         alt='Riders with Trek mountain bikes by a river bridge', pos='center 55%',
         paras=['Trek Marlin mountain bikes are made for adventure and active riders. They are ideal for countryside trails, off-road paths, rural roads and more challenging terrain.',
                'Front suspension and wide, grippy tyres keep you steady and comfortable on bumpy village tracks and dirt paths, so you can ride with confidence wherever the route takes you.'],
         h2='What we offer',
         inc=['Trek Marlin mountain bikes', 'Front suspension and grippy tyres',
              'Checked and serviced before every ride', 'Helmet and lock included',
              'Seat height adjusted to fit you', 'Daily and multi-day rentals'],
         ideal='Active riders, sporty travellers and anyone who loves trails and rougher roads.', tourist='Cyclists',
         others=['private-group-ride', 'solo-ride', 'join-in-group-ride']),
    dict(slug='city-bikes', sec='bikes', title='City Bikes',
         sub='Simple but comfortable, easy to ride.',
         eyebrow='Our bicycles',
         hero='city-bikes-group', img='gallery-forest-road.webp', hpos='center 50%', w=800, h=1000,
         alt='Group of riders with city bikes and baskets, ready to ride', pos='center 55%',
         paras=['The Asama Rainbow is simple, comfortable and easy to ride. It is perfect for exploring Tra Que Vegetable Village, cycling along peaceful country lanes and through the rice fields.',
                'An upright riding position and easy handling make it a relaxed choice for riders of every level — just hop on and enjoy the ride.'],
         h2='What we offer',
         inc=['Asama Rainbow city bikes', 'Upright, comfortable riding position',
              'Easy for beginners and casual riders', 'Helmet and lock included',
              'Seat height adjusted to fit you', 'Daily and multi-day rentals'],
         ideal='Casual riders, beginners and short countryside or village trips.', tourist='Cyclists',
         others=['self-guided-ride', 'private-family-ride', 'join-in-group-ride']),
    dict(slug='gravel-bikes', sec='bikes', title='Gravel Bikes',
         sub='Fast on the road, confident on dirt — ride beyond the pavement.',
         eyebrow='Our bicycles',
         hero='gravel-bikes', img='rides/family-duck-farm.webp', hpos='center 45%', w=1200, h=900,
         alt='Riders with their bikes on a dirt path through the countryside', pos='center 45%',
         paras=['Gravel bikes combine the speed of a road bike with the comfort and grip of a mountain bike. Wider tyres, a relaxed frame and drop handlebars let you cover long distances on smooth roads, then carry on along dirt tracks, sandy village lanes and the paths between the rice fields.',
                'They are a great choice for longer day rides around Hoi An — out to the coast, the lagoons or the foothills — when you want to ride further and explore roads most visitors never see. Every bike is checked and adjusted to fit you before you set off.'],
         h2='What we offer',
         inc=['Gravel bikes in several frame sizes', 'Wide, grippy tyres for dirt and sand', 'Lightweight and fast on the road',
              'Helmet and lock included', 'Seat height adjusted to fit you', 'Daily and multi-day rentals'],
         ideal='Fit riders and road cyclists who want to explore further, on and off the pavement.', tourist='Cyclists',
         pics=[('rides/group-sunset.webp', 'Riders on a quiet coastal road below the mountains'),
               ('rides/join-in-3.webp', 'Small group with their bikes on a dirt track by the river')],
         others=['self-guided-ride', 'private-group-ride', 'join-in-group-ride']),
    dict(slug='other-bikes', sec='bikes', title='Other Bikes',
         sub='Need something different? We will find the right bike for you.',
         eyebrow='Our bicycles',
         hero='other-bikes-road', img='hero/other-bikes-road-1920.webp', hpos='center 60%', w=1920, h=1080,
         alt='Riders with different bikes on a mountain road by the lagoon', pos='center 55%',
         paras=['Besides our e-bikes, mountain bikes, city bikes and gravel bikes, we keep other bicycles for riders with different needs and preferences. Tell us your height, riding experience and the routes you are planning, and we will recommend the right bike.',
                'All of our bikes are regularly serviced and adjusted to fit you before you ride, so you can enjoy the journey with confidence.'],
         h2='What we offer',
         inc=['Tell us what you need — we find the right bike', 'Fitted to your size and riding style',
              'Helmet and lock included', 'Daily and multi-day rentals'],
         ideal='Riders looking for something specific — just ask us.', tourist='Cyclists',
         others=['self-guided-ride', 'join-in-group-ride', 'private-group-ride']),
]
PAGES = RIDES + BIKES
ENQUIRY = ('Send Enquiry', 'Get in touch with us to check availability and receive a customised quote')

PAGE_CSS = '''
/* ===== Ride detail page ===== */
.ride-hero{position:relative;isolation:isolate;overflow:hidden;min-height:calc(100vh - 88px);min-height:calc(100svh - 88px);display:grid;align-items:end;color:#fff;}
.ride-hero-bg,.ride-hero-bg img{position:absolute;inset:0;width:100%;height:100%;z-index:-2}
.ride-hero-bg img{object-fit:cover}
.ride-hero::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(0deg,rgba(12,35,29,.88),rgba(12,35,29,.25) 70%)}
.ride-hero .wrap{position:relative;padding:60px 0 54px}
.ride-hero h1{font-size:clamp(40px,5.94vw,68px);line-height:1.05;margin:10px 0 12px}
.ride-hero p{font-size:23px;max-width:600px;margin:0 0 6px;color:#f1f2eb}
.ride-main{display:grid;grid-template-columns:1fr 340px;gap:60px;align-items:start}.ride-main>*{min-width:0}@media(max-width:900px){.ride-main{grid-template-columns:1fr;gap:36px}.book-box{position:static}}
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
.ride-pics{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:30px 0 0}
.ride-pics img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:3px}
.ride-pics.three{grid-template-columns:repeat(3,1fr)}
.ride-copy>.ride-pics:first-of-type{margin:6px 0 10px}
/* Tour options: photo + key facts, Brief Itinerary folds open on click */
.tours{display:grid;gap:26px}
.tour{background:var(--paper);border:1px solid var(--line);border-radius:4px;overflow:hidden}
.tour-img{display:block;width:100%;height:auto;aspect-ratio:2/1;object-fit:cover}
.tour-body{padding:24px 28px 22px}
.tour-no{font-size:14px;font-weight:800;letter-spacing:.18em;text-transform:uppercase;color:#78956d}
.ride-copy .tour h3{font-size:clamp(25px,2.6vw,30px);line-height:1.2;margin:6px 0 14px}
.tour-meta{list-style:none;margin:0 0 16px;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.tour-meta li{display:flex;align-items:baseline;gap:7px;background:var(--cream);border:1px solid var(--line);border-radius:999px;padding:5px 14px;font-size:17px;line-height:1.4}
.tour-meta span{font-size:13px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.tour-meta b{color:var(--ink)}
.tour-sum{margin:0 0 18px;color:var(--muted);font-size:20px}
.tour-more{border-top:1px solid var(--line)}
.tour-more>summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 0 4px;font-size:16px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--green)}
.tour-more>summary::-webkit-details-marker{display:none}
.tour-more>summary::after{content:"+";flex:none;width:32px;height:32px;border-radius:50%;background:var(--green);color:#fff;display:grid;place-items:center;font-size:24px;line-height:1;font-weight:400;letter-spacing:0;transition:transform .25s ease}
.tour-more[open]>summary::after{content:"−"}
.tour-more>summary:hover{color:#5f8a4e}.tour-more>summary:hover::after{transform:scale(1.12)}
.tour-steps{margin:14px 0 6px 6px;padding-left:24px;border-left:2px solid var(--line);display:grid;gap:14px;animation:tourIn .35s ease}
.ride-copy .tour-steps p{position:relative;margin:0;color:var(--muted);font-size:19px;line-height:1.65}
.tour-steps p::before{content:"";position:absolute;left:-32px;top:.5em;width:12px;height:12px;border-radius:50%;background:var(--paper);border:2.5px solid #78956d}
.tour-steps b{color:var(--ink)}
@keyframes tourIn{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
@media(prefers-reduced-motion:reduce){.tour-steps{animation:none}.tour-more>summary::after{transition:none}}
.other{background:var(--sand)}.other-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px}
.other-card{background:var(--paper);border:1px solid var(--line);display:block;transition:transform .2s ease,box-shadow .2s ease}
.other-card:hover{transform:translateY(-4px);box-shadow:0 14px 30px rgba(20,44,38,.12)}
.other-card img{width:100%;height:180px;object-fit:cover;display:block}
.other-card div{padding:20px 22px}.other-card b{font-size:23px;line-height:1.25;display:block;margin-bottom:4px}.other-card small{color:var(--muted);font-size:18px}
.other-card .more{display:block;margin-top:12px;font-size:16px;font-weight:800;letter-spacing:.14em;color:#5f8a4e}
@media(max-width:760px){.ride-hero{min-height:calc(100svh - 76px - 62px)}.ride-main{grid-template-columns:1fr;gap:36px}.ride-copy ul.check{grid-template-columns:1fr}.tour-body{padding:20px 18px 18px}.tour-meta li{font-size:16px}.tour-sum,.ride-copy .tour-steps p{font-size:18px}.book-box{position:static}.other-grid{grid-template-columns:1fr}.ride-hero p{font-size:21px}}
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
    only = None
    if '--only' in sys.argv:
        only = set(sys.argv[sys.argv.index('--only') + 1].split(','))
    for r in PAGES:
        if only is not None and r['slug'] not in only:
            continue
        sec = r.get('sec', 'rides')
        url = f'{BASE}/{sec}/{r["slug"]}/'
        title = f'{r["title"]} in Hoi An | XE ĐẠP ĐINH NGUYỄN'
        desc = f'{r["title"]} in Hoi An, Vietnam with XE ĐẠP ĐINH NGUYỄN. {r["sub"]} Book on Zalo or WhatsApp.'
        img_url = f'{BASE}/images/{r["img"]}'
        crumb = ('Bikes', BASE + '/#services') if sec == 'bikes' else ('Rides', BASE + '/#rides')
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "TouristTrip", "@id": url + '#trip', "name": r['title'], "description": ' '.join(r['paras']),
             "url": url, "image": img_url, "touristType": r['tourist'],
             "provider": {"@id": BASE + '/#business'},
             "itinerary": {"@type": "Place", "name": "Hoi An countryside, Quang Nam, Vietnam"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + '/'},
                {"@type": "ListItem", "position": 2, "name": crumb[0], "item": crumb[1]},
                {"@type": "ListItem", "position": 3, "name": r['title'], "item": url}]},
            {"@type": "BikeStore", "@id": BASE + '/#business', "name": "XE ĐẠP ĐINH NGUYỄN", "url": BASE + '/',
             "telephone": "+84918776817",
             "address": {"@type": "PostalAddress", "addressLocality": "Hoi An", "addressRegion": "Quang Nam", "addressCountry": "VN"}}]}
        if sec == 'bikes':
            ld["@graph"][0] = {"@type": "Product", "@id": url + '#product', "name": r['title'],
                               "description": ' '.join(r['paras']), "url": url, "image": img_url,
                               "brand": {"@id": BASE + '/#business'}}
        others = [o for o in RIDES if o is not r and o['slug'] in r.get('others', [o['slug']])]
        other_html = '\n'.join(
            f'''    <a class="other-card" href="/rides/{o["slug"]}/"><img src="/images/{o["img"]}" alt="{H.escape(o["alt"])}" width="{o["w"]}" height="{o["h"]}" loading="lazy" style="object-position:{o["pos"]}"><div><b>{o["title"]}</b><small>{o["sub"]}</small><span class="more">VIEW RIDE &rarr;</span></div></a>'''
            for o in others)
        paras = '\n      '.join(f'<p>{p}</p>' for p in r['paras'])
        inc = ''.join(f'<li>{i}</li>' for i in r.get('inc', []))
        base = r.get('hero', r['img'][:-5])
        if sec == 'bikes':
            body = f'''<h2>{r["h2"]}</h2>
    <ul class="check">{inc}</ul>'''
        else:
            steps = r.get('steps', [('Message us', 'on Zalo or WhatsApp with your date and number of riders.'),
                                    ('We plan your ride', '— route, bikes and timing to suit you.'),
                                    ('Enjoy the ride', 'with friendly local support the whole way.')])
            body = '<h2>How it works</h2>\n    <ol class="steps">\n' + '\n'.join(
                f'      <li><span><b>{a}</b> {b}</span></li>' for a, b in steps) + '\n    </ol>'
        if r.get('pics'):
            body += '\n    <div class="ride-pics">' + ''.join(
                f'<img src="/images/{src}" alt="{H.escape(alt)}" width="1200" height="900" loading="lazy">'
                for src, alt in r['pics']) + '</div>'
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
  <div class="eyebrow">{r.get("eyebrow", "Made for life on two wheels")}</div>
  <h1>{r["title"]}</h1>
  <p>{r["sub"]}</p>
</div></section>
<section><div class="wrap ride-main">
  <article class="ride-copy">
      {paras}
    {body}
    <p class="ideal"><b>Ideal for:</b> {r["ideal"]}</p>
  </article>
  <aside class="book-box">
    <h3>{ENQUIRY[0]}</h3>
    <p>{ENQUIRY[1]}</p>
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
  <div class="section-head"><div class="eyebrow">More ways to ride</div><h2>{"Ride with us." if sec == "bikes" else "Explore our other rides."}</h2></div>
  <div class="other-grid">
{other_html}
  </div>
</div></section>
</main>
{footer}
{chat}{loader}</body></html>
'''
        out = os.path.join(SITE, sec, r['slug'])
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
        print('wrote', os.path.relpath(os.path.join(out, 'index.html'), ROOT))


if __name__ == '__main__':
    main()
