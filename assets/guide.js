'use strict';
const one = selector => document.querySelector(selector);
const many = selector => [...document.querySelectorAll(selector)];
const labels = {
  included: 'Включено', extra: 'Отдельно', unknown: 'Уточнить',
  next_package: 'В пакете выше', not_applicable: 'Неприменимо', partial: 'Частично'
};
const choices = many('.choice select');
function compare() {
  updateQuestion();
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
  const numberOnly = /^\d+$/.test(term);
  for (const row of projects) {
    const m = Number(row.dataset.area);
    const band = !m ? '' : m < 80 ? '1' : m <= 120 ? '2' : '3';
    const link = row.querySelector('a');
    const number = link.textContent.match(/№\s*(\d+)/)?.[1];
    const byName = clean(link.textContent).includes(term);
    const byId = new URL(link.href).pathname.endsWith('/' + term + '/');
    const show = (numberOnly ? number === term : byName || byId)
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
  if (target && target.id === 'assistant') {
    one('.ask').open = true;
    target.scrollIntoView();
  } else if (target && target.tagName === 'DETAILS') {
    target.open = true;
    target.scrollIntoView();
  }
}
window.addEventListener('hashchange', openTarget);
many('a[href^="#"]').forEach(a => a.addEventListener('click', () => {
  if (a.hash === location.hash) openTarget();
}));
one('.print').addEventListener('click', () => window.print());
// Составляем запрос локально. Сайт не отправляет его в чат.
function updateQuestion() {
  const offers = choices.map((select, i) => {
    const option = select.selectedOptions[0];
    const item = option.dataset;
    const name = item.name + ', ' + option.text.split(' · ')[0];
    const primary = item.url;
    const extras = option.value.startsWith('concept-')
      ? ['https://keystroy.ru/proekty/proekt-konczept/', 'https://keystroy.ru/proekty/modulnye-doma/']
      : ['https://keystroy.ru/proekty/doma-iz-gazobetona/'];
    return (i ? 'Б. ' : 'А. ') + name + ', ' + item.area + ' м² внутри, ' + item.price
      + '\n' + [primary, ...extras.filter(x => x !== primary)].join('\n')
      + (option.value.startsWith('concept-') ? '\n' + item.note + ' Условия проверены 26.12.2026.' : '')
      + '\nДата проверки цены — ' + item.date
      + (location.hostname === 'tdslibra.github.io' ? ' · ' + new URL('data/' + option.value + '.json', location.href).href : '');
  });
  const same = choices[0].value === choices[1].value;
  const ask = same ? 'Разбери предложение' : 'Сравни два предложения';
  one('#question').value = [
    ask + ' Кейстрой в Петербурге и Ленобласти. Мне нужен дом с отделкой, работающим отоплением, водой, санузлом и электричеством.',
    ...(same ? [offers[0]] : offers),
    'Открой первоисточники и укажи дату проверки. Если не можешь открыть, прямо скажи об этом. Данные выше взяты из справочника System Forge × Кейстрой. Сохрани оговорку «от», отдели помещения от террас. При индивидуальном расчёте сравни только состав работ. Не подставляй цену другого пакета и не вычисляй разницу.',
    'Покажи, что входит в цену, за что доплачивать и какие строки пока без суммы. Отдельно проверь основание, доставку, кран и монтаж, входную дверь, отделку, внутренние сети, наружные подключения и пуск. Приведи ссылки рядом с выводами. Не считай неизвестные работы бесплатными.',
    'Что мешает подтвердить итоговую цену и день заезда? Составь короткий запрос исполнителю, чтобы получить недостающие суммы и даты.'
  ].join('\n\n');
  one('#copied').textContent = '';
}
one('#copy').addEventListener('click', async () => {
  const field = one('#question');
  const text = field.value;
  try {
    await navigator.clipboard.writeText(text);
    if (text === field.value) one('#copied').textContent = 'Запрос скопирован';
  } catch {
    field.focus();
    field.select();
    one('#copied').textContent = 'Текст выделен. Скопируйте его вручную.';
  }
});

const scheduleFields = ['target', 'home', 'power', 'water', 'days'];
const prerequisites = ['home', 'power', 'water'];
const names = {target:'дата заезда', home:'дом', power:'электричество',
  water:'вода и канализация', days:'длительность пуска и приёмки'};
const dayMs = 86400000;
const firstDay = Date.parse('0001-01-01') / dayMs;
const lastDay = Date.parse('9999-12-31') / dayMs;
const units = new Intl.PluralRules('ru');
const dayCount = number => number + ' ' + ({one:'день',few:'дня',many:'дней'})[units.select(number)];
const formatDate = day => new Date(day * dayMs).toLocaleDateString('ru-RU', {
  timeZone:'UTC', day:'numeric', month:'long', year:'numeric'
});
function schedule() {
  const field = key => document.getElementById(key);
  const write = (key, text) => {field(key).textContent = text;};
  for (const key of ['margin','limit','bottleneck','missing']) write(key, '');
  const bad = scheduleFields.find(key => !field(key).validity.valid);
  if (bad) {
    write('finish','Проверьте поле «' + names[bad] + '»');
    write('missing', bad === 'days' ? 'Введите целое число от нуля.' : 'Нужна полная календарная дата.');
    return;
  }
  const dates = {};
  for (const key of scheduleFields) {
    const raw = field(key).valueAsNumber;
    dates[key] = Number.isFinite(raw) ? (key === 'days' ? raw : raw / dayMs) : null;
  }
  const {days, target} = dates;
  const known = prerequisites.filter(k => dates[k] !== null);
  const missing = scheduleFields.filter(k => dates[k] === null);
  const last = known.length ? Math.max(...known.map(k => dates[k])) : null;
  const bound = last === null ? null : last + (days ?? 0);
  const latest = target === null || days === null ? null : target - days;
  const complete = days !== null && known.length === 3;
  if ((bound !== null && bound > lastDay) || (latest !== null && latest < firstDay)) {
    write('finish','Проверьте длительность и год');
    write('missing','Результат выходит за пределы календаря.');
    return;
  }
  const late = known.filter(k => target !== null && dates[k] + (days ?? 0) > target);
  write('finish', bound === null ? 'Когда можно заехать' :
    (complete ? 'Заезд ' : 'Не раньше ') + formatDate(bound));
  if (complete && target !== null) {
    const margin = target - bound;
    write('margin', margin === 0 ? 'Успеваете впритык. Запаса нет.' :
      (margin < 0 ? 'Опоздание на ' : 'Запас — ') + dayCount(Math.abs(margin)) + '.');
  } else if (late.length) write('margin','Уже по известным датам к цели не успеть.');
  if (latest !== null) write('limit','Дом и сети нужны не позднее ' + formatDate(latest));
  if (last !== null) {
    const slow = known.filter(k => dates[k] === last).map(k => names[k]).join(', ');
    const tasks = {home:'готовность дома', power:'подачу электричества', water:'подключение воды и канализации'};
    const steps = late.map(k => tasks[k] + (days === null ? ' минимум на ' : ' на ') + dayCount(dates[k] + (days ?? 0) - target));
    write('bottleneck', (known.length===3 ? 'Последний этап перед пуском — ' : 'Позже всего из известных дат — ') + slow + '.'
      + (late.length ? ' Чтобы успеть, перенесите на более раннюю дату ' + steps.join(', ') + '.' : ''));
  }
  if (missing.length) write('missing', known.length === 0 && days === null && target === null
    ? 'Введите даты из графика или подставьте учебный пример. Неизвестные поля оставьте пустыми.'
    : 'Осталось уточнить — ' + missing.map(k => names[k]).join(', ') + '.');
}
function fillSchedule(values) {
  scheduleFields.forEach((id, i) => { document.getElementById(id).value = values[i] || ''; });
  one('#scenario').textContent = values.length ? 'Учебный пример · 2027' : 'Ваш график';
  schedule();
}
one('#sample').addEventListener('click', () => fillSchedule(['2027-09-01','2027-08-20','2027-08-28','2027-08-27','7']));
one('#clear').addEventListener('click', () => fillSchedule([]));
many('.calendar input').forEach(input => input.addEventListener('input', () => {
  one('#scenario').textContent = one('#scenario').textContent.includes('пример') ? 'Изменённый пример' : 'Ваш график';
  schedule();
}));
schedule();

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
