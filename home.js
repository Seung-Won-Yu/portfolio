// 첫 화면의 프로젝트 무대: 탭을 누르면 화면과 한 줄 성과가 바뀐다.
const stage = document.querySelector('.stage');
if (stage) {
  const tabs = [...stage.querySelectorAll('[role="tab"]')];
  const show = tab => {
    stage.dataset.on = tab.dataset.p;
    for (const t of tabs) t.setAttribute('aria-selected', String(t === tab));
  };
  for (const tab of tabs) {
    tab.addEventListener('click', () => show(tab));
    tab.addEventListener('keydown', e => {
      const step = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!step) return;
      const next = tabs[(tabs.indexOf(tab) + step + tabs.length) % tabs.length];
      next.focus(); show(next);
    });
  }
}
// 대표 프로젝트의 고치기 전·후 단추
for (const feat of document.querySelectorAll('.feat')) {
  const buttons = [...feat.querySelectorAll('[data-set]')];
  for (const b of buttons) b.addEventListener('click', () => {
    feat.dataset.state = b.dataset.set;
    for (const o of buttons) o.setAttribute('aria-pressed', String(o === b));
  });
}
// 첫 화면 입체물: 포인터 위치에 따라 기울기를 부드럽게 따라간다.
const board = document.querySelector('.board');
const hero = document.querySelector('.hero');
if (board && matchMedia('(hover:hover) and (prefers-reduced-motion:no-preference) and (min-width:861px)').matches) {
  let tx = 7, ty = -17, cx = tx, cy = ty, raf = 0;
  const tick = () => {
    cx += (tx - cx) * .08; cy += (ty - cy) * .08;
    board.style.setProperty('--rx', cx.toFixed(2) + 'deg');
    board.style.setProperty('--ry', cy.toFixed(2) + 'deg');
    raf = Math.abs(tx - cx) + Math.abs(ty - cy) > .02 ? requestAnimationFrame(tick) : 0;
  };
  hero.addEventListener('pointermove', e => {
    const r = hero.getBoundingClientRect();
    board.classList.add('live');
    tx = 7 - ((e.clientY - r.top) / r.height - .5) * 12;
    ty = -17 + ((e.clientX - r.left) / r.width - .5) * 22;
    if (!raf) raf = requestAnimationFrame(tick);
  });
  hero.addEventListener('pointerleave', () => { tx = 7; ty = -17; if (!raf) raf = requestAnimationFrame(tick); });
}
