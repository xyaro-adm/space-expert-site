# Space Expert: сайт

Живой сайт: https://xyaro-adm.github.io/space-expert-site/

Статический сайт на трёх языках (русский, английский, тайский), без конструкторов и сторонних библиотек.

- `content/pages.json`: тексты всех страниц, меню и форм
- `static/`: стиль, скрипты, шрифты, картинки
- `tools/build.py`: собирает сайт в `docs/`
- `docs/`: готовый сайт, его показывает GitHub Pages

Поменять текст: правим `content/pages.json`, затем `python3 tools/build.py`, затем commit и push.

Сайт пока закрыт от поисковиков (`noindex` и `robots.txt`).
