(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const WA = 'https://wa.me/66900520052?text=';
  // меню
  const burger = $('.burger'), root = document.documentElement;
  const closeMenus = (not) => $$('.has.open').forEach(l => { if (l !== not) { l.classList.remove('open'); $('button', l).setAttribute('aria-expanded', 'false'); } });
  const nav = on => { root.classList.toggle('navon', on); burger.setAttribute('aria-expanded', on); };
  burger.addEventListener('click', () => nav(!root.classList.contains('navon')));
  $$('.has>button').forEach(b => b.addEventListener('click', () => { const l = b.parentNode, on = l.classList.toggle('open'); b.setAttribute('aria-expanded', on); closeMenus(l); }));
  document.addEventListener('click', e => { if (!e.target.closest('.has')) closeMenus(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { closeMenus(); nav(false); } });
  // шапка: прозрачная над первым экраном, прячется при прокрутке вниз
  const top = $('header.top'); let ly = 0;
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const pars = $$('[data-par],.hbg picture,[data-float]');
  const vh = () => innerHeight;
  const onScroll = () => {
    const y = scrollY; top.classList.toggle('sc', y > 40); document.body.classList.toggle('scr', y > 500); top.classList.toggle('hid', y > 700 && y > ly + 4 && !$('.has.open')); if (Math.abs(y - ly) > 4) ly = y;
    if (!calm) pars.forEach(p => { const r = p.parentNode.getBoundingClientRect(); if (r.bottom < -200 || r.top > vh() + 200) return; const c = (r.top + r.height / 2 - vh() / 2) / vh(); p.style.setProperty('--py', (p.matches('picture') ? Math.max(0, -r.top) * .1 : c * (p.matches('[data-par]') ? -40 : 46)).toFixed(1) + 'px'); });
  };
  let tick = 0; addEventListener('scroll', () => { if (!tick) tick = requestAnimationFrame(() => { tick = 0; onScroll(); }); }, { passive: true }); onScroll();
  // заголовки выезжают по словам (тайский без пробелов появляется целиком)
  if (document.documentElement.lang !== 'th' && !calm) $$('[data-split]').forEach(h => {
    let n = 0; const walk = el => [...el.childNodes].forEach(c => {
      if (c.nodeType === 1) return walk(c); if (c.nodeType !== 3) return;
      const f = document.createDocumentFragment();
      c.data.split(/(\s+)/).forEach(w => { if (!w.trim()) { if (w) f.append(' '); return; } const o = document.createElement('span'), i = document.createElement('span'); o.className = 'wd'; i.textContent = w; i.style.setProperty('--n', n++); o.append(i); f.append(o); });
      c.replaceWith(f);
    }); walk(h); h.classList.add('sp');
  });
  // счётчики
  const count = el => { const to = +el.dataset.count, t0 = performance.now(), f = n => String(n).replace(/\B(?=(\d{3})+$)/, '\u00a0'); const step = t => { const k = Math.min(1, (t - t0) / 1700); el.textContent = f(Math.round(to * (1 - (1 - k) ** 4))); if (k < 1) requestAnimationFrame(step); }; requestAnimationFrame(step); };
  // появление при прокрутке, соседние карточки по очереди
  $$('.tiles,.fx ul,.chips2,.info,.vacs ul').forEach(g => [...g.children].forEach((c, i) => c.style.setProperty('--d', (i % 6) * .08 + 's')));
  $$('.sl .tr').forEach(g => [...g.children].forEach((c, i) => c.style.setProperty('--d', Math.min(i, 4) * .1 + 's')));
  $$('.fold').forEach(g => [...g.children].forEach((c, i) => c.style.setProperty('--d', Math.min(i, 8) * .07 + 's')));
  if ($('.pt')) $$('.pt h2,.lad,.tile,.nums li,.big-gain,.faq details,.sec-head .sub,.inv-grid>*,.calc').forEach((x, i) => { x.dataset.r = ''; x.style.setProperty('--d', ([...x.parentNode.children].indexOf(x) % 4) * .09 + 's'); });
  const io = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) return; io.unobserve(e.target); if (e.target.dataset.count) { if (!calm) count(e.target); } else e.target.classList.add('in'); }), { threshold: 0, rootMargin: '0px 0px -9% 0px' });
  $$('[data-r],[data-split],.sl,.fold,[data-count],.steps-wrap,.honest').forEach(x => io.observe(x));
  // слайдеры: стрелки, точки, перетаскивание мышью
  $$('[data-sl]').forEach(s => {
    const t = $('.tr', s), li = [...t.children], pv = $('.pv', s), nx = $('.nx', s), dots = $('.dots', s), gal = s.classList.contains('gal');
    const pos = l => l.offsetLeft - li[0].offsetLeft; if (dots) dots.innerHTML = li.map(() => '<i></i>').join('');
    const at = () => { let b = 0, m = 1e9; li.forEach((l, i) => { const d = Math.abs(pos(l) - t.scrollLeft); if (d < m) { m = d; b = i; } }); return b; };
    const upd = () => { const i = at(), end = t.scrollLeft + t.clientWidth >= t.scrollWidth - 6; pv.disabled = t.scrollLeft < 6 && !gal; nx.disabled = end && !gal; if (dots) [...dots.children].forEach((d, n) => d.classList.toggle('on', n === (end && li.length > 1 ? li.length - 1 : i))); if (gal) li.forEach((l, n) => l.classList.toggle('cur', n === i)); };
    const go = d => { let i = at() + d; if (gal) i = (i + li.length) % li.length; t.scrollTo({ left: pos(li[Math.max(0, Math.min(li.length - 1, i))]), behavior: calm ? 'auto' : 'smooth' }); };
    pv.addEventListener('click', () => go(-1)); nx.addEventListener('click', () => go(1)); let q = 0; t.addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(() => { q = 0; upd(); }); }, { passive: true });
    let x0 = null, s0 = 0, moved = false;
    t.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse' || e.button || e.target.closest('p') && s.classList.contains('one')) return; x0 = e.clientX; s0 = t.scrollLeft; moved = false; });
    addEventListener('pointermove', e => { if (x0 === null) return; const d = e.clientX - x0; if (Math.abs(d) > 6) { moved = true; t.classList.add('drag'); } if (moved) t.scrollLeft = s0 - d; });
    addEventListener('pointerup', e => { if (x0 === null) return; const d = e.clientX - x0; x0 = null; if (moved) { t.classList.remove('drag'); const i = at(); t.scrollTo({ left: pos(li[i]), behavior: 'smooth' }); } });
    t.addEventListener('dragstart', e => e.preventDefault());
    if (gal) t.scrollLeft = pos(li[Math.min(1, li.length - 1)]); upd(); addEventListener('resize', upd);
  });
  // плавное раскрытие, в списках открыт один пункт
  const slide = (d, open) => {
    const s = $('summary', d), b = d.lastElementChild; if (calm) { d.open = open; return; }
    const h0 = d.offsetHeight; if (open) d.open = true; const h1 = open ? d.offsetHeight : (() => { const c = getComputedStyle(d); return s.offsetHeight + parseFloat(c.paddingTop) + parseFloat(c.paddingBottom); })();
    d.style.overflow = 'hidden'; d.an?.cancel(); d.an = d.animate({ height: [h0 + 'px', h1 + 'px'] }, { duration: 420, easing: 'cubic-bezier(.2,.75,.2,1)' }); if (open) b.animate({ opacity: [0, 1], transform: ['translateY(-10px)', 'none'] }, { duration: 420 });
    d.an.onfinish = () => { if (!open) d.open = false; d.style.overflow = ''; };
  };
  $$('details').forEach(d => $('summary', d).addEventListener('click', e => { e.preventDefault(); const o = !d.open; if (o && d.matches('.acc')) $$('.acc[open]', d.parentNode).forEach(x => slide(x, false)); slide(d, o); }));
  // «Показать больше»: список обрезан, как на старом сайте
  $$('.fold').forEach(f => {
    const b = f.lastElementChild, k = [...f.children].slice(0, -1), n = +f.dataset.fold, mob = f.classList.contains('mob');
    if (k.length <= n || (mob && innerWidth > 820)) return;
    const cut = () => { const l = k[n - 1]; f.style.maxHeight = l.offsetTop + l.offsetHeight * (f.classList.contains('tms') ? .32 : 1) + 40 + 'px'; }; f.classList.add('cut'); cut();
    new ResizeObserver(() => f.classList.contains('cut') && cut()).observe(k[0]);
    b.addEventListener('click', () => { const h = f.offsetHeight; f.classList.remove('cut'); f.style.maxHeight = ''; if (!calm) { f.style.overflow = 'hidden'; f.animate({ height: [h + 'px', f.offsetHeight + 'px'] }, { duration: 700, easing: 'cubic-bezier(.2,.75,.2,1)' }).onfinish = () => { f.style.overflow = ''; }; } });
  });
  // плитки направлений: мышью при наведении, на телефоне по кнопке
  const hov = matchMedia('(hover:hover)').matches;
  $$('.tile').forEach(t => { if ($('.tx', t)) { if (hov) { t.addEventListener('mouseenter', () => t.classList.add('on')); t.addEventListener('mouseleave', () => t.classList.remove('on')); t.addEventListener('focusin', () => t.classList.add('on')); t.addEventListener('focusout', () => t.classList.remove('on')); } else $('.up', t).addEventListener('click', () => t.classList.toggle('on')); } });
  // космонавт и карта следят за курсором
  if (hov && !calm) $$('.hero,.map').forEach(h => { const m = $('.hmas,.mbg', h); if (m) h.addEventListener('pointermove', e => { const k = h.matches('.map') ? -26 : 22; m.style.transition = 'translate .9s cubic-bezier(.2,.75,.2,1)'; m.style.setProperty('--mx', ((e.clientX / innerWidth - .5) * k).toFixed(1) + 'px'); m.style.setProperty('--my', ((e.clientY / innerHeight - .5) * k).toFixed(1) + 'px'); }); });
  // гарантии: вкладки, стрелки, само листается, пока человек не нажал
  $$('[data-tabs]').forEach(box => {
    const t = $$('[role=tab]', box), p = $$('[role=tabpanel]', box); let cur = 0, timer, auto = !calm;
    const go = i => { cur = (i + t.length) % t.length; t.forEach((b, n) => { b.setAttribute('aria-selected', n === cur); b.tabIndex = n === cur ? 0 : -1; p[n].hidden = n !== cur; p[n].classList.toggle('in', n === cur); }); const l = t[0].parentNode; if (l.scrollWidth > l.clientWidth) l.scrollTo({ left: t[cur].offsetLeft - 20, behavior: 'smooth' }); };
    const stop = () => { auto = false; clearInterval(timer); box.classList.remove('auto'); };
    t.forEach((b, i) => { b.addEventListener('click', () => { stop(); go(i); }); b.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { stop(); go(cur + d); t[cur].focus(); } }); });
    $('.pv', box).addEventListener('click', () => { stop(); go(cur - 1); }); $('.nx', box).addEventListener('click', () => { stop(); go(cur + 1); }); go(0);
    new IntersectionObserver(e => { clearInterval(timer); const on = auto && e[0].isIntersecting; box.classList.toggle('auto', on); if (on) { go(cur); timer = setInterval(() => go(cur + 1), 6000); } }, { threshold: .4 }).observe(box);
  });
  // окно заявки
  const dlg = $('#ask'), form = $('form', dlg);
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-ask]'); if (!b) return;
    const kind = b.dataset.ask; form.dataset.kind = kind;
    $$('[data-for]', form).forEach(x => { x.hidden = !x.dataset.for.split(' ').includes(kind); });
    form.elements.svc.value = b.dataset.svc || ''; form.dataset.page = b.dataset.svc || $('h1')?.textContent || ''; dlg.showModal();
  });
  $('[data-close]', dlg).addEventListener('click', () => dlg.close());
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  const lab = $('[data-ways]', dlg), ways = JSON.parse(lab.dataset.ways);
  $$('[name=way]', dlg).forEach((r, i) => r.addEventListener('change', () => { lab.textContent = ways[i]; }));
  // заявка уходит в WhatsApp готовым текстом: сервера у сайта нет
  $$('form[data-wa]').forEach(f => f.addEventListener('submit', e => {
    e.preventDefault(); const out = [];
    if (f.dataset.page) out.push(f.dataset.page);
    $$('input,textarea', f).forEach(i => {
      if (i.closest('[hidden]') || !i.value.trim() || ((i.type === 'radio' || i.type === 'checkbox') && !i.checked)) return;
      if (i.name === 'svc' && i.value === f.dataset.page) return;
      out.push(i.type === 'checkbox' || i.type === 'radio' ? i.value : `${$('span', i.closest('label')).textContent}: ${i.value.trim()}`);
    });
    window.open(WA + encodeURIComponent(out.join('\n')), '_blank', 'noopener'); if (dlg.open) dlg.close();
  }));
})();
