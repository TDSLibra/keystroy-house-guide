'use strict';
(() => {
  const form = document.querySelector('.kb-filter');
  const query = form.querySelector('input');
  const technology = form.querySelector('select');
  const count = form.querySelector('output');
  const empty = document.querySelector('.kb-empty');
  const normal = value => value.toLocaleLowerCase('ru').replace(/ё/g, 'е').trim();
  const items = Array.from(document.querySelectorAll('.kb-card'), card => ({
    card, words: normal(card.textContent), kind: card.dataset.kind
  }));
  function update() {
    const words = normal(query.value).split(/\s+/);
    let n = 0;
    for (const item of items) {
      const matches = (!technology.value || item.kind === technology.value) &&
        words.every(word => item.words.includes(word));
      item.card.hidden = !matches;
      if (matches) n++;
    }
    count.textContent = 'Найдено ' + n + ' из ' + items.length;
    empty.hidden = n !== 0;
  }
  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('input', update);
  form.addEventListener('reset', () => requestAnimationFrame(update));
  form.hidden = false;
  update();
})();
