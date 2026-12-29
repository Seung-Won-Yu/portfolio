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
  let tx = 5, ty = -13, cx = tx, cy = ty, raf = 0;
  const tick = () => {
    cx += (tx - cx) * .08; cy += (ty - cy) * .08;
    board.style.setProperty('--rx', cx.toFixed(2) + 'deg');
    board.style.setProperty('--ry', cy.toFixed(2) + 'deg');
    raf = Math.abs(tx - cx) + Math.abs(ty - cy) > .02 ? requestAnimationFrame(tick) : 0;
  };
  hero.addEventListener('pointermove', e => {
    const r = hero.getBoundingClientRect();
    board.classList.add('live');
    tx = 5 - ((e.clientY - r.top) / r.height - .5) * 9;
    ty = -13 + ((e.clientX - r.left) / r.width - .5) * 16;
    if (!raf) raf = requestAnimationFrame(tick);
  });
  hero.addEventListener('pointerleave', () => { tx = 5; ty = -13; if (!raf) raf = requestAnimationFrame(tick); });
}

// 첫 화면 틀: 프로젝트 화면을 차례로 바꾼다. 올려 두거나 초점이 들어오면 멈춘다.
const scene = document.querySelector('.scene3d');
if (scene) {
  const dots = [...scene.querySelectorAll('.shot-dots button')];
  let at = 0, timer = 0;
  const show = i => {
    at = (i + dots.length) % dots.length;
    scene.dataset.at = at;
    dots.forEach((d, n) => d.setAttribute('aria-pressed', String(n === at)));
  };
  const stop = () => { clearInterval(timer); timer = 0; };
  const play = () => {
    if (timer || matchMedia('(prefers-reduced-motion:reduce)').matches) return;
    timer = setInterval(() => show(at + 1), 4500);
  };
  dots.forEach((d, n) => d.addEventListener('click', () => { show(n); stop(); }));
  scene.addEventListener('pointerenter', stop);
  scene.addEventListener('pointerleave', play);
  scene.addEventListener('focusin', stop);
  scene.addEventListener('focusout', play);
  document.addEventListener('visibilitychange', () => document.hidden ? stop() : play());
  play();
}
