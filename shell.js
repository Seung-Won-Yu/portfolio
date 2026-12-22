// Keep incoming links to the previous sections usable.
const aliases = {
  profile: 'about', skills: 'career', projects: 'work', 'all-projects': 'work',
  cover: 'top', overview: 'top', review: 'draft', delivery: 'deploy',
  'preview-badajari': 'preview-haewang', 'query-plan': 'implementation',
  conflict: 'draft', problem: 'stats', 'copy-check': 'implementation', verification: 'renewal'
};
const hash = location.hash.slice(1);
if (!document.getElementById(hash) && Object.hasOwn(aliases, hash)) {
  const target = document.getElementById(aliases[hash]);
  if (target) {
    history.replaceState(history.state, '', '#' + target.id);
    target.scrollIntoView({behavior: 'instant'});
  }
}

const menu = document.querySelector('.top');
const sections = [...menu.querySelectorAll('nav a')].map(a => [a, document.querySelector(a.hash)]);
const lastSection = document.querySelector('#career') || sections.at(-1)[1];
let lastScroll = scrollY;
function updateMenu() {
  const y = scrollY;
  // Some anchors reserve a header-sized gap. Keep the destination's menu
  // visible in that gap, whichever direction the link was followed from.
  const height = menu.offsetHeight;
  const target = document.querySelector(':target');
  const atAnchor = target && Math.abs(target.getBoundingClientRect().top - height) <= 1 &&
    parseFloat(getComputedStyle(target).scrollMarginTop) === height;
  if (atAnchor) menu.classList.remove('hide');
  else if (y !== lastScroll) menu.classList.toggle('hide', y > lastScroll && y > innerHeight / 2);
  lastScroll = y;
  const sampleY = atAnchor ? height + 1 : height / 2;
  menu.classList.toggle('scrolled', y > 0);
  const compact = innerWidth <= 860 || y > 0;
  let tone;
  for (const a of menu.querySelectorAll('a')) {
    const r = a.getBoundingClientRect();
    if (!r.width) continue;
    if (!compact || tone === undefined) {
      const below = document.elementsFromPoint(r.left + r.width/2, sampleY)
        .find(el => !el.closest('.top,.progress,.peek,.screen-viewer'));
      tone = below?.closest('.hot') ? 'hot' : below?.closest('.dark,.p-stage,.p-media') ? 'dark' : 'paper';
    }
    a.classList.toggle('light', tone !== 'paper');
  }
  menu.classList.toggle('over-dark', compact && tone === 'dark');
  menu.classList.toggle('over-hot', compact && tone === 'hot');
  let current;
  for (const [link, section] of sections) {
    if (section.id !== 'contact' && section.getBoundingClientRect().top <= innerHeight/2) current = link;
  }
  if (lastSection.getBoundingClientRect().bottom <= innerHeight/2) current = menu.querySelector('[href="#contact"]');
  for (const [link] of sections) {
    if (link === current) link.setAttribute('aria-current', 'true');
    else link.removeAttribute('aria-current');
  }
}
menu.classList.remove('light');
menu.addEventListener('focusin', () => menu.classList.remove('hide'));
addEventListener('scroll', updateMenu, {passive:true});
addEventListener('resize', updateMenu);
addEventListener('pageshow', updateMenu);
document.fonts.ready.then(updateMenu);
updateMenu();
