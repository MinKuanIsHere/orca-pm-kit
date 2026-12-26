const views = { zh: document.getElementById('zh'), en: document.getElementById('en') };
const words = {
  zh: { copy: '複製', done: '已複製', failed: '請手動複製', said: (name) => `已複製 ${name}`, help: '無法複製，請展開後手動選取' },
  en: { copy: 'Copy', done: 'Copied', failed: 'Copy by hand', said: (name) => `Copied ${name}`, help: 'Could not copy. Open the text and select it by hand.' },
};
const current = () => (views.en.hidden ? 'zh' : 'en');

function show(lang) {
  for (const key in views) views[key].hidden = key !== lang;
  document.documentElement.lang = views[lang].lang;
  document.title = views[lang].dataset.title;
}

// #en and #en-<section> open the English text; #zh and #<section> the Chinese one.
function followHash() {
  const id = location.hash.slice(1);
  const lang = /^en(-|$)/.test(id) ? 'en' : 'zh';
  const target = id && document.getElementById(id);
  if (lang !== current()) {
    show(lang);
    if (target) target.scrollIntoView({ behavior: 'instant' });
  }
  markPlace();
}

// Mark the section being read in the top bar, and return its name without the language.
function markPlace() {
  const links = [...views[current()].querySelectorAll('.places a')];
  const atEnd = innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
  let now = atEnd ? links.length - 1 : -1;
  if (!atEnd) links.forEach((link, i) => { if (document.querySelector(link.hash).getBoundingClientRect().top < innerHeight / 3) now = i; });
  links.forEach((link, i) => {
    if (i === now) link.setAttribute('aria-current', 'true');
    else link.removeAttribute('aria-current');
  });
  return now < 0 ? '' : links[now].hash.slice(1).replace(/^en-/, '');
}

// Keep the reader in the same section when the language changes.
for (const link of document.querySelectorAll('.switch')) {
  link.addEventListener('click', (event) => {
    event.preventDefault();
    const next = current() === 'zh' ? 'en' : 'zh';
    const place = scrollY > 0 ? markPlace() : '';
    history.pushState(null, '', '#' + (place ? (next === 'en' ? 'en-' : '') + place : next));
    followHash();
    views[next].querySelector('.switch').focus({ preventScroll: true });
  });
}
addEventListener('popstate', followHash);
addEventListener('hashchange', followHash);
addEventListener('scroll', markPlace, { passive: true });
followHash();

// The clipboard API can be missing or refused, so fall back to a selection copy.
async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const area = document.createElement('textarea');
    area.value = text;
    area.style.cssText = 'position:fixed;top:0;opacity:0';
    document.body.append(area);
    area.select();
    const done = document.execCommand('copy');
    area.remove();
    return done;
  }
}
for (const button of document.querySelectorAll('.prompt button')) {
  button.addEventListener('click', async () => {
    const view = button.closest('[data-title]');
    const say = words[view.id];
    const done = await copy(button.parentElement.querySelector('pre').textContent);
    button.focus({ preventScroll: true });
    button.textContent = done ? say.done : say.failed;
    view.querySelector('.copied').textContent = done ? say.said(button.dataset.name) : say.help;
    setTimeout(() => { button.textContent = say.copy; }, 2000);
  });
}
