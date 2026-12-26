// Калькуляторы, вкладки и заявка партнёрской программы. Суммы и подписи перенесены со старого сайта.
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], id = x => document.getElementById(x);
  const lang = document.documentElement.lang, fmt = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0');
  const ppl = n => { const a = n % 10, b = n % 100; return a >= 2 && a <= 4 && !(b >= 11 && b <= 14) ? 'человека' : 'человек'; };
  const SVC = {"ru": [["pens", "Пенсионная виза", [[1, 4000, "оформление визы"], [4, 250, "90-дневные отчёты"], [1, 200, "разрешение на повторный въезд"], [1, 1000, "продление визы"], [12, 500, "медицинскую страховку, если клиент оформил её у нас"]]], ["acc", "Бухгалтерия", [[1, 1000, "первый платёж"], [12, 250, "ведение бухгалтерии, каждый месяц"], [2, 250, "полугодовой отчёт PND 51"], [1, 750, "годовое закрытие и аудит CPA"]]], ["stud", "Студенческая виза", [[1, 2000, "оформление визы"], [4, 250, "90-дневные отчёты"], [1, 200, "разрешение на повторный въезд"], [1, 2000, "продление визы"], [12, 300, "медицинскую страховку, если клиент оформил её у нас"]]], ["adv", "Адвокат", [[1, 3000, "первую сделку"]]], ["law", "Юрист", [[1, 1000, "первую сделку"]]], ["drv", "Водительские права", [[1, 500, "первую сделку"]]], ["us", "Виза в США", [[1, 2000, "первую сделку"]]], ["sch", "Шенгенская виза", [[1, 1500, "первую сделку"]]], ["ins", "Медицинская страховка", [[1, 500, "первую сделку"]]], ["bor", "Бордерран", [[1, 500, "первую сделку"]]], ["elite", "Элит-виза", [[1, 9500, "первую сделку"]]]], "en": [["pens", "Retirement visa", [[1, 4000, "visa processing"], [4, 250, "90-day reports"], [1, 200, "re-entry permit"], [1, 1000, "visa extension"], [12, 500, "health insurance, if the client gets it through us"]]], ["acc", "Accounting", [[1, 1000, "the first payment"], [12, 250, "monthly accounting"], [2, 250, "half-year PND 51 filing"], [1, 750, "annual closing and CPA audit"]]], ["stud", "Student visa", [[1, 2000, "visa processing"], [4, 250, "90-day reports"], [1, 200, "re-entry permit"], [1, 2000, "visa extension"], [12, 300, "health insurance, if the client gets it through us"]]], ["adv", "Attorney", [[1, 3000, "the first deal"]]], ["law", "Lawyer", [[1, 1000, "the first deal"]]], ["drv", "Thai driver's license", [[1, 500, "the first deal"]]], ["us", "US visa", [[1, 2000, "the first deal"]]], ["sch", "Schengen visa", [[1, 1500, "the first deal"]]], ["ins", "Health insurance", [[1, 500, "the first deal"]]], ["bor", "Border run", [[1, 500, "the first deal"]]], ["elite", "Elite visa", [[1, 9500, "the first deal"]]]], "th": [["pens", "วีซ่าเกษียณ", [[1, 4000, "ทำวีซ่า"], [4, 250, "รายงานตัว 90 วัน"], [1, 200, "Re-entry Permit"], [1, 1000, "ต่อวีซ่า"], [12, 500, "ประกันสุขภาพ ถ้าลูกค้าทำกับเรา"]]], ["sch", "วีซ่าเชงเก้น", [[1, 1500, "ดีลแรก"]]], ["us", "วีซ่าอเมริกา", [[1, 2000, "ดีลแรก"]]], ["acc", "บัญชี", [[1, 1000, "ชำระครั้งแรก"], [12, 250, "ทำบัญชีรายเดือน"], [2, 250, "รายงานครึ่งปี ภ.ง.ด.51"], [1, 750, "ปิดงบประจำปีและตรวจสอบโดย CPA"]]], ["stud", "วีซ่านักเรียน", [[1, 2000, "ทำวีซ่า"], [4, 250, "รายงานตัว 90 วัน"], [1, 200, "Re-entry Permit"], [1, 2000, "ต่อวีซ่า"], [12, 300, "ประกันสุขภาพ ถ้าลูกค้าทำกับเรา"]]], ["adv", "ทนายความ", [[1, 3000, "ดีลแรก"]]], ["law", "ที่ปรึกษากฎหมาย", [[1, 1000, "ดีลแรก"]]], ["drv", "ใบขับขี่ไทย", [[1, 500, "ดีลแรก"]]], ["ins", "ประกันสุขภาพ", [[1, 500, "ดีลแรก"]]], ["bor", "บอร์เดอร์รัน", [[1, 500, "ดีลแรก"]]], ["elite", "วีซ่า Thailand Privilege (Elite)", [[1, 9500, "ดีลแรก"]]]]}[lang];
  const T = {
    ru: { of: ' за ', year: 'за первый год', deal: 'за первую сделку', from: 'от ', one: 'За одного клиента!', many: n => `За ${n} ${ppl(n)}`, mult: (a, b) => `10 человек: <b>от ${a} ฿</b>, 100: <b>от ${b} ฿</b>`, each: (e, m) => `Партнёр получил ${e} ฿, вам ${m} ฿`, sum: s => `Вам ${s} ฿ в месяц`, add: (e, m) => `Каждый новый партнёр, который получает ${e} ฿ в месяц, добавляет вам ещё ${m} ฿.` },
    en: { of: ' for ', year: 'in the first year', deal: 'for the first deal', from: 'from ', one: 'For one client!', many: n => `For ${n} people`, mult: (a, b) => `10 people: <b>from ${a} ฿</b>, 100: <b>from ${b} ฿</b>`, each: (e, m) => `Partner earned ${e} ฿, you get ${m} ฿`, sum: s => `You get ${s} ฿ a month`, add: (e, m) => `Every new partner who earns ${e} ฿ a month brings you another ${m} ฿.` },
    th: { of: ' สำหรับ ', year: 'ในปีแรก', deal: 'สำหรับดีลแรก', from: 'ตั้งแต่ ', one: 'จากลูกค้า 1 คน!', many: n => `สำหรับ ${n} คน`, mult: (a, b) => `10 คน: <b>ตั้งแต่ ${a} ฿</b>, 100 คน: <b>ตั้งแต่ ${b} ฿</b>`, each: (e, m) => `พาร์ทเนอร์ได้รับ ${e} ฿ คุณได้ ${m} ฿`, sum: s => `คุณได้ ${s} ฿ ต่อเดือน`, add: (e, m) => `พาร์ทเนอร์ใหม่ทุกคนที่ได้รับ ${e} ฿ ต่อเดือน จะเพิ่มรายได้ให้คุณอีก ${m} ฿` }
  }[lang];
  const chips = id('svc-chips'), cnt = id('cnt');
  chips.innerHTML = SVC.map((s, i) => `<label><input type="radio" name="svc" value="${i}"${i ? '' : ' checked'}><span>${s[1]}</span></label>`).join('');
  let last = 1;
  const calc = () => {
    const s = SVC[+$('[name=svc]:checked', chips).value], ok = /^[1-9]\d{0,2}$/.test(cnt.value.trim()); if (ok) last = +cnt.value;
    id('cnt-err').hidden = ok; const one = s[2].reduce((a, r) => a + r[0] * r[1], 0), n = last;
    id('sum').textContent = T.from + fmt(one * n) + ' ฿'; id('period').textContent = s[2].length > 1 ? T.year : T.deal;
    id('badge').textContent = n === 1 ? T.one : T.many(n); id('mult').innerHTML = T.mult(fmt(one * 10), fmt(one * 100)); id('mult').style.visibility = n === 1 ? '' : 'hidden';
    id('why-list').innerHTML = s[2].map(r => `<li>${r[0] > 1 ? r[0] + ' × ' : ''}${fmt(r[1])} ฿${T.of}${r[2]}</li>`).join('');
  };
  chips.addEventListener('change', calc); cnt.addEventListener('input', calc);
  const step = d => { cnt.value = Math.min(999, Math.max(1, last + d)); calc(); };
  id('cnt-minus').addEventListener('click', () => step(-1)); id('cnt-plus').addEventListener('click', () => step(1)); calc();
  const why = on => { id('why').hidden = !on; id('why-btn').setAttribute('aria-expanded', on); };
  id('why-btn').addEventListener('click', () => why(id('why').hidden)); id('why-close').addEventListener('click', () => why(false));
  $$('[data-open-why]').forEach(a => a.addEventListener('click', () => why(true)));
  const N = id('inv-n'), E = id('inv-e'), inv = () => {
    const e = +E.value, m = Math.round(e * .05); id('inv-n-out').textContent = N.value; id('inv-e-out').textContent = fmt(e) + ' ฿';
    id('inv-each').textContent = T.each(fmt(e), fmt(m)); id('inv-sum').textContent = T.sum(fmt(N.value * m)); id('inv-mult').textContent = T.add(fmt(e), fmt(m));
  };
  N.addEventListener('input', inv); E.addEventListener('input', inv); inv();
  // стрелки и счётчик на фото: переключают те же вкладки
  {
    const st = $('.sp-stage'), tb = $$('.sp-switch [role=tab]');
    if (st && tb.length) {
      const n = document.createElement('div'); n.className = 'spn'; const ic = k => `<svg class="i"><use href="#i-${k}"/></svg>`;
      n.innerHTML = `<button type="button" class="ar pv" aria-label="←">${ic('left')}</button><button type="button" class="ar nx" aria-label="→">${ic('arrow')}</button><b></b>`; st.append(n);
      const at = () => tb.findIndex(t => t.getAttribute('aria-selected') === 'true');
      const show = () => { const l = tb[0].parentNode, t = tb[at()]; if (!t) return; $('b', n).textContent = at() + 1 + '/' + tb.length; if (l.scrollWidth > l.clientWidth) l.scrollTo({ left: t.offsetLeft - 15, behavior: 'smooth' }); };
      $$('.ar', n).forEach((b, k) => b.addEventListener('click', () => tb[(at() + (k ? 1 : -1) + tb.length) % tb.length].click()));
      tb.forEach(t => new MutationObserver(show).observe(t, { attributes: true, attributeFilter: ['aria-selected'] })); show();
    }
  }
  const tabs = $$('.sp-switch [role=tab]'), go = i => tabs.forEach((t, n) => { t.setAttribute('aria-selected', n === i); t.tabIndex = n === i ? 0 : -1; id(t.getAttribute('aria-controls')).hidden = n !== i; });
  tabs.forEach((t, i) => { t.addEventListener('click', () => go(i)); t.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { const k = (i + d + tabs.length) % tabs.length; go(k); tabs[k].focus(); } }); });
  const w = $$('.rot .w'); let k = 0; if (w.length && !matchMedia('(prefers-reduced-motion:reduce)').matches) setInterval(() => { w[k].classList.remove('on'); k = (k + 1) % w.length; w[k].classList.add('on'); }, 2200);
  // заявка партнёра: тоже через WhatsApp
  const dlg = id('signup'), f = id('su-form');
  document.addEventListener('click', e => { if (e.target.closest('[data-cta=register]')) { e.preventDefault(); dlg.showModal(); } else if (e.target === dlg || e.target.closest('.su-x')) dlg.close(); });
  f.addEventListener('submit', e => {
    e.preventDefault(); if (!f.reportValidity()) return; const o = [$('.su-h').textContent.trim()];
    $$('input', f).forEach(i => { if (i.name === 'website' || !i.value.trim() || i.type === 'checkbox' || (i.type === 'radio' && !i.checked)) return; const s = $('span', i.closest('label')); o.push(i.type === 'radio' ? s.textContent : `${s.firstChild.textContent.trim()}: ${i.value.trim()}`); });
    window.open('https://wa.me/66900520052?text=' + encodeURIComponent(o.join('\n')), '_blank', 'noopener'); dlg.close();
  });
})();
