// 표지 주황 점의 위치와 크기를 재서 주황 화면이 거기서 열리게 함
(function(){
  var o=document.querySelector('.opening'),cv=document.querySelector('.cover'),dot=cv&&cv.querySelector('.giant i');
  if(!o||!dot)return;
  function place(){
    var mark=document.createElement('span');mark.style.cssText='display:inline-block;width:0;height:0;vertical-align:baseline';
    dot.insertBefore(mark,dot.firstChild);
    var m=mark.getBoundingClientRect(),cr=cv.getBoundingClientRect();dot.removeChild(mark);
    var cs=getComputedStyle(dot),x=document.createElement('canvas').getContext('2d');
    x.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;
    var t=x.measureText('.'),w=t.actualBoundingBoxRight+t.actualBoundingBoxLeft,h=t.actualBoundingBoxAscent+t.actualBoundingBoxDescent;
    o.style.setProperty('--dx',(m.left-cr.left-t.actualBoundingBoxLeft+w/2)+'px');
    o.style.setProperty('--dy',(m.bottom-cr.top-t.actualBoundingBoxAscent+h/2)+'px');
    o.style.setProperty('--dr',(Math.max(w,h)/2)+'px');
  }
  place();
  (document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(place);
  addEventListener('resize',place);
})();


// 왼쪽 글이 화면 가운데를 지날 때 오른쪽 무대의 화면을 바꿈
(function(){
  const items = [...document.querySelectorAll('.p-item')];
  const panels = [...document.querySelectorAll('.p-media')];
  if(!items.length)return;
  // 날짜는 어느 폭에서나 제목 위에 둔다.
  const compact = matchMedia('(max-width: 860px)');
  const sticky = matchMedia('(min-height: 481px) and (prefers-reduced-motion: no-preference)');
  const stage = document.querySelector('.p-stage');
  const dates = panels.map(panel => panel.firstElementChild);
  const work = document.getElementById('work');

  function placeMedia() {
    panels.forEach((panel, i) => {
      if (compact.matches) items[i].after(panel);
      else if (panel.parentNode !== stage) stage.append(panel);
      items[i].prepend(dates[i]);
    });
    work.classList.toggle('dates-left', !compact.matches);
    updatePreview();
  }

  let active = -1;
  function updatePreview() {
    if (compact.matches || !sticky.matches || !CSS.supports('animation-timeline:view()')) return;
    const focus = work.querySelector('.p-item a:focus-visible');
    const rect = focus?.getBoundingClientRect();
    let next = 0;
    if (rect && rect.bottom > 0 && rect.top < innerHeight) {
      next = items.indexOf(focus.closest('.p-item'));
    } else {
      items.forEach((item, i) => {
        if (item.getBoundingClientRect().top <= innerHeight / 2) next = i;
      });
    }
    if (active === next) return;
    active = next;
    panels.forEach((panel, i) => panel.classList.toggle('on', i === active));
  }

  placeMedia();
  compact.addEventListener('change', placeMedia);
  sticky.addEventListener('change', updatePreview);
  work.addEventListener('focusin', updatePreview);
  work.addEventListener('focusout', () => requestAnimationFrame(updatePreview));
  addEventListener('scroll', updatePreview, {passive:true});
  addEventListener('resize', updatePreview);

  // A picture and its title open the same case, even in the static layout.
  panels.forEach((panel, i) => {
    const link = panel.querySelector('a');
    link.addEventListener('pointerenter', () => items[i].classList.add('preview-hover'));
    link.addEventListener('pointerleave', () => items[i].classList.remove('preview-hover'));
  });
})();

const finePointer = matchMedia('(min-width:861px) and (hover:hover) and (pointer:fine) and (prefers-reduced-motion:no-preference)');
const cover = document.querySelector('.cover');
const art = cover.querySelector('.art');
cover.addEventListener('pointermove', event => {
  if (!finePointer.matches) return;
  const rect = cover.getBoundingClientRect();
  art.style.setProperty('--mx', ((event.clientX - rect.left) / rect.width - .5) * -18 + 'px');
  art.style.setProperty('--my', ((event.clientY - rect.top) / rect.height - .5) * -18 + 'px');
});

const copyEmail = document.getElementById('copy-email');
const address = document.querySelector('.address a');
const copyStatus = document.querySelector('.copy-status');
if (navigator.clipboard?.writeText) {
  copyEmail.hidden = false;
  let dismiss;
  copyEmail.addEventListener('click', async () => {
    clearTimeout(dismiss);
    try {
      await navigator.clipboard.writeText(address.textContent);
      copyStatus.textContent = '이메일 주소를 복사했습니다.';
    } catch {
      const selection = window.getSelection();
      selection.selectAllChildren(address);
      copyStatus.textContent = '선택된 주소를 직접 복사해 주세요.';
    }
    dismiss = setTimeout(() => { copyStatus.textContent = ''; }, 3500);
  });
}

// 장면 정착 보조. 브라우저는 스크롤을 놓은 자리에서 가까운 장면으로 돌아가므로
// 휠을 조금만 굴리면 제자리로 튕긴다. 떠나온 장면의 멈춤 지점을 잠시 꺼서
// 움직인 방향의 다음 장면에 서게 한다. 화면보다 긴 장면 안에서는 자유롭게 읽힌다.
(function(){
  if (!CSS.supports('animation-timeline:view()')) return;
  const scenes = matchMedia('(prefers-reduced-motion:no-preference) and (min-width:861px) and (min-height:641px)');
  const stops = [...document.querySelectorAll('.stop,.about,#work .p-item,.list,.career,#contact')];
  // 장면마다 설 수 있는 구간: 시작부터, 화면보다 긴 만큼 더.
  const span = el => {
    const top = el.getBoundingClientRect().top + scrollY;
    return [top, top + Math.max(0, el.offsetHeight - innerHeight)];
  };
  let home = null, from = 0, to = 0, timer, lastY = scrollY, lastInput = 0;
  const touched = () => { lastInput = performance.now(); };
  for (const type of ['wheel', 'touchmove', 'keydown', 'pointerdown']) addEventListener(type, touched, {passive:true});

  function settle() {
    if (home) home.removeAttribute('data-leaving');
    home = null;
    if (!scenes.matches) return;
    const y = scrollY;
    for (const el of stops) {
      const [a, b] = span(el);
      if (y >= a - 2 && y <= b + 2) { home = el; from = a; to = b; break; }
    }
  }
  function move() {
    clearTimeout(timer);
    timer = setTimeout(settle, 160);
    const y = scrollY, step = y - lastY;
    lastY = y;
    if (!home) return;
    const slack = innerHeight * .04;
    const side = y < from - slack ? -1 : y > to + slack ? 1 : 0;
    home.toggleAttribute('data-leaving', side !== 0);
    // 손을 뗐는데 떠나온 장면으로 되돌아가는 중이면 가던 방향의 장면으로 보낸다.
    if (side && step * side < 0 && performance.now() - lastInput > 40) {
      const spans = stops.filter(el => el !== home).map(span);
      const next = side > 0
        ? Math.min(...spans.map(s => s[0]).filter(a => a > to + 1))
        : Math.max(...spans.map(s => s[1]).filter(b => b < from - 1));
      if (isFinite(next)) scrollTo({top: next, behavior: 'smooth'});
    }
  }
  addEventListener('scroll', move, {passive:true});
  addEventListener('scrollend', settle);
  addEventListener('resize', settle);
  scenes.addEventListener('change', settle);
  settle();
})();
