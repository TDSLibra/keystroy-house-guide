'use strict';
const one = selector => document.querySelector(selector);
const many = selector => [...document.querySelectorAll(selector)];
const labels = {
  included: 'Включено', extra: 'Отдельно', unknown: 'Уточнить',
  next_package: 'В пакете выше', not_applicable: 'Неприменимо', partial: 'Частично'
};
const choices = many('.choice select');
function compare() {
  choices.forEach((select, i) => {
    const item = select.selectedOptions[0].dataset;
    const box = select.parentElement;
    box.querySelector('label span').textContent = item.name + ' · ' + select.selectedOptions[0].text.split(' · ')[0];
    box.querySelector('strong').textContent = item.price;
    const link = box.querySelector('a');
    link.href = item.url;
    link.textContent = item.area + ' м² внутри ↗';
    box.querySelector('p').textContent = item.note;
    many('.matrix thead th')[i + 1].textContent = (i ? 'Б · ' : 'А · ') + item.name;
  });
  let count = 0;
  for (const row of many('.matrix tbody tr')) {
    const statuses = choices.map(select => row.getAttribute('data-' + select.value));
    row.hidden = one('#diff').checked && statuses[0] === statuses[1];
    if (!row.hidden) count++;
    statuses.forEach((status, i) => {
      const cell = row.cells[i + 1];
      cell.textContent = labels[status];
      cell.className = status;
    });
  }
  one('#counter').textContent = count ? 'Показано позиций — ' + count : 'Различий в статусах нет';
}
choices.forEach(select => select.addEventListener('change', compare));
one('#diff').addEventListener('change', compare);
const clean = text => text.toLowerCase().replaceAll('ё', 'е').replace(/[\s№]+/g, '');
const search = one('#search'), tech = one('#tech'), area = one('#area'), more = one('#more');
const projects = many('.list tbody tr');
let expanded = false;
function filter() {
  let n = 0;
  const term = clean(search.value);
  for (const row of projects) {
    const m = Number(row.dataset.area);
    const band = !m ? '' : m < 80 ? '1' : m <= 120 ? '2' : '3';
    const show = clean(row.querySelector('a').textContent).includes(term)
      && (!tech.value || row.dataset.tech === tech.value) && (!area.value || band === area.value);
    if (show) n++;
    row.hidden = !show || (!expanded && n > 10);
  }
  one('#results').textContent = 'Найдено ' + n + ' из ' + projects.length;
  one('#empty').hidden = n > 0;
  more.hidden = n <= 10;
  more.textContent = expanded ? 'Свернуть список' : 'Показать все (' + n + ')';
  more.setAttribute('aria-expanded', String(expanded));
}
for (const control of [search, tech, area]) {
  control.addEventListener('input', () => { expanded = false; filter(); });
}
one('#reset').addEventListener('click', () => {
  search.value = tech.value = area.value = '';
  expanded = false;
  filter();
  search.focus();
});
more.addEventListener('click', () => {
  expanded = !expanded;
  filter();
  if (!expanded) one('#catalog').scrollIntoView();
});
function openTarget() {
  const target = document.getElementById(location.hash.slice(1));
  if (target && target.tagName === 'DETAILS') {
    target.open = true;
    target.scrollIntoView();
  }
}
window.addEventListener('hashchange', openTarget);
many('a[href^="#"]').forEach(a => a.addEventListener('click', () => {
  if (a.hash === location.hash) openTarget();
}));
one('.print').addEventListener('click', () => window.print());
compare();
filter();
openTarget();
document.documentElement.classList.add('ready');
let openedForPrint = false;
window.addEventListener('beforeprint', () => {
  openedForPrint = !one('#checklist').open;
  one('#checklist').open = true;
});
window.addEventListener('afterprint', () => {
  if (openedForPrint) one('#checklist').open = false;
});
