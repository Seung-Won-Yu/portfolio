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
