"""Собирает сайт из content/pages.json в папку docs/.
Запуск: python3 tools/build.py   (сторонние библиотеки не нужны)"""
import json, re, os, shutil, html, random
D = json.load(open('content/pages.json')); P, L = D['pages'], D['langs']
OUT = 'docs'
UI = {
 'ru': dict(help='Нужна помощь', menu='Меню', close='Закрыть', wa='Откроется WhatsApp с готовым текстом, останется нажать «Отправить».', more='Подробнее', blog='Блог', blogt='Наш блог', where='Где мы', oldname='Отзывы оставлены до смены названия: раньше мы работали как Goldfish Expert.', all='Все услуги', name='Имя', route='Показать маршрут', hours=[['Офис', '10:00 – 18:00, ПН–СБ'], ['Коворкинг', '10:00 – 22:00, ПН–СБ']], privacy=['Политика конфиденциальности', '/politika-konfidencialnosti/'], home='Главная', nf=['Страница улетела', 'Такой страницы нет. Вернитесь на главную или напишите нам.'], resume='Резюме приложите файлом в WhatsApp.', cv='Резюме', svc='Услуга', skip='К содержанию', mail='E-mail'),
 'en': dict(help='Need help', menu='Menu', close='Close', wa='WhatsApp will open with your message ready, just press send.', more='More details', blog='Blog', blogt='Our blog', where='Where we are', oldname='These reviews were left before we changed our name: we used to be Goldfish Expert.', all='All services', name='Name', route='Show route', hours=[['Office', '10:00 – 18:00 Mon–Sat'], ['Coworking', '10:00 – 22:00 Mon–Sat']], privacy=['Privacy policy', '/en/privacy-policy/'], home='Home', nf=['This page floated away', 'There is no such page. Go back home or message us.'], resume='Attach your resume as a file in WhatsApp.', cv='Resume', svc='Service', skip='Skip to content', mail='E-mail'),
 'th': dict(help='ปรึกษาเรา', menu='เมนู', close='ปิด', wa='WhatsApp จะเปิดพร้อมข้อความ กดส่งได้เลย', more='ดูรายละเอียด', blog='บล็อก', blogt='บล็อก', where='ที่ตั้ง', oldname='', all='บริการทั้งหมด', name='ชื่อ', route='ดูเส้นทาง', hours=[], privacy=['นโยบายความเป็นส่วนตัว', '/th/privacy-policy-th/'], home='หน้าแรก', nf=['ไม่พบหน้านี้', 'กลับไปหน้าแรกหรือติดต่อเรา'], resume='แนบเรซูเม่เป็นไฟล์ใน WhatsApp', cv='เรซูเม่', svc='บริการ', skip='ข้ามไปเนื้อหา', mail='E-mail'),
}
ROOT = {'ru': '/', 'en': '/en/', 'th': '/th/'}
MAP = 'https://maps.app.goo.gl/nBMinwDDJKm76ktw7'
SOC = [('whatsapp', 'WhatsApp', 'https://wa.me/66900520052'), ('line', 'LINE', 'https://line.me/R/ti/p/@goldfishconsulting'), ('facebook', 'Facebook', 'https://www.facebook.com/goldfish.expert/'), ('instagram', 'Instagram', 'https://www.instagram.com/goldfish_expert/')]
esc = lambda s: html.escape(s or '', quote=True)

# ---------- смена имени. Почта и ссылки на соцсети остаются рабочими старыми ----------
KEEP = re.compile(r'(?:https?://[^\s"\'<>]*|[\w.]+@goldfish\.expert|@goldfish\w+|facebook\.com/goldfish[\w./]*|instagram\.com/goldfish[\w./]*)', re.I)
def brand(s):
    parts, last, o = [], 0, []
    for m in KEEP.finditer(s): o += [_b(s[last:m.start()]), m[0]]; last = m.end()
    return ''.join(o + [_b(s[last:])])
def _b(s):
    s = re.sub(r'goldfish\.expert', 'spacexpert.pro', s)
    s = re.sub(r'gold ?fish experts?', 'Space Expert', s, flags=re.I)
    s = s.replace('GOLDFISH', 'Space Expert')
    s = re.sub(r'gold ?fish', 'Space Expert', s, flags=re.I)
    return re.sub(r'(?<=\S)- Space Expert$', ' – Space Expert', s) if s.endswith('- Space Expert') and not s.endswith(' - Space Expert') else s
def deep(x):
    if isinstance(x, str): return brand(x)
    if isinstance(x, list): return [deep(i) for i in x]
    if isinstance(x, dict): return x if x.get('t') == 'reviews' else {k: (v if k in ('img', 'src', 'href', 'link', 'bg', 'alt') else deep(v)) for k, v in x.items()}
    return x

# ---------- какие страницы не переносим: пустые статьи и тестовые записи ----------
def empty_post(d): 
    b = d['blocks']; return any(x['t'] == 'posthead' for x in b) and not ''.join(x.get('html', '') for x in b if x['t'] == 'rich')
DROP = {p for p, d in P.items() if empty_post(d)} | {'/en/blog/', '/th/blog-th/'}
FIX = {'/vizovye-uslugi/turisticheskaya-viza-v-pattaye-cena-oformleniya/': '/vizovye-uslugi/turisticheskaya-viza/'}
PAGES = {p: d for p, d in P.items() if p not in DROP}
POSTS = [p for p, d in PAGES.items() if any(x['t'] == 'posthead' for x in d['blocks'])]

IC = {f[:-4]: open('static/icons/' + f).read() for f in os.listdir('static/icons')} if os.path.isdir('static/icons') else {}
def vbox(v): return re.search(r'viewBox="([^"]+)"', v)[1]
def ico(n): return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-{n}"/></svg>'
SPRITE = '<svg hidden><defs>' + ''.join(f'<symbol id="i-{k}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{v}</symbol>' for k, v in dict(
    arrow='<path d="M5 12h14M13 6l6 6-6 6"/>', diag='<path d="M18 6L6 18M6 8v10h10"/>', up='<path d="M12 19V5M6 11l6-6 6 6"/>', right='<path d="M9 6l6 6-6 6"/>', turn='<path d="M6 4v9h12M14 9l4 4-4 4"/>', pinf='<path fill="currentColor" stroke="none" fill-rule="evenodd" d="M12 1.500a8 8 0 0 0-8 8c0 5.500 8 13 8 13s8-7.500 8-13a8 8 0 0 0-8-8zm0 11.300a3.400 3.400 0 1 1 0-6.800 3.400 3.400 0 0 1 0 6.800z"/>', down='<path d="M6 9l6 6 6-6"/>', check='<path d="M5 12.5l4.5 4.5L19 7.5"/>', x='<path d="M6 6l12 12M18 6L6 18"/>',
    pin='<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.700" r="2.500"/>', plus='<path d="M12 5v14M5 12h14"/>', menu='<path d="M4 8h16M4 16h16"/>', left='<path d="M19 12H5M11 6l-6 6 6 6"/>',
    star='<path fill="currentColor" stroke="none" d="M12 2.500l2.900 6.200 6.800.800-5 4.600 1.300 6.700L12 17.500l-6 3.300 1.300-6.700-5-4.600 6.800-.800z"/>').items()) + ''.join(
    f'<symbol id="i-{k}" viewBox="{vbox(v)}" fill="currentColor">{re.search(r"<svg[^>]*>(.*)</svg>", v, re.S)[1]}</symbol>' for k, v in IC.items()) + '</defs></svg>'

class Page:
    def __init__(s, path, d): s.p, s.d, s.lang, s.u = path, d, d['lang'], UI[d['lang']]; s.depth = path.strip('/').count('/') + 1 if path.strip('/') else 0; s.rel = '../' * s.depth
    def url(s, h):
        if not h.startswith('/'): return h
        b, _, f = h.partition('#'); b = FIX.get(b, b)
        if not b.endswith('/'): b += '/'
        if b not in PAGES: MISSING.add((s.p, b)); b = ROOT[s.lang]
        return (s.rel + b[1:] or './') + ('#' + f if f else '')
    def im(s, m):  # картинка из старой медиатеки
        f = 'm/' + re.sub(r'\.\w+$', '', m) + '.webp'; return s.rel + 'img/' + f if os.path.exists('static/img/' + f) else ''
    def rich(s, h):
        h = re.sub(r'<ul><li>\s*(.*?)\s*</li></ul>', lambda m: f'<p>{m[1]}</p>' if '<li>' not in m[1] else m[0], h, flags=re.S)
        h = re.sub(r'href="([^"]*)"', lambda m: f'href="{s.url(m[1])}"' + (' target="_blank" rel="noopener"' if m[1].startswith('http') else ''), h)
        def pic(m):
            u = s.im(m[1]); return f'<img src="{u}" alt="{m[2]}" loading="lazy">' if u else ''
        h = re.sub(r'<img data-m="([^"]*)" alt="([^"]*)">', pic, h)
        return h.replace('<table>', '<div class="tw"><table>').replace('</table>', '</table></div>')
    def btn(s, t, kind='contact', cls='', svc='', ar=False): return f'<button class="btn {cls}" type="button" data-ask="{kind}"' + (f' data-svc="{esc(svc)}"' if svc else '') + f'>{esc(t.replace("→", "").strip())}{ico("arrow") if ar else ""}</button>'
    def link(s, b, cls='', ar=False):
        if b['k'] in ('contact', 'resume'): return s.btn(b['text'], b['k'], cls, ar=ar)
        ext = b['href'].startswith('http'); return f'<a class="btn {cls}" href="{esc(s.url(b["href"]))}"' + (' target="_blank" rel="noopener"' if ext else '') + f'>{esc(b["text"].replace("→", "").strip())}{ico("arrow") if ar else ""}</a>'

MISSING = set()
ACC = json.load(open('content/accents.json'))
def tone(h):
    """Двухцветные заголовки, как на старом сайте: выделенные слова в <em>."""
    k = re.sub(r'\W+', '', html.unescape(re.sub(r'<[^>]+>', '', h))).lower(); return ACC.get(k, h)
MORE = {'ru': 'Показать больше', 'en': 'Show more', 'th': 'ดูเพิ่มเติม'}
KIND = {'kovorking': 'cow', 'coworking': 'cow', 'arenda-ofisov': 'off', 'offices': 'off', 'o-kompanii': 'about', 'about-us': 'about', 'about-us-th': 'about', 'vakansii': 'vac', 'vacancy': 'vac', 'vacancy-th': 'vac', 'kontakty': 'cont', 'contacts': 'cont', 'contacts-th': 'cont'}
def kind(p): return KIND.get(p.strip('/').split('/')[-1], '') if p not in ('/', '/en/', '/th/') else 'home'
def sky(seed, n=30, side=False):
    """Звёзды-плюсики логотипа: три слоя мерцают в разном ритме."""
    r = random.Random(seed); o = ''
    for g in range(3):
        d = ''
        for _ in range(n // 3):
            x, y, k = r.randint(860 if side else 10, 1430), r.randint(20, 580), r.choice([3, 3, 4, 5, 8]); d += f'M{x-k} {y}h{2*k}M{x} {y-k}v{2*k}'
        o += f'<path class="tw{g}" d="{d}"/>'
    return f'<svg class="stars" viewBox="0 0 1440 600" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{o}</svg>'
def stars(seed, n=26, w=0, h=0): return sky(seed, n)
def slider(items, cls, label='', dots=True):
    return f'<div class="sl {cls}" data-sl><button class="ar pv" type="button" aria-label="←">{ico("left")}</button><ul class="tr" tabindex="0" aria-label="{esc(label)}">{items}</ul><button class="ar nx" type="button" aria-label="→">{ico("arrow")}</button>' + ('<div class="dots" aria-hidden="true"></div>' if dots else '') + '</div>'
def fold(pg, inner, n, cls='', mob=False): return f'<div class="fold {cls}{" mob" if mob else ""}" data-fold="{n}">{inner}<button class="btn wt foldb" type="button">{MORE[pg.lang]}</button></div>'
def trustpill(pg, t):
    if not t: return ''
    return f'<div class="tpill"><span class="tav">' + ''.join(f'<img src="{pg.rel}img/t{i}.webp" alt="" width="40" height="40">' for i in range(1, 5)) + f'</span><span><small>{esc(t[0])}:</small><b>{esc(t[1])}</b></span><span class="tg"><img src="{pg.rel}img/google.svg" alt="Google" width="24" height="24"><b>5.0</b>{ico("star")}</span></div>'
def pbg(pg, n):
    mob = f'{n}-mob' if n != 'other-services-2' else 'other-services-mob-2'; mob = mob.replace('driver-bg-pc-mob', 'driver-bg-mob')
    m = f'<source media="(max-width:700px)" srcset="{pg.rel}img/h-{mob}.webp">' if os.path.exists(f'static/img/h-{mob}.webp') else ''
    return f'<div class="hbg"><picture>{m}<img src="{pg.rel}img/h-{n}.webp" alt="" fetchpriority="high"></picture></div>'
def hero(pg, title, sub='', lines=(), cta='', tr='', photo='', mascot='', small=False, cls='', side=''):
    """Первый экран. photo: фото на весь экран; без него короткая синяя шапка, как на страницах «О компании» и «Контакты»."""
    act = (cta if cta.startswith('<') else pg.btn(cta, 'contact', 'lt', ar=True)) if cta else ''
    m = f'<img class="hmas" src="{pg.rel}img/{mascot}.webp" alt="">' if mascot else ''
    li = ''.join(f'<div class="hl l{i}">{x}</div>' for i, x in enumerate(lines))
    if small or not photo:
        return f'<section class="hero short {cls}">{sky(title, 24, True)}<div class="w"><h1 data-split>{title}</h1>' + (f'<p class="hs">{sub}</p>' if sub else '') + li + act + f'</div>{m}</section>'
    return f'<section class="hero photo {cls}">{pbg(pg, photo)}{sky(title, 24, True)}{m}<div class="w"><h1 data-split>{title}</h1><div class="hm">' + (f'<p class="hs">{sub}</p>' if sub else '') + li + f'</div><div class="ha">{act}{trustpill(pg, trust(tr))}</div>{side}</div></section>'
def trust(t):
    m = re.match(r'(.*?):?\s*((?:\d[\d+]*).*?)\s*(5\.0)?$', t or ''); return m and (m[1], re.sub(r'\s*5\.0$', '', m[2]))

def sections(pg, blocks):
    cur, out = dict(h='', k='', items=[]), []
    def push():
        if cur['h'] or cur['items']: out.append(cur)
    for b in blocks:
        if b['t'] == 'h' and b['l'] == 2: push(); cur = dict(h=tone(b['html']), k=b['k'], items=[]); continue
        if b['t'] == 'flags': push(); out.append(dict(h='', k='', items=[b])); cur = dict(h='', k='', items=[]); continue
        cur['items'].append(b)
    push(); return out
def G(s, t): return [x for x in s['items'] if x['t'] == t]
def sec(cls, inner, deco='', id=''): return f'<section class="sec {cls}"{f" id={id}" if id else ""}>{deco}<div class="w">{inner}</div></section>'
def h2(s, c=''): return f'<h2 data-split{f" class={c}" if c else ""}>{s["h"]}</h2>' if s['h'] else ''

def r_flags(pg, b):
    c = lambda n, f: '<li>' + (f'<img src="{pg.rel}img/flags/{f}" alt="" width="32" height="24">' if f and os.path.exists('static/img/flags/' + f) else '') + f'{esc(n)}</li>'
    it = [c(*x) for x in b['items']]; half = (len(it) + 1) // 2; rows = [it[:half], it[half:]] if len(it) > 11 else [it, it[::-1]]
    def row(r, cl): k = ''.join(r * (1 if len(r) > 9 else 2)); return f'<div class="mq {cl}"><ul>{k}</ul><ul aria-hidden="true">{k}</ul></div>'
    return f'<section class="flags">{row(rows[0], "")}{row(rows[1], "rv")}</section>'
def grate(pg, r, btn=True): return f'<div class="grate"><img src="{pg.rel}img/google.svg" alt="" width="28" height="28"><span><b>{r["num"]} {ico("star")}</b>{esc(r["text"])}</span>' + (f'<a class="btn wt" href="{esc(r["link"])}" target="_blank" rel="noopener">{esc(r["cta"])}</a>' if btn and r['cta'] else '') + '</div>'
def ncard(i, t, x, cls=''): return f'<li class="nc {cls}"><div class="nt"><span>{i:02d}</span>{ico("diag")}</div><h3>{t}</h3><p>{x}</p></li>'
def r_why(pg, s):
    r, w, c, tx = G(s, 'rating'), G(s, 'why')[0], G(s, 'counter'), G(s, 'rich')
    cards = ''.join(ncard(i, esc(a), t) for i, (a, t) in enumerate(w['items'], 1))
    st = ''.join(f'<div class="st s{i}"><div><b>{esc(x["pre"])}<span data-count="{x["num"]}">{int(x["num"] or 0):,}'.replace(',', '\u00a0') + f'</span>{esc(x["suf"])}</b><small>{esc(x["label"])}</small></div>' + (f'<div class="stt" data-r>{pg.rich(tx[i]["html"])}</div>' if i < len(tx) else '') + '</div>' for i, x in enumerate(c))
    return sec('tint why', f'<div class="top">{h2(s)}{grate(pg, r[0]) if r else ""}</div>{slider(cards, "five", re.sub("<[^>]+>", "", s["h"]))}<div class="stats">{st}</div>')
def r_prices(pg, s):
    b = G(s, 'prices')[0]; o = ''
    for n, i in enumerate(b['items']):
        pr = esc(i['price']); num = re.fullmatch(r'[\d\s.,]+', i['price'] or '')
        o += f'<li class="price"><div class="strip">{sky("p%d" % n, 21)}</div><div class="pb"><h3>{esc(i["title"])}</h3><div class="ptag">' + (f'<span>{i["text"]}</span>' if i['text'] else '') + f'</div><p class="days">{esc(i["days"])}</p><p class="sum">{"฿ " if num else ""}{pr}</p>' + pg.btn(i['btn'], 'price', 'ol', i['title']) + (f'<details class="pd"><summary>{esc(re.sub(r"[.…]+$", "", i["more"] or pg.u["more"]))} {ico("down")}</summary><div class="rt">{pg.rich(i["details"])}</div></details>' if i['details'] else '') + '</div></li>'
    return sec('soft prs', f'{h2(s)}{slider(o, "four", re.sub("<[^>]+>", "", s["h"]))}', id='price')
def r_compare(pg, s):
    b = G(s, 'compare')[0]; sub = next((x['html'] for x in G(s, 'h')), ''); ct = next((x['items'] for x in G(s, 'ctas')), [])
    o = ''.join(f'<details class="acc"{" open" if n == 0 else ""}><summary><i>{n+1}</i><h3>{esc(i["title"])}</h3>{ico("diag")}</summary><div class="ab"><div class="cr no"><b>{esc(i["lp"])}</b><ul>' + ''.join(f'<li><i>{ico("x")}</i><span>{x}</span></li>' for x in i['p']) + f'</ul></div><div class="cr yes"><b>{esc(i["ls"])}</b><ul>' + ''.join(f'<li><i>{ico("check")}</i><span>{x}</span></li>' for x in i['s']) + '</ul></div></div></details>' for n, i in enumerate(b['items']))
    bt = ''.join(pg.btn(t, 'contact', '' if n == 0 else 'wt', ar=n == 0) for n, t in enumerate(ct))
    return sec('tint cmp', f'<div class="two"><div class="cl"><div class="stick">{h2(s)}' + (f'<p class="easy" data-r><i>{ico("check")}</i>{sub}</p>' if sub else '') + f'<div class="br" data-r>{bt}</div></div><img class="cmas" src="{pg.rel}img/point.webp" alt="" loading="lazy" data-float></div>{fold(pg, o, 6, "accs")}</div>')
def r_benefits(pg, s):
    b = G(s, 'benefits')[0]
    o = ''.join(f'<details class="bn"><summary><h3>{esc(a)}</h3><i>{ico("check")}</i><span>{pg.u["more"]} {ico("down")}</span></summary><div class="rt">{pg.rich(t)}</div></details>' for a, t in b['items'])
    return sec('soft bens', h2(s) + fold(pg, o, 5, 'bgrid', True))
def r_guar(pg, s):
    b = G(s, 'guarantee')[0]; T = L[pg.lang]['guarantee']; n = len(b['tabs'])
    tabs = ''.join(f'<button role="tab" type="button" id="gt{i}" aria-controls="gp{i}" aria-selected="{"true" if i == 0 else "false"}"><span>{esc(t)}</span></button>' for i, t in enumerate(b['tabs']))
    ps = ''.join(f'<div class="gp" role="tabpanel" id="gp{i}" aria-labelledby="gt{i}"{"" if i == 0 else " hidden"}><h3>{esc(a)}</h3><div class="gq">{ico("quotes")}<p>{esc(t)}</p></div><b class="gn" aria-hidden="true">{i+1:02d}</b></div>' for i, (a, t) in enumerate(T[:n]))
    return sec('blue gua', f'{h2(s, "ctr")}<div data-tabs><div class="tl" role="tablist">{tabs}</div><div class="gps">{ps}</div><div class="gar"><button class="ar pv" type="button" aria-label="←">{ico("left")}</button><button class="ar nx" type="button" aria-label="→">{ico("arrow")}</button></div></div>', sky('g', 36))
def r_steps(pg, s):
    b = G(s, 'steps')[0]
    return sec('white stp', h2(s) + slider(''.join(ncard(i, esc(a), t, 'tn') for i, (a, t) in enumerate(b['items'], 1)), 'steps' + (' wrap' if len(b['items']) > 4 else ''), re.sub('<[^>]+>', '', s['h'])))
def r_faq(pg, s):
    b = G(s, 'faq')[0]; q = {'ru': 'В', 'en': 'Q', 'th': 'Q'}[pg.lang]
    o = ''.join(f'<details class="acc"{" open" if n == 0 else ""}><summary><i>{q}</i><h3>{esc(a)}</h3>{ico("down")}</summary><div class="ab fa">{ico("turn")}<div class="rt">{pg.rich(t)}</div></div></details>' for n, (a, t) in enumerate(b['items']))
    return sec('tint faqs', h2(s, 'ctr') + fold(pg, o, 4, 'accs narrow'))
def r_reviews(pg, s):
    b = G(s, 'reviews')[0]; a = next(iter(G(s, 'a')), None); r = G(s, 'rating'); o = ''
    for i in b['items']:
        u = pg.im(i['img']) if i['img'] else ''
        o += f'<li><div class="rq">{ico("quotes")}<p>{i["text"]}</p></div><div class="who">' + (f'<img src="{u}" alt="" width="54" height="54" loading="lazy">' if u else f'<i>{esc(i["name"][:1])}</i>') + f'<div><b>{esc(i["name"])}</b><span>{ico("star") * 5} {esc(i["rate"])}</span></div></div></li>'
    ex = f'<a class="btn" href="{esc(a["href"])}" target="_blank" rel="noopener">{esc(a["text"])}</a>' if a else ''
    nt = f'<p class="old">{pg.u["oldname"]}</p>' if pg.u['oldname'] else ''
    return sec('soft rev', f'<div class="two"><div class="rl">{h2(s)}{nt}<div class="br rb" data-r>{ex}{grate(pg, r[0], False) if r else ""}</div></div>{slider(o, "one", re.sub("<[^>]+>", "", s["h"]), False)}</div>')
def r_links(pg, s):
    b = G(s, 'links')[0]; d = any(x[2] for x in b['items'])
    return sec('soft lks', h2(s, 'ctr') + f'<ul class="chips2{" dsc" if d else ""}">' + ''.join(f'<li data-r><a href="{pg.url(h)}"><b>{esc(t)}</b>' + (f'<span>{esc(x)}</span>{ico("arrow")}' if x else '') + '</a></li>' for t, h, x in b['items']) + '</ul>')
def r_grid(pg, s):
    o = ''
    for n, i in enumerate(G(s, 'grid')[0]['items']):
        t = f'<a href="{pg.url(i["href"])}">{esc(i["title"])}</a>' if i['href'] and i['href'] != '#' else esc(i['title'])
        li = ''.join(f'<li><a href="{pg.url(h)}">{ico("right")}{esc(x)}</a></li>' for x, h in i['items'])
        rnd = f'<button type="button" class="up" aria-label="{esc(i["title"])}">{ico("up")}</button>' if li else (f'<a class="up" href="{pg.url(i["href"])}" tabindex="-1" aria-hidden="true">{ico("up")}</a>' if i['href'] != '#' else '')
        o += f'<li class="tile{"" if li else " solo"}" data-r><img src="{pg.rel}img/dir-{n % 6 + 1}.webp" alt="" loading="lazy"><div class="tp"><div class="th"><h3>{t}</h3>{rnd}</div>' + (f'<div class="tx"><ul>{li}</ul></div>' if li else '') + '</div></li>'
    return sec('dark dir', f'{h2(s)}<ul class="tiles">{o}</ul>', sky('d', 30))
def r_cta(pg, s):
    tx = ''.join(pg.rich(x['html']) if x['t'] == 'rich' else f'<p>{x["html"]}</p>' for x in s['items'] if x['t'] in ('rich', 'h')); a = ''.join(pg.link(x, '', ar=True) for x in G(s, 'a') if x['text'])
    return sec('tint cta', f'{h2(s, "ctr")}<div class="ctx" data-r>{tx}</div><div class="br" data-r>{a}</div>', f'<img class="cm1" src="{pg.rel}img/wave.webp" alt="" loading="lazy" data-float><img class="cm2" src="{pg.rel}img/point.webp" alt="" loading="lazy" data-float>')
def r_map(pg, ls):
    return f'<section class="map"><picture><source media="(max-width:700px)" srcset="{pg.rel}img/map-mob.webp"><img class="mbg" src="{pg.rel}img/map.webp" alt="" loading="lazy"></picture><div class="mc"><img src="{pg.rel}img/logo-white.svg" alt="Space Expert" width="210" height="40"><span class="pin">{ico("pinf")}</span><a class="btn lt" href="{MAP}" target="_blank" rel="noopener">{esc(ls[0])}</a>' + (f'<a class="ad" href="{MAP}" target="_blank" rel="noopener">{esc(ls[1])}</a>' if len(ls) > 1 else '') + '</div></section>'
def r_form(pg, s):
    b = G(s, 'form')[0]; info, fh = [], ''; its = [x for x in s['items'] if x['t'] != 'form']
    for n, x in enumerate(its):
        if x['t'] == 'h':
            nx = its[n + 1] if n + 1 < len(its) else None
            if n >= len(its) - 2: fh = f'<h3>{x["html"]}</h3>' + (pg.rich(its[n + 1]['html']) if nx else ''); break
            info.append(f'<h3>{x["html"]}</h3>' + (socials() if nx and nx['t'] == 'h' else ''))
        elif x['t'] == 'rich': info[-1] += pg.rich(x['html'])
        elif x['t'] == 'a': info[-1] += f'<p><a href="{esc(x["href"])}">{esc(x["text"])}</a></p>'
    f = b['fields']; T = [('name', 'text', 'name'), ('email', 'email', 'email'), ('phone', 'tel', 'tel')]
    fl = ''.join(f'<label class="fl"><input name="{a}" type="{t}" autocomplete="{ac}" placeholder=" "{" required" if i == 0 else ""}><span>{esc(f[i])}</span></label>' for i, (a, t, ac) in enumerate(T)) + f'<label class="fl"><textarea name="msg" rows="2" placeholder=" " required></textarea><span>{esc(f[3])}</span></label>'
    return sec('soft frm', f'<div class="two"><div>{h2(s)}<div class="info rt">' + ''.join(f'<div data-r>{x}</div>' for x in info) + f'</div></div><form class="card" data-wa data-r>{fh}{fl}<label class="ck"><input type="checkbox" name="meet" value="{esc(b["meet"])}"><span>{esc(b["meet"])}</span></label><button class="btn">{esc(b["send"].replace("→", "").strip())}{ico("arrow")}</button><p class="fine">{pg.u["wa"]}</p></form></div>', id='contact')
def socials(): return '<ul class="soc">' + ''.join(f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{ico(k + "-logo")}</a></li>' for k, n, u in SOC) + '</ul>'

# ---------- страницы компании ----------
FIC = {'cow': ['wifi-high', 'desk', 'car-simple', 'security-camera', 'fork-knife', 'couch', 'gavel', 'broom'], 'off': ['ruler', 'map-pin', 'car-simple', 'security-camera', 'armchair', 'wifi-high', 'snowflake', 'broom', 'lightning', 'file-text']}
FIM = {'cow': ['lobby', 'kitchen'], 'off': ['m/2025__07__gf-rent-office-image-1', 'm/2025__07__photo-carousel-04', 'm/2025__07__photo-carousel-06'], 'about': ['h-gf-about-us-image-1', 'h-gf-about-us-image-2']}
def r_feats(pg, k, fs, at=0, flip=False, ims=None):
    o, step = '', 4 if k in ('cow', 'off') else 2
    for c in range(0, len(fs), step):
        ch = fs[c:c + step]; n = at + c // step; im = (ims or FIM.get(k, ['h-gf-about-us-image-1', 'h-gf-about-us-image-2'])); im = im[n % len(im)]; left = (n % 2 == 0) != flip
        cards = ''.join(f'<li class="fc" data-r><div class="nt">' + (ico(FIC[k][(c + i) % len(FIC[k])]) if k in FIC else '<span></span>') + f'{ico("diag")}</div><h3>{esc(f["title"])}</h3><p>{f["text"]}</p></li>' for i, f in enumerate(ch))
        pic = f'<div class="fp" data-r><img src="{pg.rel}img/{im}.webp" alt="" loading="lazy"></div>'
        o += f'<div class="fx{" big" if len(ch) < 3 else ""}{"" if left else " rgt"}">{pic}<ul>{cards}</ul></div>'
    return o
def r_gallery(pg, b):
    ims = [pg.im(i) for i in dict.fromkeys(b['items']) if pg.im(i)]
    return slider(''.join(f'<li><img src="{u}" alt="" loading="lazy"></li>' for u in ims), 'gal', 'Фото' if pg.lang == 'ru' else 'Photo', False)
def r_team(pg, s):
    o, first = '', True
    per = lambda i: f'<li><img src="{pg.im(i["img"])}" alt="" loading="lazy"><b>{esc(i["name"])}</b><span>{esc(i["role"])}</span></li>'
    gr = []
    for b in s['items']:
        if b['t'] == 'h': gr.append([b['html'], []])
        elif b['t'] == 'person' and gr: gr[-1][1].append(b)
        elif b['t'] == 'team' and gr: gr[-1][1] += b['items']
    for t, ps in gr: o += f'<div class="tg2"><h3>{t}</h3><ul class="{"big" if first else ""}">' + ''.join(map(per, ps)) + '</ul></div>'; first = False
    tx = ''.join(pg.rich(b['html']) for b in s['items'] if b['t'] == 'rich')
    return sec('tint team', f'<div class="two"><div class="stick">{h2(s)}<div class="rt mu" data-r>{tx}</div></div>{fold(pg, o, 3, "tms")}</div>')
def r_banner(pg, s):
    return sec('tint', f'<div class="ban"><img src="{pg.rel}img/meeting.webp" alt="" loading="lazy" data-par>{h2(s)}' + ''.join(f'<p>{b["html"]}</p>' for b in G(s, 'h')) + ''.join(pg.link(b, 'wt', ar=True) for b in G(s, 'a')) + '</div>')
def r_split(pg, s, im):
    return sec('soft spl', f'<div class="two mid"><div>{h2(s)}<div class="rt mu" data-r>' + ''.join(pg.rich(b['html']) for b in G(s, 'rich')) + '</div>' + ''.join(f'<p class="pr1">{b["html"]}</p>' for b in G(s, 'h')) + ''.join(pg.link(b, 'wide', ar=True) for b in G(s, 'a')) + f'</div><div class="fp" data-r><img src="{pg.rel}img/{im}.webp" alt="" loading="lazy"></div></div>')
def r_vac(pg, s):
    i = next((n for n, b in enumerate(s['items']) if b['t'] == 'h'), len(s['items'])); v, rest = s['items'][:i], s['items'][i:]; ics = ['handshake', 'scales', 'gavel', 'calculator', 'file-text', 'users-three', 'headset']
    vs = [b for b in v if b['t'] == 'vacancy']; ics = [ics[0], ics[3], ics[6]] if len(vs) == 3 else ics
    o = ''.join(f'<li data-r><div class="vh"><span class="vi">{ico(ics[n % len(ics)])}</span><div><p class="meta"><span>{ico("map-pin")}{esc(b["meta"][0])}</span><span>{ico("briefcase")}{esc(b["meta"][1])}</span></p><h3>{esc(b["title"])}</h3></div></div><p>{b["text"]}</p><div class="br"><a class="btn sm" href="{pg.url(b["href"])}">{esc(b["cta"].replace("→", "").strip())}{ico("arrow")}</a>{pg.btn(b["resume"], "resume", "ol sm", b["title"])}</div></li>' for n, b in enumerate(vs))
    r = sec('tint vacs', f'<div class="nrw">{h2(s)}' + ''.join(pg.rich(b['html']) for b in v if b['t'] == 'rich') + f'<ul>{o}</ul></div>', id='vacancy')
    if rest:
        rs = [b for b in rest if b['t'] == 'rich']
        r += sec('tint intern', f'<div class="inb"><img src="{pg.rel}img/h-gf-vacancy-stajirovka-bg.webp" alt="" loading="lazy"><div class="rt">{sky("i", 24)}<h2 data-split>{rest[0]["html"]}</h2>' + ''.join(pg.rich(b['html']) for b in rs[:-1]) + (f'<div class="nb">{ico("airplane-tilt")}{pg.rich(rs[-1]["html"])}</div>' if rs else '') + '</div></div>')
    return r
def r_apply(pg, s):
    hs, rs = G(s, 'h'), G(s, 'rich'); its = [f'<p class="ap" data-r>{b["html"]}</p>' for b in hs[1:]]
    r = sec('tint apl', h2(s, 'ctr') + f'<p class="big">{hs[0]["html"]}</p>' + '<span class="cn" aria-hidden="true"></span>'.join(its) + '<div class="br">' + ''.join(pg.link(b, '', ar=True) for b in G(s, 'a')) + '</div>')
    return r + (r_words(pg, rs) if rs else '')
def r_words(pg, rs): return sec('tint wrds', f'<div class="wb">{sky("w", 30, True)}<img class="wl" src="{pg.rel}img/logo-white.svg" alt="Space Expert" width="190" height="36">' + ''.join(pg.rich(b['html']) for b in rs) + f'<img class="wm" src="{pg.rel}img/wave.webp" alt="" loading="lazy" data-float></div>')
def r_vacancy(pg, bl):
    lab = bl[0]['html'] if bl[0]['l'] == 5 else ''; t = next(b['html'] for b in bl if b['t'] == 'h' and b['l'] == 1); me = next((b['items'] for b in bl if b['t'] == 'meta'), []); a = [b for b in bl if b['t'] == 'a']; rs = [b for b in bl if b['t'] == 'rich']
    m = ''.join(f'<li>{ico(i)}{esc(x)}</li>' for i, x in zip(('map-pin', 'briefcase'), me))
    r = f'<section class="hero hcard vone">{sky(t, 20, True)}<div class="w"><div class="hc">{pbg(pg, "gf-vacancy-header-bg")}<p class="lab">{lab}</p><h1 data-split>{t}</h1><ul class="mt">{m}</ul>{pg.link(a[0], "lt", ar=True) if a else ""}</div></div></section>'
    side = f'<aside class="pinc">{ico("push-pin")}{pg.rich(rs[1]["html"])}{pg.link(a[1], "wide", ar=True) if len(a) > 1 else ""}</aside>' if len(rs) > 1 else ''
    return r + sec('tint vbody', f'<div class="vb"><article class="rt">{pg.rich(rs[0]["html"])}</article>{side}</div>') + (r_words(pg, rs[2:]) if len(rs) > 2 else '')
def r_generic(pg, s, k, st):
    """Разделы без своего шаблона: заголовок, тексты, карточки."""
    o, buf = [h2(s)], []
    def flush():
        if buf: o.append(r_feats(pg, k, list(buf), st['f'], k == 'about')); st['f'] += (len(buf) + 3) // 4 if k in ('cow', 'off') else 1; buf.clear()
    for b in s['items']:
        t = b['t']
        if t == 'feature': buf.append(b); continue
        flush()
        if t == 'h': o.append(f'<h3 class="gh">{b["html"]}</h3>')
        elif t == 'rich': o.append(f'<div class="rt">{pg.rich(b["html"])}</div>')
        elif t == 'p': o.append(f'<p>{b["html"]}</p>')
        elif t == 'gallery': o.append(r_gallery(pg, b))
        elif t == 'a' and b['text']: o.append(f'<div class="br">{pg.link(b, ar=True)}</div>')
    flush(); st['n'] += 1
    has = any(b['t'] == 'gallery' for b in s['items'])
    return sec(('tint' if st['n'] % 2 else 'soft') + (' gen gl' if has else ' gen'), ''.join(o)) if len(''.join(o)) else ''

def render(pg):
    k = kind(pg.p); raw = deep(pg.d['blocks']); maps = [b['text'] for b in raw if b['t'] == 'a' and 'maps.app' in b['href']]
    bl = [b for b in raw if not (b['t'] == 'a' and ('maps.app' in b['href'] or b['k'] == 'icon')) and b['t'] != 'img']; mp = r_map(pg, maps) if maps else ''
    if bl and bl[0]['t'] == 'posthead': return post(pg, bl)
    if all(b['t'] in ('rich', 'h', 'p') for b in bl):
        h = ''.join(pg.rich(b['html']) if b['t'] != 'h' else f'<h{b["l"]}>{b["html"]}</h{b["l"]}>' for b in bl); m = re.search(r'<h1>(.*?)</h1>', h); t = m[1] if m else esc(pg.d['title'])
        return hero(pg, t, small=True) + f'<section class="sec soft"><article class="w art rt">{h.replace(m[0], "") if m else h}</article></section>' + mp
    if any(b['t'] == 'meta' for b in bl): return r_vacancy(pg, bl) + mp
    if bl[0]['t'] == 'hero':
        b = bl.pop(0); n = re.sub(r'\.\w+$', '', (pg.d.get('bg') or 'visa-services').split('__')[-1]); n = n if os.path.exists(f'static/img/h-{n}.webp') else 'visa-services'
        out = hero(pg, esc(b['title']), esc(b['sub']), [esc(x) for x in b['lines']], b['cta'], b['trust'] + ' 5.0', n)
    else:
        i = next((n for n, b in enumerate(bl) if (b['t'] not in ('h', 'rich', 'a', 'trust', 'p')) or (b['t'] == 'h' and b['l'] == 2 and n > 1) or (b['t'] == 'rich' and '<h3' in b['html'])), len(bl))
        hd, bl = bl[:i], bl[i:]; t = next(b['html'] for b in hd if b['t'] == 'h' and b['l'] == 1); hs = [b for b in hd if b['t'] == 'h' and b['l'] != 1]
        ls = [pg.rich(b['html']) for b in hd if b['t'] == 'rich']; ls = [re.sub(r'^<p>(.*)</p>$', r'\1', x.strip(), flags=re.S) for x in ls]
        a = next((b for b in hd if b['t'] == 'a'), None); tr = next((b['text'] for b in hd if b['t'] == 'trust'), ''); at = pg.link(a, 'lt', ar=True) if a else ''
        if k == 'home': out = hero(pg, t, hs[0]['html'] if hs else '', ls, at, tr, 'home_banner2', 'passport', cls='home')
        elif k == 'cow':
            pr = next((b['html'] for b in hs if b['l'] == 5), ''); sb = next((b['html'] for b in hs if b['l'] != 5), ''); out = hero(pg, t, sb, ls, '', '', 'main-screen-photo', cls='low', side=f'<div class="hside"><p>{pr}</p>{at}</div>')
        elif k == 'vac':
            out = f'<section class="hero hcard">{sky("v", 20, True)}<div class="w"><div class="hc">{pbg(pg, "gf-vacancy-header-bg")}<h1 data-split>{t}</h1><p class="hs">{ls[0]}</p>{at}<div class="pinc">{ico("push-pin")}<div class="rt">{"".join(x if x.startswith("<") else f"<p>{x}</p>" for x in ls[1:])}</div></div></div></div></section>'
        elif mp or k: out = hero(pg, t, ' · '.join(b['html'] for b in hs if b['html'] != t), ls, at.replace('btn lt', 'btn wt'), '', '', {'cont': 'wave', 'about': '', 'off': 'point'}.get(k, ''), True, 'k-' + (k or 'x'))
        else: out = hero(pg, t, ' · '.join(b['html'] for b in hs if b['html'] != t), ls, at, tr, 'visa-services')
    if k == 'cont': out += mp; mp = ''
    st = dict(f=0, n=0)
    R = [('why', r_why), ('prices', r_prices), ('compare', r_compare), ('benefits', r_benefits), ('guarantee', r_guar), ('steps', r_steps), ('faq', r_faq), ('reviews', r_reviews), ('links', r_links), ('grid', r_grid), ('form', r_form), ('vacancy', r_vac), ('team', r_team)]
    for s in sections(pg, bl):
        T = {b['t'] for b in s['items']}
        if T == {'flags'}: out += r_flags(pg, s['items'][0]); continue
        f = next((f for n, f in R if n in T), None)
        if f: out += f(pg, s)
        elif k == 'vac': out += r_apply(pg, s)
        elif k in ('cow', 'off') and s['h'] and T == {'h', 'a'}: out += r_banner(pg, s)
        elif k == 'cow' and s['h'] and 'a' in T: out += r_split(pg, s, 'm/2025__07__photo-carousel-01')
        elif s['h'] and 'a' in T and T <= {'rich', 'a', 'h'} and len(G(s, 'h')) < 2: out += r_cta(pg, s)
        else: out += r_generic(pg, s, k, st)
    return out + mp
def post(pg, bl):
    h = bl[0]; body = ''.join(pg.rich(b['html']) for b in bl if b['t'] == 'rich'); u = pg.im(h['img'])
    other = ''.join(f'<li><a href="{pg.url(p)}"><b>{esc(P[p]["blocks"][0]["title"])}</b>{ico("arrow")}</a></li>' for p in POSTS if p != pg.p and P[p]['lang'] == pg.lang)
    return hero(pg, esc(h['title']), esc(h['date']), small=True) + f'<section class="sec soft"><article class="w art rt">' + (f'<img class="cov" src="{u}" alt="">' if u else '') + body + '</article>' + (f'<div class="w art"><ul class="links one">{other}</ul></div>' if other else '') + '</section>'
def blog(pg):
    b = deep(pg.d['blocks']); lead = pg.rich(b[1]['html'])
    o = ''.join(f'<li><a href="{pg.url(p)}"><img src="{pg.im(P[p]["blocks"][0]["img"])}" alt="" loading="lazy"><span>{esc(P[p]["blocks"][0]["date"])}</span><b>{esc(P[p]["blocks"][0]["title"])}</b></a></li>' for p in POSTS if P[p]['lang'] == pg.lang)
    return hero(pg, b[0]['html'], '', [re.sub('</?p>', '', lead)], mascot='point', small=True) + f'<section class="sec soft"><div class="w"><ul class="posts">{o}</ul></div></section>'

# ---------- партнёрская программа: разметка и тексты из content, вид из partner.css ----------
CM = {'#4137F3': '#1834ED', '#1D1D35': '#05070F', '#E9E8FB': '#E8ECFF', '#C9C6F7': '#B9C4FF', '#E4E4EE': '#E1E5F2'}
def partner(pg):
    h = pg.d['partner']; h = re.sub(r'(<img[^>]*alt=")[^"]*(")', lambda m: m[0], h)
    o, last = [], 0
    for m in re.finditer(r'<[^>]+>', h):
        o += [brand(h[last:m.start()]), re.sub(r'((?:alt|aria-label|placeholder|title)=)("[^"]*"|\'[^\']*\')', lambda x: x[1] + brand(x[2]), m[0])]; last = m.end()
    h = ''.join(o) + brand(h[last:])
    for a, b in CM.items(): h = re.sub(a, b, h, flags=re.I)
    h = re.sub(r'<img[^>]*gf-favicon[^>]*>', f'<img src="{pg.rel}img/mark-blue.svg" alt="" style="width:22px;height:22px;object-fit:contain">', h)
    h = re.sub(r'<svg(?=[^>]*viewbox="0 0 24 24")[^>]*>(?:(?!</svg>).)*?M12 22c0-5.*?</svg>', f'<img src="{pg.rel}img/mark-blue.svg" alt="" style="width:20px">', h, flags=re.S)
    MAS = {'sp1': 'wave', 'sp2': 'point', 'sp8': 'peek', 'kit1': 'passport', 'kit2': 'wave', 'kit3b': 'point', 'kit4b': 'wave', 'kit5b': 'peek'}
    def pic(m):
        k = re.search(r'r4-(\w+?)-', m[0])[1]
        if k == 'final': return f'<img src="{pg.rel}img/p-final.webp" alt="" loading="lazy">'
        f = f'p-{pg.lang}-{k[2:]}.webp'
        if k.startswith('sp') and os.path.exists('static/img/' + f): return f'<img src="{pg.rel}img/{f}" alt="{re.search(chr(97)+"lt=(.)(.*?)"+chr(92)+"1", m[0])[2]}" loading="lazy">'
        return f'<span class="mas">{stars(k, 16, 600, 400)}<img src="{pg.rel}img/{MAS[k]}.webp" alt="" loading="lazy"></span>'
    h = re.sub(r'<img[^>]*src="P/[^>]*>', pic, h)
    h = re.sub(r'href="(/[^"]*)"', lambda m: f'href="{pg.url(m[1])}"', h)
    h = re.sub(r'(<form[^>]*id="su-form".*?)(</form>)', lambda m: f'{m[1]}<p class="fine">{pg.u["wa"]}</p>{m[2]}', h, flags=re.S)
    return f'<div class="pt">{h}</div>'

def menu(pg):
    def li(it, d=0):
        t, h, sub = it; t = esc(brand(t))
        if d == 0:
            if not sub: return f'<li><a href="{pg.url(h)}">{t}</a></li>'
            return f'<li class="has"><button type="button" aria-expanded="false">{t} {ico("down")}</button><div class="mega{" sm" if not any(x[2] for x in sub) else ""}"><ul>' + ''.join(li(x, 1) for x in sub) + '</ul></div></li>'
        a = f'<a href="{pg.url(h)}">{t}</a>' if h != '#' else f'<span>{t}</span>'
        return f'<li>{a}' + ('<ul>' + ''.join(li(x, d + 1) for x in sub) + '</ul>' if sub else '') + '</li>'
    return '<ul class="nav">' + ''.join(li(x) for x in L[pg.lang]['menu']) + '</ul>'
def dialog(pg):
    q = L[pg.lang]['popup']; n = [i for i, x in enumerate(q) if x == q[0]]; a, b, c = q[n[0]:n[1]], q[n[1]:n[2]], q[n[2]:]
    way = ''.join(f'<label><input type="radio" name="way" value="{w}"{" checked" if i == 0 else ""}><span>{w}</span></label>' for i, w in enumerate(('WhatsApp', 'Telegram', 'LINE', 'Facebook')))
    return f'''<dialog id="ask"><form data-wa method="dialog"><button class="dx" type="button" data-close aria-label="{pg.u['close']}">{ico('x')}</button><h2>{esc(a[0])}</h2>
<label data-for="price"><span>{esc(b[8])}</span><input name="svc"></label><label><span>{esc(a[1])}</span><input name="name" autocomplete="name" required></label>
<fieldset><legend>{esc(a[2])}</legend><div class="way">{way}</div></fieldset><label><span data-ways='{json.dumps(WAYS[pg.lang], ensure_ascii=False)}'>{esc(a[7])}</span><input name="phone" required></label>
<label data-for="price"><span>{esc(b[9])}</span><textarea name="docs" rows="2"></textarea></label><label data-for="contact resume"><span>{esc(a[8])}</span><textarea name="msg" rows="3"></textarea></label>
<p class="fine" data-for="resume">{pg.u['resume']}</p><button class="btn">{esc(a[9].replace('→', '').strip())}</button><p class="fine">{pg.u['wa']}<br>{esc(a[10])}</p></form></dialog>'''
WAYS = {'ru': ['Введите номер телефона', 'Введите номер телефона или id пользователя', 'Введите номер телефона или id пользователя', 'Вставьте ссылку или укажите id пользователя'], 'en': ['Enter phone number', 'Enter phone number or user id', 'Enter phone number or user id', 'Paste a link or specify user id'], 'th': ['กรอกหมายเลขโทรศัพท์', 'กรอกหมายเลขโทรศัพท์หรือ ID ผู้ใช้', 'กรอกหมายเลขโทรศัพท์หรือ ID ผู้ใช้', 'วางลิงก์หรือระบุ ID ผู้ใช้']}
def layout(pg, body):
    d, u, l = pg.d, pg.u, L[pg.lang]; t = esc(brand(d['title'])); ds = esc(brand(d['desc'])); r = pg.rel; part = 'partner' in d
    alt = {k: d['alt'].get(k) if d['alt'].get(k) in PAGES else ROOT[k] for k in ROOT}; alt[pg.lang] = pg.p
    lang = '<div class="lang">' + ''.join(f'<a href="{pg.url(alt[k])}" hreflang="{k}"{" aria-current=true" if k == pg.lang else ""}>{k.upper()}</a>' for k in ('ru', 'en', 'th')) + '</div>'
    hl = ''.join(f'<link rel="alternate" hreflang="{k}" href="{pg.url(v)}">' for k, v in alt.items() if v == pg.p or d['alt'].get(k) == v)
    ft = l['foot'] + ([[u['blog'], '/nash-blog/']] if pg.lang == 'ru' else []); half = 4 if False else next((i for i, x in enumerate(ft) if re.search('kompanii|about', x[1])), 6)
    fl = lambda xs: '<ul>' + ''.join(f'<li><a href="{pg.url(h)}">{esc(brand(x))}</a></li>' for x, h in xs) + '</ul>'
    pr = u['privacy']; prv = f'<a href="{pg.url(pr[1])}">{pr[0]}</a>' if pr[1] in PAGES else ''
    return f'''<!DOCTYPE html>
<html lang="{pg.lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><meta name="description" content="{ds}"><meta name="robots" content="noindex">
<meta property="og:title" content="{t}"><meta property="og:description" content="{ds}"><meta property="og:image" content="https://xyaro-adm.github.io/space-expert-site/img/og.jpg"><meta name="theme-color" content="#000">
<link rel="icon" href="{r}img/favicon.svg" type="image/svg+xml">{hl}<link rel="preload" href="{r}fonts/inter-{'cyrillic' if pg.lang == 'ru' else 'latin-opsz-normal'}.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{r}css/site.css"><script>document.documentElement.classList.add('js')</script>{f'<link rel="stylesheet" href="{r}css/partner.css"><link rel="stylesheet" href="{r}css/partner-layout.css">' if part else ''}</head>
<body class="{"part" if part else ""}">{SPRITE}<a class="skip" href="#main">{u['skip']}</a>
<header class="top"><div class="w"><a class="logo" href="{pg.url(ROOT[pg.lang])}"><img src="{r}img/logo-white.svg" alt="Space Expert" width="188" height="36"></a><nav id="nav" aria-label="{u['menu']}">{menu(pg)}</nav>{lang}<button class="btn sm" type="button" data-ask="contact">{u['help']}</button><button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="{u['menu']}">{ico('menu')}{ico('x')}</button></div></header>
<main id="main">{body}</main>
<footer>{sky('f', 24)}<div class="w"><div class="fg"><div><img src="{r}img/logo-white.svg" alt="Space Expert" width="294" height="56" loading="lazy"><p>{esc(l['footp'][0])}</p></div><div><h3>{esc(l['foothead'][0])}</h3>{fl(ft[:half])}</div><div><h3>{esc(l['foothead'][1])}</h3>{fl(ft[half:])}</div><div><h3>{esc(l['foothead'][2])}</h3><a class="tel" href="tel:+66900520052">+66 9 0052 0052</a><p>{esc(l['footp'][1])}</p>{socials()}</div></div>
<div class="fb"><span>Space Expert © 2026</span>{prv}</div></div></footer>
<a class="fab" href="https://wa.me/66900520052" target="_blank" rel="noopener" aria-label="WhatsApp">{ico('whatsapp-logo')}</a>{dialog(pg)}<script src="{r}js/site.js" defer></script>{f'<script src="{r}js/partner.js" defer></script>' if part else ''}</body></html>'''

def main():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    shutil.copytree('static', OUT, ignore=shutil.ignore_patterns('icons', '.DS_Store'))
    for p, d in PAGES.items():
        pg = Page(p, d); body = partner(pg) if 'partner' in d else blog(pg) if p == '/nash-blog/' else render(pg)
        f = OUT + p + 'index.html'; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(layout(pg, body))
    pg = Page('/', dict(P['/'], alt={})); pg.rel = '/space-expert-site/'; n = UI['ru']['nf']
    open(OUT + '/404.html', 'w').write(layout(pg, hero(pg, n[0], n[1], cta=f'<a class="btn lt" href="/space-expert-site/">{UI["ru"]["home"]}</a>', mascot='point', small=True, cls='nf')))
    open(OUT + '/.nojekyll', 'w').close(); open(OUT + '/robots.txt', 'w').write('User-agent: *\nDisallow: /\n')
    print(len(PAGES), 'страниц; пропущены:', len(DROP)); print('ссылки без страницы:', sorted(MISSING)[:20])
if __name__ == '__main__': main()
