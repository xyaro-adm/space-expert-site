"""Разбирает скачанные страницы старого сайта в content/pages.json.
Запуск: python tools/extract.py <папка со скачанными html>"""
import sys, re, json, glob, os, base64
from bs4 import BeautifulSoup as BS, NavigableString, Comment
SRC = sys.argv[1]
SKIP = {'cart','checkout','my-account','shop'}
OLD = r'https?://(?:www\.)?goldfish\.expert'

def path_of(f):
    n = os.path.basename(f)[:-5]
    return '/' if n == 'HOME' else '/' + n.replace('__', '/') + '/'
def txt(n): return re.sub(r'\s+', ' ', n.get_text(' ')).strip() if n else ''
def url(u):
    u = re.sub('^' + OLD, '', (u or '').strip())
    return u or '/'
def media(u):
    u = url(u)
    return u.split('/uploads/')[1].replace('/', '__') if '/uploads/' in u else u
INLINE = {'a','strong','b','em','i','br','sup','sub','u'}
BLOCK = {'p','ul','ol','li','table','thead','tbody','tr','td','th','caption','h2','h3','h4','h5','blockquote','figure','figcaption','img','hr'}
def clean(n):
    """Оставляет только смысловые теги, без классов и стилей."""
    if isinstance(n, Comment): return ''
    if isinstance(n, NavigableString):
        return re.sub(r'\s+', ' ', str(n)).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    if n.name in ('script','style','svg','noscript','button','form'): return ''
    inner = ''.join(clean(c) for c in n.children)
    if n.name == 'br': return '<br>'
    if n.name == 'hr': return '<hr>'
    if n.name == 'img':
        return f'<img data-m="{media(n.get("data-src") or n.get("src"))}" alt="{(n.get("alt") or "").replace(chr(34),"&quot;")}">'
    if n.name == 'a':
        h = url(n.get('href'))
        return f'<a href="{h.replace("&","&amp;")}">{inner}</a>' if inner.strip() else ''
    if n.name in INLINE or n.name in BLOCK:
        at = ''.join(f' {k}="{n[k]}"' for k in ('colspan','rowspan') if n.get(k))
        return f'<{n.name}{at}>{inner}</{n.name}>' if inner.strip() or n.name in ('td','th') else ''
    return inner + ' ' if n.name in ('div','span') and inner else inner
def inner(n): return re.sub(r'\s+', ' ', ''.join(clean(c) for c in n.children)).strip() if n else ''
def cls(n): return set(n.get('class') or [])
def S(n, q): return n.select_one(q)

def slides(n, q='.swiper-slide'):
    return [s for s in n.select(q) if 'swiper-slide-duplicate' not in cls(s)]

def component(n, lang):
    c = cls(n)
    if 'gf-main-section' in c and S(n, '.gf-section1-title'):
        return dict(t='hero', title=txt(S(n, '.gf-section1-title')), sub=txt(S(n, '.gf-section1-subtitle')),
            lines=[txt(x) for x in n.select('.gf-section1-textline') if txt(x)],
            cta=txt(S(n, '.gf-section1-btn-consult')), trust=txt(S(n, '.gf-section1-count-people')))
    if 'gf-doverie-block' in c or 'gf-header-rating' in c: return dict(t='trust', text=txt(n))
    if 'gf-marquee-wrapper' in c:
        o = []
        for f in n.select('.gf-marquee-flag-card'):
            im = S(f, 'img'); u = (im.get('data-src') or im.get('src')) if im else ''
            v = [txt(f), os.path.basename(u)]
            if v not in o: o.append(v)
        return dict(t='flags', items=o)
    if 'gf-google-rating-wrapper' in c:
        a = S(n, 'a'); return dict(t='rating', num=txt(S(n, '.gf-google-rating-num')), text=txt(S(n, '.gf-google-rating-text')), link=a.get('href') if a else '', cta=txt(a))
    if 'gf-slider-why-us' in c:
        return dict(t='why', items=[[txt(S(s, '.gf-slider-title')), inner(S(s, '.gf-slider-text'))] for s in slides(n)])
    if 'gf-slider-steps' in c:
        return dict(t='steps', items=[[txt(S(s, '.gf-slider-title')), inner(S(s, '.gf-slider-text'))] for s in slides(n)])
    if 'elementor-counter' in c:
        w = S(n, '.elementor-counter-number')
        return dict(t='counter', num=w.get('data-to-value') if w else '', pre=txt(S(n, '.elementor-counter-number-prefix')), suf=txt(S(n, '.elementor-counter-number-suffix')), label=txt(S(n, '.elementor-counter-title')))
    if 'services-pages-links' in c:
        o = []
        for a in n.select('a'):
            d = S(a, '.gf-spl-desc'); de = txt(d)
            if d: d.extract()
            o.append([txt(a), url(a['href']), de])
        return dict(t='links', items=o)
    if 'gf-slider-service-prices' in c:
        o = []
        for s in slides(n):
            d = S(s, '.gf-ssp-details'); p = S(s, '.gf-ssp-price'); dd = S(s, '.gf-ssp-days')
            o.append(dict(title=txt(S(s, '.gf-ssp-title')), text=inner(S(s, '.gf-ssp-text')), days=txt(dd), price=txt(p),
                plain='gf-ssp-price--text' in cls(p) if p else False, details=inner(d),
                btn=txt(S(s, '.gf-ssp-btn')), more=txt(S(s, '.gf-ssp-toggle-details'))))
        return dict(t='prices', items=o)
    if 'service-accordion-pas-outer' in c:
        o = []
        for i in n.select('.service-accordion-pas-item'):
            pr, so = S(i, '.service-accordion-pas-problems'), S(i, '.service-accordion-pas-solutions')
            o.append(dict(title=re.sub(r'^\d+\s+', '', txt(S(i, '.service-accordion-pas-title'))), lp=txt(S(pr, 'strong')) if pr else '', p=[inner(x) for x in pr.select('li')] if pr else [],
                ls=txt(S(so, 'strong')) if so else '', s=[inner(x) for x in so.select('li')] if so else []))
        return dict(t='compare', items=o)
    if 'gf-service-himself-wrapper' in c: return dict(t='ctas', items=[txt(a) for a in n.select('a')])
    if 'gf-info-blocks-outer' in c:
        return dict(t='benefits', items=[[txt(S(i, '.gf-info-block-title')), inner(S(i, '.gf-info-block-detail'))] for i in n.select('.gf-info-block')])
    if 'gf-tabs-container' in c: return dict(t='guarantee', tabs=[txt(x) for x in n.select('.gf-tab')])
    if 'service-accordion-faq-outer' in c:
        return dict(t='faq', items=[[txt(S(i, '.service-accordion-faq-title')), inner(S(i, '.service-accordion-faq-inner'))] for i in n.select('.service-accordion-faq-item')])
    if 'gf-slider-reviews' in c:
        o = []
        for s in slides(n):
            im = S(s, '.gf-slider-reviews-avatar img')
            o.append(dict(text=inner(S(s, '.gf-slider-reviews-text')), name=txt(S(s, '.gf-slider-reviews-name')), rate=txt(S(s, '.gf-slider-reviews-rating')), img=media(im.get('data-src') or im.get('src')) if im else ''))
        return dict(t='reviews', items=o)
    if 'services-grid' in c:
        o = []
        for s in n.select('.service-card'):
            h = S(s, '.accordion-header'); a = S(h, 'a') if h else None
            o.append(dict(title=txt(h), href=url(a['href']) if a else '', items=[[txt(x), url(x['href'])] for x in s.select('.accordion-content a')]))
        return dict(t='grid', items=o)
    if 'gf-imagetext-block' in c:
        im = S(n, 'img'); t = [x for x in (re.sub(r'\s+', ' ', q).strip() for q in n.stripped_strings) if x]
        return dict(t='person', img=media(im.get('data-src') or im.get('src')) if im else '', name=t[0] if t else '', role=' '.join(t[1:]))
    if 'gf-slider-users' in c:
        o = []
        for u in slides(n, '.gf-slider-user'):
            im = S(u, 'img'); o.append(dict(img=media(im.get('data-src') or im.get('src')) if im else '', name=txt(S(u, '.gf-slider-user-name')), role=txt(S(u, '.gf-slider-user-position'))))
        return dict(t='team', items=o)
    if 'gf-about-block-w-icon' in c or 'gf-block-w-doubleicon' in c:
        return dict(t='feature', title=txt(S(n, '.elementor-icon-box-title')), text=inner(S(n, '.elementor-icon-box-description')))
    if 'gf-slickslider' in c: return dict(t='gallery', items=[media(i.get('data-src') or i.get('src')) for i in n.select('img')])
    if 'gf-vacancy-item' in c:
        a = S(n, 'a.gf-vacancy-button'); b = S(n, '.gf-popup-resume'); m = S(n, '.gf-vacancy-meta')
        return dict(t='vacancy', title=txt(S(n, '.gf-vacancy-title')), meta=[txt(x) for x in m.select('.gf-vacancy-meta-item')] if m else [], text=inner(S(n, '.gf-vacancy-content')), href=url(a['href']) if a else '', cta=txt(a), resume=txt(b))
    if 'gf-vacancy-meta' in c: return dict(t='meta', items=[txt(x) for x in n.select('.gf-vacancy-meta-item')])
    if 'gf-contact-form' in c:
        f = [i.get('placeholder', '') for i in n.select('.gf-contact-form-input')]
        return dict(t='form', fields=f, meet=txt(S(n, '.gf-contact-form-checkbox-label')), send=txt(n.select('button')[-1]))
    if 'gf-post-top-section' in c:
        m = re.search(r'url\([\'"]?([^\'")]+)', n.get('style') or '')
        return dict(t='posthead', title=txt(S(n, '.gf-post-top-title')), cat=txt(S(n, '.gf-post-top-category')), date=txt(S(n, '.gf-post-top-date')), img=media(m[1]) if m else '')
    if 'gf-post-content' in c:
        for x in n.select('.gf-share,.gf-post-navigation,.gf-post-tags,[class*=like],[class*=reaction]'): x.extract()
        return dict(t='rich', html=rich(n))
    if 'gf-legal-page' in c: return dict(t='rich', html=rich(n), legal=True)
    if 'gf-page-content-vacancy' in c: return dict(t='rich', html=rich(n))
    return None

def rich(n):
    """Текстовая разметка статьи: только блочные теги верхнего уровня."""
    out = []
    def w(x):
        for ch in x.children:
            if isinstance(ch, NavigableString):
                if not isinstance(ch, Comment) and ch.strip(): out.append(f'<p>{clean(ch).strip()}</p>')
            elif ch.name in BLOCK or ch.name == 'h1':
                if ch.name == 'h1': out.append(f'<h1>{inner(ch)}</h1>')
                else: out.append(clean(ch))
            elif ch.name in ('script','style','svg','form','button','noscript'): pass
            elif ch.name in INLINE or (ch.name == 'span'): 
                if clean(ch).strip(): out.append(f'<p>{clean(ch).strip()}</p>')
            else: w(ch)
    w(n)
    return '\n'.join(x for x in out if x.strip())

def walk(n, out, lang):
    for ch in n.children:
        if isinstance(ch, NavigableString):
            if not isinstance(ch, Comment) and ch.strip(): out.append(dict(t='p', html=clean(ch).strip()))
            continue
        if ch.name in ('script','style','svg','noscript','input','textarea','label','button'): continue
        c = cls(ch)
        if 'elementor-hidden-desktop' in c: continue
        if any(x in c for x in ('gf-blog-archive-sidebar','gf-post-comments-wrapper','gf-comment-form','gf-share','gf-post-navigation','gf-post-tags')) or any(re.match(r'gf-slider-.*-(next|prev)$', x) for x in c): continue
        r = component(ch, lang)
        if r: out.append(r); continue
        if ch.name == 'h1' or ch.name in ('h2','h3','h4') or 'elementor-heading-title' in c or 'gf-title' in c or 'gf-slider-users-title' in c or 'gf-section-himself-subtitle-block' in c:
            h = S(ch, 'h1,h2,h3,h4') or ch
            if txt(ch): out.append(dict(t='h', l=int(h.name[1]) if re.fullmatch('h[1-4]', h.name) else 5, html=txt(ch) if 'gf-title' in c else inner(ch), k='himself' if 'himself-title' in c else ''))
            continue
        if ch.name in ('p','ul','ol','table','blockquote','figure'):
            h = clean(ch)
            if BS(h, 'lxml').get_text(strip=True) or '<img' in h: out.append(dict(t='rich', html=h))
            continue
        if ch.name == 'img': out.append(dict(t='img', src=media(ch.get('data-src') or ch.get('src')))); continue
        if ch.name == 'a':
            k = 'resume' if 'gf-popup-resume' in c else 'contact' if 'gf-popup-open' in c else ''
            if txt(ch) or S(ch, 'img'): out.append(dict(t='a', href=url(ch.get('href')), text=txt(ch), k=k))
            else: out.append(dict(t='a', href=url(ch.get('href')), text='', k='icon'))
            continue
        if ch.name == 'span': 
            if txt(ch): out.append(dict(t='p', html=inner(ch)))
            continue
        walk(ch, out, lang)

def menu(ul):
    o = []
    for li in ul.find_all('li', recursive=False):
        a = li.find('a'); sub = li.find('ul', recursive=False) or (li.find('ul') if li.find('ul') else None)
        o.append([txt(a), url(a.get('href')), menu(sub) if sub else []])
    return o

CSSBG = {}
for c in glob.glob(SRC + '/../css/*.css'):
    m = re.search(r'\.gf-main-section\{background-image:url\([\'"]?([^\'")]+)', open(c).read())
    if m: CSSBG[os.path.basename(c)] = media(m[1])
def partner_html(main):
    for x in main.select('script,style,noscript'): x.extract()
    for x in main.select('.sp-switch input'): pass
    for i in main.select('img'):
        u = i.get('data-src') or i.get('src'); a = i.get('alt', ''); st = i.get('style'); i.attrs = {'src': 'P/' + os.path.basename(u), 'alt': a, 'loading': 'lazy'}
        if st: i['style'] = st
    for a in main.select('a[href]'): a['href'] = url(a['href'])
    f = main.select_one('#su-form')
    if f: del f['data-endpoint']
    return re.sub(r'\s+', ' ', main.decode_contents())
pages, langs, miss = {}, {}, {}
for f in sorted(glob.glob(SRC + '/*.html')):
    n = os.path.basename(f)[:-5]
    if n in SKIP: continue
    raw = open(f).read(); s = BS(raw, 'lxml'); p = path_of(f)
    lang = 'en' if p.startswith('/en/') else 'th' if p.startswith('/th/') else 'ru'
    d = dict(lang=lang, title=txt(s.title), desc=(S(s, 'meta[name=description]') or {}).get('content', ''),
             alt={l['hreflang'][:2]: url(l['href']) for l in s.select('link[rel=alternate][hreflang]') if l['hreflang'] != 'x-default'})
    main = S(s, '#content')
    if n in ('partnerstvo', 'en__partnership', 'th__partnership-th'):
        d['partner'] = partner_html(main); d['blocks'] = []; pages[p] = d; continue
    for h in re.findall(r'litespeed/css/([a-z0-9]+\.css)', raw):
        if h in CSSBG: d['bg'] = CSSBG[h]
    b = []; walk(main, b, lang); d['blocks'] = b; pages[p] = d
    if lang not in langs:
        langs[lang] = dict(menu=menu(S(s, '#ast-hf-menu-1')), foot=[[txt(a), url(a['href'])] for a in s.select('.gf-elementor-footer nav.gf-custom-menu a')],
            footp=[txt(x) for x in s.select('.gf-elementor-footer p')], foothead=[txt(x) for x in s.select('.gf-elementor-footer .elementor-heading-title')],
            popup=[txt(x) for x in s.select('.gf-popup-form-title,.gf-popup-form label,.gf-popup-form button,.gf-popup-form-confidential')])
    # проверка: каждый кусок текста старой страницы должен быть в разобранных блоках
    have = re.sub(r'\W+', '', BS(json.dumps(b, ensure_ascii=False).replace('\\"', '"').replace('\\n',' '), 'lxml').get_text(' '))
    m = BS(raw, 'lxml').select_one('#content')
    for x in m.select('script,style,svg,noscript,.elementor-hidden-desktop,.gf-blog-archive-sidebar,.gf-post-comments-wrapper,.gf-comment-form,.gf-share,.gf-post-navigation,.gf-post-tags,.elementor-screen-only,label,button'): x.extract()
    for t in m.stripped_strings:
        q = re.sub(r'\W+', '', t)
        if q and q not in have: miss.setdefault(t[:90], []).append(p)
# тексты гарантий лежали в скрипте
h = open(SRC + '/HOME.html').read()
for m in re.finditer(r'src="data:text/javascript;base64,([^"]+)"', h):
    j = base64.b64decode(m[1]).decode('utf8', 'ignore')
    if 'const contents=' in j:
        body = j.split('const contents=')[1].split(';const tabs')[0]
        for l in ('ru', 'en', 'th'):
            seg = re.split(r'"%s":\[' % l, body)[1].split(']')[0]
            langs[l]['guarantee'] = [list(x) for x in re.findall(r'"?title"?:[\'"](.*?)[\'"],\s*"?description"?:[\'"](.*?)[\'"],\s*"?num', seg)]
os.makedirs('content', exist_ok=True)
json.dump(dict(pages=pages, langs=langs), open('content/pages.json', 'w'), ensure_ascii=False, indent=1)
print(len(pages), 'страниц;', 'не перенесено кусков текста:', len(miss))
for k, v in sorted(miss.items(), key=lambda x: -len(x[1]))[:60]: print(len(v), repr(k), v[:2])
