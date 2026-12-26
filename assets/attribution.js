(() => {
  'use strict';
  const base = '/keystroy-house-guide/';
  const origin = 'https://tdslibra.github.io';
  if (location.origin !== origin || !location.pathname.startsWith(base)) return;
  const page = location.pathname.slice(base.length).replace(/index\.html$/, '');
  const pages = new Map([
    ['', 'home'], ['services/', 'services'], ['completed-houses/', 'completed-houses'],
    ...['visit','example','checklist','comparison','gazobeton','modulnyj-dom'].map(s => ['guides/' + s + '/', s])
  ]);
  if (!pages.has(page)) return;
  const section = pages.get(page);
  const releases = 'https://github.com/TDSLibra/keystroy-house-guide/releases/latest/download/';
  const downloads = new Map([
    [releases + 'find-keystroy-houses.zip', 'guide_find_zip'],
    [releases + 'compare-house-offers.zip', 'guide_compare_zip']
  ]);
  let goal = () => {};
  // Keep the clean source URL in the HTML, editor, data and comparison prompt.
  // Change only a visitor's chosen link, with no form data or inbound identifiers.
  function follow(e) {
    if (e.type === 'auxclick' && e.button !== 1) return;
    const a = e.target.closest?.('a[href]');
    if (!a) return;
    const url = new URL(a.href, location.href);
    const active = e.type !== 'contextmenu';
    if (downloads.has(url.href)) {
      if (active) goal(downloads.get(url.href));
      return;
    }
    if (url.origin !== 'https://keystroy.ru' || url.username || url.password) return;
    const kind = a.closest('.choice') ? 'compare' :
      url.pathname.startsWith('/proekty/') ? 'project' :
      url.pathname.startsWith('/gotovye-proekty/') ? 'built' :
      url.pathname.startsWith('/uslugi/') ? 'service' : 'site';
    url.searchParams.set('utm_source','keystroy_guide');
    url.searchParams.set('utm_medium','referral');
    url.searchParams.set('utm_campaign','house_guide');
    url.searchParams.set('utm_content', section + '_' + kind);
    a.href = url.href;
    if (active) goal('guide_to_keystroy');
  }
  for (const event of ['click','auxclick','contextmenu']) document.addEventListener(event, follow, true);
  document.addEventListener('change', e => {
    if (e.target.matches('#offer0,#offer1')) goal('guide_compare');
  });

  // Dedicated to this Pages project. Never send these hits to the company site counter.
  const counterId = 115845207;
  if (!Number.isSafeInteger(counterId) || counterId < 1 || navigator.globalPrivacyControl || navigator.doNotTrack === '1') return;
  const key = 'ks-house-guide:analytics:v1';
  const storage = {
    read() {try {return localStorage.getItem(key);} catch {return null;}},
    save(value) {try {localStorage.setItem(key, value);} catch { /* Per-page choice. */ }}
  };
  let enabled = false;
  function enable() {
    // Only the two official diagnostics flags may bypass the query-string guard.
    if (enabled || (location.search && !/^\?_ym_debug=[12]$/.test(location.search)) ||
        (location.hash && !document.getElementById(location.hash.slice(1)))) return;
    enabled = true;
    const ym = window.ym = window.ym || function () {(ym.a = ym.a || []).push(arguments);};
    ym.l = Date.now();
    const tag = document.createElement('script');
    tag.async = true;
    tag.referrerPolicy = 'no-referrer';
    tag.src = 'https://mc.yandex.ru/metrika/tag.js?id=' + counterId;
    document.head.appendChild(tag);
    const clean = origin + base + page;
    let referer = '';
    try {referer = new URL(document.referrer).origin + '/';} catch { /* Direct visit. */ }
    ym(counterId, 'init', {defer:true, webvisor:false, clickmap:false, trackLinks:false, trackHash:false, url:clean, referrer:referer});
    ym(counterId, 'hit', clean, {referer, title:document.title});
    goal = name => ym(counterId, 'reachGoal', name);
  }
  const panel = document.createElement('aside');
  panel.className = 'wrap analytics-choice';
  panel.setAttribute('aria-label','Статистика справочника');
  panel.innerHTML = '<p>Разрешить Яндекс Метрике использовать cookie для статистики просмотров, сравнений и переходов? Вебвизор выключен. <a href="https://yandex.ru/legal/confidential/ru/" rel="noreferrer">Как Яндекс использует данные</a></p>' +
    '<button type="button">Разрешить</button> <button type="button">Без аналитики</button>';
  const settings = document.createElement('button');
  settings.type = 'button';
  settings.className = 'analytics-settings';
  settings.textContent = 'Настройки статистики';
  const show = () => {document.querySelector('header').after(panel); settings.hidden = true;};
  settings.onclick = () => {show(); panel.scrollIntoView({block:'center'}); panel.querySelector('button').focus();};
  (document.querySelector('footer .wrap > div:last-child') || document.querySelector('footer')).append(settings);
  panel.querySelectorAll('button').forEach((btn, i) => {
    btn.onclick = () => {
      storage.save(i === 0 ? 'yes' : 'no');
      panel.remove();
      settings.hidden = false;
      if (i === 0) enable();
      else if (enabled) {goal = () => {}; location.reload();}
    };
  });
  window.addEventListener('storage', e => {
    if (enabled && (e.key === key || e.key === null) && e.newValue !== 'yes') {
      goal = () => {};
      location.reload();
    }
  });
  const choice = storage.read();
  if (choice === 'yes') enable();
  else if (choice !== 'no') show();
})();
