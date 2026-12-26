"""Фото первых экранов, карта и плитки направлений в цветах Space Expert.
Запуск: python tools/photos.py <папка с исходниками>"""
import sys, os, re, glob
sys.argv += ['', '']
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps
SRC = sys.argv[1]; O = 'static/img'
def lut(st):
    r = []
    for i in range(256):
        for (a, ca), (b, cb) in zip(st, st[1:]):
            if a <= i <= b: k = (i - a) / (b - a); r.append(tuple(round(x + (y - x) * k) for x, y in zip(ca, cb))); break
    return [[c[j] for c in r] for j in range(3)]
def paint(im, l): g = im.convert('L'); return Image.merge('RGB', [g.point(x) for x in l])
DUO = lut([(0, (3, 5, 16)), (107, (20, 42, 190)), (184, (128, 150, 250)), (255, (255, 255, 255))])
MAP = lut([(0, (190, 200, 255)), (150, (150, 165, 255)), (215, (52, 70, 170)), (232, (20, 30, 84)), (243, (13, 19, 54)), (249, (6, 9, 26)), (255, (38, 66, 224))])
def src(n): return Image.open(f'{SRC}/{n}')
def save(im, n, w, q=80):
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(f'{O}/{n}.webp', 'WEBP', quality=q, method=5)
def hero(f):
    n = os.path.basename(f)[:-5].split('__')[-1]
    save(paint(ImageOps.autocontrast(Image.open(f).convert('L'), cutoff=1), DUO), 'h-' + n, 1920, 82)
fs = [f for f in glob.glob(SRC + '/2025__0[5-8]__*.webp') if re.search(r'visa|bank|account|border|contract|legal|fast-track|lawyer|attorney|other-serv|real-estate|main-screen|home_banner|gf-main-bg|header-bg|driver|stajirovka|about-us-image|rent-office-image', f) and not re.search(r'photo-screen-x', f)]
with ThreadPoolExecutor(6) as ex: list(ex.map(hero, fs))
for i, n in enumerate(['1-1', '2', '3-1', '4', '5-5', '6'], 1): save(paint(ImageOps.autocontrast(src(f'2025__05__gs-services-img-{n}.webp').convert('L'), cutoff=1), DUO), f'dir-{i}', 700)
save(paint(src('2025__05__gf-map-bg.webp'), MAP), 'map', 1920, 84); save(paint(src('2025__05__gf-map-bg-mob.webp'), MAP), 'map-mob', 1080, 84)
c = src('2025__07__photo-carousel-05.webp').convert('RGB'); save(c.crop((0, 0, 500, 380)), 'lobby', 1000)
save(src('2025__07__frame-1000005245-1.webp').convert('RGB'), 'kitchen', 1000); save(src('2025__07__frame-270989889.webp').convert('RGB'), 'meeting', 1500)
for i in range(1, 5): src(f'2025__05__gf-doverie-image-{i}.webp').convert('RGBA').save(f'{O}/t{i}.webp', 'WEBP', quality=85)
