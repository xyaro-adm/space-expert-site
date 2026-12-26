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
    s = re.sub(r'gold ?fish expert(?= CRM)?', 'Space Expert', s, flags=re.I)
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
    arrow='<path d="M5 12h14M13 6l6 6-6 6"/>', down='<path d="M6 9l6 6 6-6"/>', check='<path d="M5 12.5l4.5 4.5L19 7.5"/>', x='<path d="M6 6l12 12M18 6L6 18"/>',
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
    def btn(s, t, kind='contact', cls='', svc=''): return f'<button class="btn {cls}" type="button" data-ask="{kind}"' + (f' data-svc="{esc(svc)}"' if svc else '') + f'>{esc(t.replace("→", "").strip())}</button>'
    def link(s, b, cls=''):
        if b['k'] in ('contact', 'resume'): return s.btn(b['text'], b['k'], cls)
        ext = b['href'].startswith('http'); return f'<a class="btn {cls}" href="{esc(s.url(b["href"]))}"' + (' target="_blank" rel="noopener"' if ext else '') + f'>{esc(b["text"])}</a>'

MISSING = set()
def head2(h, sub='', extra=''): return f'<div class="sh"><h2>{h}</h2>' + (f'<p class="sub">{sub}</p>' if sub else '') + extra + '</div>' if h else ''
def stars(seed, n=26, w=1200, h=600):
    r = random.Random(seed); o = ''
    for _ in range(n):
        x, y, k = r.randint(10, w), r.randint(10, h), r.choice([3, 3, 4, 5, 7])
        if x < w * .62 and h * .06 < y < h * .94: x = w - r.randint(10, int(w * .36))
        o += f'M{x-k} {y}h{2*k}M{x} {y-k}v{2*k}'
    return f'<svg class="stars" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path d="{o}" stroke="currentColor" stroke-width="2" fill="none"/></svg>'
def trust(t):
    m = re.match(r'(.*?):?\s*((?:\d[\d+]*).*?)\s*(5\.0)?$', t or ''); return m and (m[1], re.sub(r'\s*5\.0$', '', m[2]))
def hero(pg, title, sub='', lines=(), cta='', tr='', photo='', mascot='passport', kind='contact', small=False):
    t = trust(tr); chips = ''
    if t: chips = f'<ul class="proof"><li><b>{esc(t[1])}</b><span>{esc(t[0])}</span></li><li><b>5.0 {ico("star")}</b><span>Google</span></li></ul>'
    pic = f'<div class="hp"><img class="ph" src="{photo}" alt=""><img class="peek" src="{pg.rel}img/peek.webp" alt="" width="1000" height="765"></div>' if photo else f'<div class="hm"><img src="{pg.rel}img/{mascot}.webp" alt=""></div>' if mascot else ''
    return f'<section class="hero{" small" if small else ""}{" nopic" if not pic else ""}"><div class="sky" style="background-image:url({pg.rel}img/planet.webp)"></div>{stars(title)}<div class="w hg"><div class="ht"><h1>{title}</h1>' + (f'<p class="hs">{sub}</p>' if sub else '') + ''.join(f'<div class="hl">{x}</div>' for x in lines) + (cta if cta.startswith('<') else pg.btn(cta, kind, 'lt') if cta else '') + chips + f'</div>{pic}</div></section>'

def sections(pg, blocks):
    """Делит поток блоков на разделы: новый раздел с каждого заголовка второго уровня."""
    cur, out = dict(h='', k='', items=[]), []
    def push():
        nonlocal cur
        if cur['h'] or cur['items']: out.append(cur)
    for b in blocks:
        if b['t'] == 'h' and b['l'] == 2: push(); cur = dict(h=b['html'], k=b['k'], items=[]); continue
        if b['t'] == 'flags': push(); out.append(dict(h='', k='', items=[b])); cur = dict(h='', k='', items=[]); continue
        cur['items'].append(b)
    push(); return out

def r_flags(pg, b):
    o = ''.join(f'<li>' + (f'<img src="{pg.rel}img/flags/{f}" alt="" width="28" height="20" loading="lazy">' if f and os.path.exists('static/img/flags/' + f) else '') + f'{esc(n)}</li>' for n, f in b['items'])
    return f'<div class="flags"><ul>{o}</ul><ul aria-hidden="true">{o}</ul></div>'
def r_why(pg, s):
    g = lambda t: [x for x in s['items'] if x['t'] == t]
    r, w, c, tx = g('rating'), g('why')[0], g('counter'), g('rich')
    rt = f'<a class="rate" href="{esc(r[0]["link"])}" target="_blank" rel="noopener"><b>{r[0]["num"]} {ico("star")}</b><span>{esc(r[0]["text"])}</span><em>{esc(r[0]["cta"])} {ico("arrow")}</em></a>' if r else ''
    li = ''.join(f'<li><h3>{esc(a)}</h3><p>{t}</p></li>' for a, t in w['items'])
    nums = ''.join(f'<div class="num {"blue" if i else "dark"}">{stars(i, 14, 600, 360) if i else ""}<b>{esc(x["pre"])}{int(x["num"] or 0):,}'.replace(',', ' ') + f'{esc(x["suf"])}</b><span>{esc(x["label"])}</span>' + (pg.rich(tx[i]['html']) if i < len(tx) else '') + '</div>' for i, x in enumerate(c))
    return f'<section class="sec"><div class="w">{head2(s["h"], "", rt)}<ul class="why">{li}</ul><div class="nums">{nums}</div></div></section>'
def r_prices(pg, s):
    b = next(x for x in s['items'] if x['t'] == 'prices'); o = ''
    for i in b['items']:
        pr = esc(i['price']); num = re.fullmatch(r'[\d\s.,]+', i['price'] or '')
        o += f'<li class="price"><div class="pt"><h3>{esc(i["title"])}</h3>' + (f'<p>{i["text"]}</p>' if i['text'] else '') + '</div>' + (f'<p class="days">{esc(i["days"])}</p>' if i['days'] else '') + (f'<p class="sum{"" if num else " txt"}">{pr}{" ฿" if num else ""}</p>' if pr else '') + pg.btn(i['btn'], 'price', 'ol', i['title']) + (f'<details><summary>{esc(i["more"] or pg.u["more"])} {ico("down")}</summary><div class="rt">{pg.rich(i["details"])}</div></details>' if i['details'] else '') + '</li>'
    return f'<section class="sec soft" id="price"><div class="w">{head2(s["h"])}<ul class="prices">{o}</ul></div></section>'
def r_compare(pg, s):
    b = next(x for x in s['items'] if x['t'] == 'compare'); sub = next((x['html'] for x in s['items'] if x['t'] == 'h'), ''); ct = next((x['items'] for x in s['items'] if x['t'] == 'ctas'), [])
    o = ''.join(f'<details class="cmp"{" open" if n == 0 else ""}><summary><h3>{esc(i["title"])}</h3>{ico("plus")}</summary><div class="cb"><div class="no"><b>{esc(i["lp"])}</b><ul>' + ''.join(f'<li>{ico("x")}<span>{x}</span></li>' for x in i['p']) + f'</ul></div><div class="yes"><b>{esc(i["ls"])}</b><ul>' + ''.join(f'<li>{ico("check")}<span>{x}</span></li>' for x in i['s']) + '</ul></div></div></details>' for n, i in enumerate(b['items']))
    bt = ''.join(pg.btn(t, 'contact', '' if n == 0 else 'ol') for n, t in enumerate(ct))
    return f'<section class="sec"><div class="w two"><div class="stick"><h2>{s["h"]}</h2><p class="blue-l">{sub}</p><div class="br">{bt}</div></div><div>{o}</div></div></section>'
def r_benefits(pg, s):
    b = next(x for x in s['items'] if x['t'] == 'benefits')
    return f'<section class="sec soft"><div class="w">{head2(s["h"])}<ul class="ben">' + ''.join(f'<li><h3>{esc(a)}</h3><div class="rt">{pg.rich(t)}</div></li>' for a, t in b['items']) + '</ul></div></section>'
def r_guar(pg, s):
    b = next(x for x in s['items'] if x['t'] == 'guarantee'); G = L[pg.lang]['guarantee']
    return f'<section class="sec blue">{stars("g")}<div class="w">{head2(s["h"])}<div class="tabs" data-tabs><div class="tl" role="tablist">' + ''.join(f'<button role="tab" type="button" id="gt{i}" aria-controls="gp{i}" aria-selected="{"true" if i == 0 else "false"}">{esc(t)}</button>' for i, t in enumerate(b['tabs'])) + '</div>' + ''.join(f'<div role="tabpanel" id="gp{i}" aria-labelledby="gt{i}"{"" if i == 0 else " hidden"}><h3>{esc(a)}</h3><p>{esc(t)}</p></div>' for i, (a, t) in enumerate(G)) + '</div></div></section>'
def r_steps(pg, s):
    b = next(x for x in s['items'] if x['t'] == 'steps')
    return f'<section class="sec"><div class="w">{head2(s["h"])}<ol class="steps">' + ''.join(f'<li><h3>{esc(a)}</h3><p>{t}</p></li>' for a, t in b['items']) + '</ol></div></section>'
def r_faq(pg, s):
    b = next(x for x in s['items'] if x['t'] == 'faq')
    return f'<section class="sec soft"><div class="w two"><div class="stick"><h2>{s["h"]}</h2></div><div>' + ''.join(f'<details class="fq"><summary><h3>{esc(a)}</h3>{ico("plus")}</summary><div class="rt">{pg.rich(t)}</div></details>' for a, t in b['items']) + '</div></div></section>'
def r_reviews(pg, s):
    b = next(x for x in s['items'] if x['t'] == 'reviews'); a = next((x for x in s['items'] if x['t'] == 'a'), None); o = ''
    for i in b['items']:
        u = pg.im(i['img']) if i['img'] else ''
        o += f'<li><p>{i["text"]}</p><div class="who">' + (f'<img src="{u}" alt="" width="44" height="44" loading="lazy">' if u else f'<i>{esc(i["name"][:1])}</i>') + f'<b>{esc(i["name"])}</b><span>{esc(i["rate"])} {ico("star")}</span></div></li>'
    ex = f'<a class="btn ol" href="{esc(a["href"])}" target="_blank" rel="noopener">{esc(a["text"])}</a>' if a else ''
    return f'<section class="sec"><div class="w">{head2(s["h"], pg.u["oldname"], ex)}</div><ul class="revs" tabindex="0" aria-label="{esc(re.sub("<[^>]+>", "", s["h"]))}">{o}</ul></section>'
def r_links(pg, s):
    b = next(x for x in s['items'] if x['t'] == 'links')
    return f'<section class="sec lk"><div class="w">{head2(s["h"])}<ul class="links">' + ''.join(f'<li><a href="{pg.url(h)}"><b>{esc(t)}</b>' + (f'<span>{esc(d)}</span>' if d else '') + f'{ico("arrow")}</a></li>' for t, h, d in b['items']) + '</ul></div></section>'
def r_grid(pg, s):
    b = next(x for x in s['items'] if x['t'] == 'grid'); six = pg.lang != 'th' and len(b['items']) == 6; o = ''
    for n, i in enumerate(b['items']):
        ph = f'<img src="{pg.rel}img/m/2025__05__gs-services-img-{[1, 2, 4, 3, 5, 6][n]}.webp" alt="" loading="lazy">' if six else ''
        t = f'<a href="{pg.url(i["href"])}">{esc(i["title"])} {ico("arrow")}</a>' if i['href'] and i['href'] != '#' else esc(i['title'])
        o += f'<li>{ph}<div><h3>{t}</h3>' + ('<ul>' + ''.join(f'<li><a href="{pg.url(h)}">{esc(x)}</a></li>' for x, h in i['items']) + '</ul>' if i['items'] else '') + '</div></li>'
    return f'<section class="sec soft"><div class="w">{head2(s["h"])}<ul class="grid{"" if six else " np"}">{o}</ul></div></section>'
def r_cta(pg, s, m):
    tx = ''.join(pg.rich(x['html']) if x['t'] == 'rich' else f'<p class="big">{x["html"]}</p>' for x in s['items'] if x['t'] in ('rich', 'h')); a = ''.join(pg.link(x, 'wt') for x in s['items'] if x['t'] == 'a' and x['text'])
    return f'<section class="sec cs"><div class="w"><div class="cta">{stars(s["h"], 22, 1200, 420)}<div class="ct"><h2>{s["h"]}</h2>{tx}<div class="br">{a}</div></div><img src="{pg.rel}img/{m}.webp" alt="" loading="lazy"></div></div></section>'
def r_form(pg, s):
    b = next(x for x in s['items'] if x['t'] == 'form'); info, cur = '', None; its = [x for x in s['items'] if x['t'] != 'form']; fh = ''
    for n, x in enumerate(its):
        if x['t'] == 'h':
            nx = its[n + 1] if n + 1 < len(its) else None
            if n >= len(its) - 2: fh = f'<h3>{x["html"]}</h3>' + (pg.rich(its[n + 1]['html']) if nx else ''); break
            info += f'<h3>{x["html"]}</h3>' + (socials() if nx and nx['t'] == 'h' else '')
        elif x['t'] == 'rich': info += pg.rich(x['html'])
        elif x['t'] == 'a': info += f'<p><a href="{esc(x["href"])}">{esc(x["text"])}</a></p>'
    f = b['fields']; T = [('name', 'text', 'name'), ('email', 'email', 'email'), ('phone', 'tel', 'tel')]
    fl = ''.join(f'<label><span>{esc(f[i])}</span><input name="{a}" type="{t}" autocomplete="{ac}"{" required" if i == 0 else ""}></label>' for i, (a, t, ac) in enumerate(T)) + f'<label><span>{esc(f[3])}</span><textarea name="msg" rows="4" required></textarea></label>'
    return f'<section class="sec" id="contact"><div class="w two eq2"><div class="info rt"><h2>{s["h"]}</h2>{info}</div><form class="card" data-wa>{fh}{fl}<label class="ck"><input type="checkbox" name="meet" value="{esc(b["meet"])}"><span>{esc(b["meet"])}</span></label><button class="btn">{esc(b["send"].replace("→", "").strip())}</button><p class="fine">{pg.u["wa"]}</p></form></div></section>'
def socials(): return '<ul class="soc">' + ''.join(f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{ico(k + "-logo")}</a></li>' for k, n, u in SOC) + '</ul>'
def r_generic(pg, s, soft=False):
    o, buf, kind, mode = [], [], '', ''
    def flush():
        nonlocal buf, kind
        if buf: o.append({'feature': '<ul class="feat">%s</ul>', 'person': '<ul class="ppl big">%s</ul>', 'vacancy': '<ul class="vac" id="vacancy">%s</ul>', 'line': '<ul class="tick">%s</ul>'}[kind] % ''.join(buf))
        buf, kind = [], ''
    def add(k, h):
        nonlocal kind
        if kind != k: flush(); kind = k
        buf.append(h)
    def per(i): return f'<li><img src="{pg.im(i["img"])}" alt="" loading="lazy"><b>{esc(i["name"])}</b><span>{esc(i["role"])}</span></li>'
    fives = sum(x['t'] == 'h' and x['l'] == 5 for x in s['items']); team = any(x['t'] in ('team', 'person') for x in s['items']); seen = 0
    for b in s['items']:
        t = b['t']
        if t == 'feature': add('feature', f'<li><h3>{esc(b["title"])}</h3><p>{b["text"]}</p></li>')
        elif t == 'person': add('person', per(b))
        elif t == 'vacancy': add('vacancy', f'<li><div><h3>{esc(b["title"])}</h3><p class="meta">{esc(" · ".join(b["meta"][:2]))}</p><p>{b["text"]}</p></div><div class="br"><a class="btn" href="{pg.url(b["href"])}">{esc(b["cta"])}</a>{pg.btn(b["resume"], "resume", "ol", b["title"])}</div></li>')
        elif t == 'h' and b['l'] == 5 and fives >= 3 and not team:
            seen += 1
            if seen == 1: flush(); o.append(f'<p class="lead">{b["html"]}</p>')
            else: add('line', f'<li>{ico("check")}<span>{b["html"]}</span></li>')
        elif t == 'img': continue
        else:
            flush()
            if t == 'h': o.append(f'<h3 class="gh">{b["html"]}</h3>')
            elif t == 'rich': o.append(f'<div class="rt">{pg.rich(b["html"])}</div>')
            elif t == 'p': o.append(f'<p>{b["html"]}</p>')
            elif t == 'team': o.append('<ul class="ppl">' + ''.join(per(i) for i in b['items']) + '</ul>')
            elif t == 'gallery': o.append('<ul class="gal">' + ''.join(f'<li><img src="{pg.im(i)}" alt="" loading="lazy"></li>' for i in dict.fromkeys(b['items']) if pg.im(i)) + '</ul>')
            elif t == 'a' and b['text']: o.append(f'<div class="br">{pg.link(b)}</div>')
    flush(); body = ''.join(o)
    return f'<section class="sec{" soft" if soft else ""}"><div class="w gen">{head2(s["h"])}{body}</div></section>' if body or s['h'] else ''

PH = {'/': '', '/en/': ''}
def render(pg):
    bl = [b for b in deep(pg.d['blocks']) if not (b['t'] == 'a' and ('maps.app' in b['href'] or b['k'] == 'icon')) and not (b['t'] == 'img' and re.search('logo|marker|pin|icon', b['src']))]
    out = ''
    if bl and bl[0]['t'] == 'posthead': return post(pg, bl)
    if any(b.get('legal') for b in bl) or (len(bl) and all(b['t'] in ('rich', 'h', 'p') for b in bl)):
        h = ''.join(pg.rich(b['html']) if b['t'] != 'h' else f'<h{b["l"]}>{b["html"]}</h{b["l"]}>' for b in bl); m = re.search(r'<h1>(.*?)</h1>', h); t = m[1] if m else esc(pg.d['title'])
        return hero(pg, t, mascot='', small=True) + f'<section class="sec"><article class="w art rt">{h.replace(m[0], "") if m else h}</article></section>'
    if bl[0]['t'] == 'hero':
        b = bl.pop(0); out = hero(pg, esc(b['title']), esc(b['sub']), [esc(x) for x in b['lines']], b['cta'], b['trust'] + ' 5.0', pg.im(pg.d.get('bg') or '2025__07__visa-services.webp'))
    else:
        i = next((n for n, b in enumerate(bl) if (b['t'] not in ('h', 'rich', 'a', 'trust', 'meta', 'p')) or (b['t'] == 'h' and b['l'] == 2 and n > 1) or (b['t'] == 'rich' and '<h3' in b['html'])), len(bl))
        hd, bl = bl[:i], bl[i:]; t = next(b['html'] for b in hd if b['t'] == 'h' and b['l'] == 1); hs = [b for b in hd if b['t'] == 'h' and b['l'] != 1]
        sub = ' · '.join(b['html'] for b in hs if b['html'] != t); ls = [pg.rich(b['html']) for b in hd if b['t'] == 'rich'] + [esc(' · '.join(b['items'][:2])) for b in hd if b['t'] == 'meta']
        ls = [re.sub(r'^<p>(.*)</p>$', r'\1', x.strip(), flags=re.S) for x in ls]; ls = [re.sub(r'\s*<br>\s*', ' ', x) if '<ul' not in x else x for x in ls]
        a = next((b for b in hd if b['t'] == 'a'), None); tr = next((b['text'] for b in hd if b['t'] == 'trust'), '')
        ph = {'kovorking': '2025__07__gf-coworking-bg-pc.webp', 'coworking': '2025__07__gf-coworking-bg-pc.webp', 'arenda-ofisov': '2025__07__gf-rent-office-image-1.webp', 'offices': '2025__07__gf-rent-office-image-1.webp', 'o-kompanii': '2025__06__gf-about-us-image-2.webp', 'about-us': '2025__06__gf-about-us-image-2.webp', 'about-us-th': '2025__06__gf-about-us-image-2.webp', 'vakansii': '2025__08__gf-vacancy-stajirovka-bg.webp', 'vacancy': '2025__08__gf-vacancy-stajirovka-bg.webp', 'vacancy-th': '2025__08__gf-vacancy-stajirovka-bg.webp'}.get(pg.p.strip('/').split('/')[-1])
        out = hero(pg, t, sub, ls, pg.link(a, 'lt') if a else '', tr, pg.im(ph) if ph else '', 'wave' if 'kontakt' in pg.p or 'contacts' in pg.p else 'passport' if pg.p in ('/', '/en/') else 'point')
    soft = False
    for s in sections(pg, bl):
        T = {b['t'] for b in s['items']}
        if T == {'flags'}: out += r_flags(pg, s['items'][0]); continue
        for k, f in (('why', r_why), ('prices', r_prices), ('compare', r_compare), ('benefits', r_benefits), ('guarantee', r_guar), ('steps', r_steps), ('faq', r_faq), ('reviews', r_reviews), ('links', r_links), ('grid', r_grid), ('form', r_form)):
            if k in T: out += f(pg, s); break
        else:
            if s['h'] and T <= {'img', 'rich', 'a', 'h'} and 'a' in T and any(b['t'] == 'a' for b in s['items']) and sum(b['t'] == 'h' for b in s['items']) < 3: out += r_cta(pg, s, 'wave' if len(s['items']) > 2 else 'point')
            elif s['items'] or s['h']: out += r_generic(pg, s, soft); soft = not soft
    return out
def post(pg, bl):
    h = bl[0]; body = ''.join(pg.rich(b['html']) for b in bl if b['t'] == 'rich'); u = pg.im(h['img'])
    other = ''.join(f'<li><a href="{pg.url(p)}"><b>{esc(P[p]["blocks"][0]["title"])}</b>{ico("arrow")}</a></li>' for p in POSTS if p != pg.p and P[p]['lang'] == pg.lang)
    return hero(pg, esc(h['title']), esc(h['date']), mascot='', small=True) + f'<section class="sec"><article class="w art rt">' + (f'<img class="cov" src="{u}" alt="">' if u else '') + body + '</article>' + (f'<div class="w art"><ul class="links one">{other}</ul></div>' if other else '') + '</section>'
def blog(pg):
    b = deep(pg.d['blocks']); lead = pg.rich(b[1]['html'])
    o = ''.join(f'<li><a href="{pg.url(p)}"><img src="{pg.im(P[p]["blocks"][0]["img"])}" alt="" loading="lazy"><span>{esc(P[p]["blocks"][0]["date"])}</span><b>{esc(P[p]["blocks"][0]["title"])}</b></a></li>' for p in POSTS if P[p]['lang'] == pg.lang)
    return hero(pg, b[0]['html'], re.sub('</?p>', '', lead), mascot='point') + f'<section class="sec"><div class="w"><ul class="posts">{o}</ul></div></section>'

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
    hrs = ''.join(f'<p><b>{a}</b> {b}</p>' for a, b in u['hours'])
    return f'''<!DOCTYPE html>
<html lang="{pg.lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><meta name="description" content="{ds}"><meta name="robots" content="noindex">
<meta property="og:title" content="{t}"><meta property="og:description" content="{ds}"><meta property="og:image" content="https://xyaro-adm.github.io/space-expert-site/img/og.jpg"><meta name="theme-color" content="#000">
<link rel="icon" href="{r}img/favicon.svg" type="image/svg+xml">{hl}<link rel="preload" href="{r}fonts/inter-{'cyrillic' if pg.lang == 'ru' else 'latin-opsz-normal'}.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{r}css/site.css">{f'<link rel="stylesheet" href="{r}css/partner.css">' if part else ''}</head>
<body>{SPRITE}<a class="skip" href="#main">{u['skip']}</a>
<header class="top"><div class="w"><a class="logo" href="{pg.url(ROOT[pg.lang])}"><img src="{r}img/logo-white.svg" alt="Space Expert" width="188" height="36"></a><nav id="nav" aria-label="{u['menu']}">{menu(pg)}</nav>{lang}<button class="btn sm" type="button" data-ask="contact">{u['help']}</button><button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="{u['menu']}">{ico('menu')}{ico('x')}</button></div></header>
<main id="main">{body}</main>
<footer><div class="hz" style="background-image:url({r}img/horizon.webp)"></div><div class="w"><div class="where"><div><h2>{u['where']}</h2><p class="adr">{esc(l['footp'][1])}</p>{hrs}</div><div class="br"><a class="btn lt" href="{MAP}" target="_blank" rel="noopener">{ico('pin')}{u['route']}</a></div></div>
<div class="fg"><div><img src="{r}img/logo-white.svg" alt="Space Expert" width="200" height="38" loading="lazy"><p>{esc(l['footp'][0])}</p></div><div><h3>{esc(l['foothead'][0])}</h3>{fl(ft[:half])}</div><div><h3>{esc(l['foothead'][1])}</h3>{fl(ft[half:])}</div><div><h3>{esc(l['foothead'][2])}</h3><p><a class="tel" href="tel:+66900520052">+66 9 0052 0052</a></p>{socials()}</div></div>
<div class="fb"><span>Space Expert © 2026</span>{prv}</div></div></footer>
<a class="fab" href="https://wa.me/66900520052" target="_blank" rel="noopener" aria-label="WhatsApp">{ico('whatsapp-logo')}</a>{dialog(pg)}<script src="{r}js/site.js" defer></script>{f'<script src="{r}js/partner.js" defer></script>' if part else ''}</body></html>'''

def main():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    shutil.copytree('static', OUT, ignore=shutil.ignore_patterns('icons', '.DS_Store'))
    for p, d in PAGES.items():
        pg = Page(p, d); body = partner(pg) if 'partner' in d else blog(pg) if p == '/nash-blog/' else render(pg)
        f = OUT + p + 'index.html'; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(layout(pg, body))
    pg = Page('/', dict(P['/'], alt={})); pg.rel = '/space-expert-site/'; n = UI['ru']['nf']
    open(OUT + '/404.html', 'w').write(layout(pg, hero(pg, n[0], n[1], cta=f'<a class="btn lt" href="/space-expert-site/">{UI["ru"]["home"]}</a>', mascot='point')))
    open(OUT + '/.nojekyll', 'w').close(); open(OUT + '/robots.txt', 'w').write('User-agent: *\nDisallow: /\n')
    print(len(PAGES), 'страниц; пропущены:', len(DROP)); print('ссылки без страницы:', sorted(MISSING)[:20])
if __name__ == '__main__': main()
