"""Картинки: фото старого сайта перекрашиваются в синий Space Expert, маскот и планета сжимаются в webp.
Запуск: python tools/images.py <папка dl> <design/assets> <brand>"""
import sys, os, glob, json, shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps
DL, AS, BR = sys.argv[1:4]
O = 'static/img'; os.makedirs(O + '/m', exist_ok=True); os.makedirs(O + '/flags', exist_ok=True); os.makedirs('static/fonts', exist_ok=True)
def ramp():
    st = [(0, (3, 5, 16)), (.42, (20, 42, 190)), (.72, (128, 150, 250)), (1, (255, 255, 255))]
    r = []
    for i in range(256):
        t = i / 255
        for (a, ca), (b, cb) in zip(st, st[1:]):
            if a <= t <= b: k = (t - a) / (b - a); r.append(tuple(round(x + (y - x) * k) for x, y in zip(ca, cb))); break
    return [c[0] for c in r], [c[1] for c in r], [c[2] for c in r]
R, G, B = ramp()
def duo(im):
    g = ImageOps.autocontrast(im.convert('L'), cutoff=1)
    return Image.merge('RGB', (g.point(R), g.point(G), g.point(B)))
def save(im, out, w, q=80):
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(out, 'WEBP', quality=q, method=5)
s = open('content/pages.json').read()
jobs = []
SKIP = ('goldfish', 'fish', 'icon', 'faq-img', 'photo-carousel-05', 'photo-carousel-02', 'frame-1000005245-2', 'logo')
def one(f):
    n = os.path.basename(f)
    if any(k in n for k in SKIP) or n not in need: return
    im = Image.open(f); col = any(k in n for k in ('image-', 'avatar', '2026__12', 'photo-carousel', 'rent-office')) and 'about-us' not in n or im.width < 100
    im = im.convert('RGBA' if im.width < 100 else 'RGB')
    save(im if col else duo(im), f'{O}/m/{n.rsplit(".",1)[0]}.webp', 1300)
import re
need = set(re.findall(r'20\d\d__\d\d__[\w.-]+?\.(?:webp|png|jpe?g)', s)) | {f'2025__05__gs-services-img-{i}.webp' for i in range(1, 7)} | {'2025__08__home_banner2.webp', '2025__06__gf-about-us-image-1.webp', '2025__06__gf-about-us-image-2.webp', '2025__07__gf-coworking-bg-pc.webp', '2025__07__gf-rent-office-image-1.webp', '2025__07__gf-rent-office-bg-1.webp', '2025__08__gf-vacancy-header-bg.webp', '2025__08__gf-vacancy-stajirovka-bg.webp'}
def mascot(n):
    im = Image.open(f'{AS}/{n}.png').convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox())
    im.thumbnail((1000, 1100), Image.LANCZOS); im.save(f'{O}/{n}.webp', 'WEBP', quality=86, method=5)
def bg(a): save(Image.open(f'{AS}/{a[0]}.png').convert('RGB'), f'{O}/{a[0]}.webp', a[1], 82)
def par(f):
    n = os.path.basename(f)
    if any(k in n for k in ('1-chat', '2-blogger', '8-arb')): return
    l = 'ru' if 'partnerstvo' in n else 'en' if '-en-' in n else 'th'
    save(duo(Image.open(f)), f'{O}/p-{l}-{n.split("-")[-2]}.webp'.replace('partnership', 'x'), 1000)
with ThreadPoolExecutor(6) as ex:
    list(ex.map(one, glob.glob(DL + '/media/*.*p*g') + glob.glob(DL + '/media/*.webp')))
    list(ex.map(mascot, ['point', 'passport', 'wave', 'peek'])); list(ex.map(bg, [('planet', 2000), ('horizon', 2400)]))
    list(ex.map(par, glob.glob(DL + '/pp/*.webp')))
save(duo(Image.open(DL + '/pimg/r4-final-bg.webp')), O + '/p-final.webp', 1500)
for f in glob.glob(DL + '/flags/*.svg'): shutil.copy(f, O + '/flags')
for a, b in (('2_logo_white', 'logo-white'), ('2_logo_blue', 'logo-blue'), ('3_mark_white', 'mark-white'), ('3_mark_blue', 'mark-blue')): shutil.copy(f'{BR}/logo/{a}.svg', f'{O}/{b}.svg')
for f in ('inter-latin-opsz-normal', 'inter-latin-ext-opsz-normal', 'noto-sans-thai-thai-wght-normal'): shutil.copy(f'{AS}/fonts/{f}.woff2', 'static/fonts')
for f in ('inter-cyrillic', 'inter-cyrillic-ext'): shutil.copy(f'{DL}/fonts/{f}.woff2', 'static/fonts')
