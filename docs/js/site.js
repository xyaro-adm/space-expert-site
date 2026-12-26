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
  // вкладки гарантий
  $$('[data-tabs]').forEach(box => {
    const t = $$('[role=tab]', box), p = $$('[role=tabpanel]', box);
    const go = i => t.forEach((b, n) => { b.setAttribute('aria-selected', n === i); b.tabIndex = n === i ? 0 : -1; p[n].hidden = n !== i; });
    t.forEach((b, i) => { b.addEventListener('click', () => go(i)); b.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { const k = (i + d + t.length) % t.length; go(k); t[k].focus(); } }); });
    go(0);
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
