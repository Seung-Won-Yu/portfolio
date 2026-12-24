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

// 장면 이동. 휠이나 방향키를 한 번 쓰면 다음 장면까지 한 번에 이어서 움직인다.
// 브라우저의 기본 정착은 조금 움직였다 멈춘 뒤 다시 끌려가 두 번 움직이는 것처럼 보이므로,
// 휠과 키보드는 여기서 직접 움직이고 터치와 스크롤 막대만 기본 정착에 맡긴다.
// 화면보다 긴 장면 안에서는 평소처럼 읽히고, 끝에 닿은 뒤 다음 장면으로 넘어간다.
(function(){
  if (!CSS.supports('animation-timeline:view()')) return;
  const scenes = matchMedia('(prefers-reduced-motion:no-preference) and (min-width:861px) and (min-height:641px)');
  const stops = [...document.querySelectorAll('.stop,.about,#work .p-item,.list,.career,#contact')];
  const root = document.documentElement;
  // 장면마다 설 수 있는 구간: 시작부터, 화면보다 긴 만큼 더.
  const span = el => {
    // 맨 아래 장면은 문서 끝보다 더 내려갈 수 없다.
    const max = root.scrollHeight - innerHeight;
    const top = el.getBoundingClientRect().top + scrollY;
    return [Math.min(top, max), Math.min(top + Math.max(0, el.offsetHeight - innerHeight), max)];
  };

  let frame = 0, locked = false, ended = 0;
  function glide(target, ms) {
    const start = scrollY, dist = target - start, began = performance.now();
    if (Math.abs(dist) < 1) return;
    ms = ms || Math.min(950, 420 + Math.abs(dist) * .3);
    root.style.scrollSnapType = 'none';
    locked = true;
    const tick = now => {
      const t = Math.min(1, Math.max(0, (now - began) / ms));
      // 처음 반응이 늦지 않게 완만한 가감속을 쓴다.
      const eased = t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      scrollTo(0, t < 1 ? start + dist * eased : target);
      if (t < 1) frame = requestAnimationFrame(tick);
      else stop();
    };
    frame = requestAnimationFrame(tick);
  }
  function stop() {
    cancelAnimationFrame(frame);
    frame = 0;
    ended = performance.now();
    root.style.scrollSnapType = '';
  }

  // dir 방향으로 amount만큼 가려는 입력을 장면 이동으로 바꾼다. 직접 움직였으면 true.
  function step(dir, amount) {
    const y = scrollY, all = stops.map(span);
    const here = all.find(([a, b]) => y >= a - 2 && y <= b + 2);
    if (!here) return false;
    const [a, b] = here;
    if (dir > 0 ? y + amount <= b : y - amount >= a) return false;
    if (dir > 0 ? y < b - 2 : y > a + 2) { glide(dir > 0 ? b : a, 220); return true; }
    const next = dir > 0
      ? Math.min(...all.map(s => s[0]).filter(v => v > b + 1))
      : Math.max(...all.map(s => s[1]).filter(v => v < a - 1));
    if (isFinite(next)) glide(next);
    return true;
  }

  let lastWheel = 0, lastDelta = 0, sum = 0;
  addEventListener('wheel', event => {
    if (!scenes.matches || event.ctrlKey) return;
    const delta = event.deltaY * (event.deltaMode === 1 ? 40 : event.deltaMode === 2 ? innerHeight : 1);
    if (!delta) return;
    const now = performance.now(), gap = now - lastWheel, prev = lastDelta;
    lastWheel = now;
    lastDelta = delta;
    if (frame) { event.preventDefault(); return; }
    if (locked) {
      // 트랙패드는 손을 뗀 뒤에도 점점 작아지는 입력을 계속 보낸다. 새로 굴린 것만 받는다.
      const fresh = gap > 120 || Math.sign(delta) !== Math.sign(prev)
        || Math.abs(delta) > Math.abs(prev) * 1.4 + 4
        || (Math.abs(delta) >= 50 && delta === prev && now - ended > 80);
      if (!fresh) { event.preventDefault(); return; }
      locked = false;
      sum = 0;
    }
    if (gap > 120 || Math.sign(delta) !== Math.sign(sum)) sum = 0;
    sum += delta;
    const y = scrollY, all = stops.map(span);
    const here = all.find(([a, b]) => y >= a - 2 && y <= b + 2);
    if (!here) return;
    const dir = Math.sign(delta);
    if (dir > 0 ? y + delta <= here[1] : y + delta >= here[0]) return;
    event.preventDefault();
    if (Math.abs(sum) < 6) return;
    sum = 0;
    step(dir, Math.abs(delta));
  }, {passive:false});

  addEventListener('keydown', event => {
    if (!scenes.matches || event.defaultPrevented || event.altKey || event.metaKey || event.ctrlKey) return;
    const el = event.target;
    if (el.closest && el.closest('input,textarea,select,[contenteditable]')) return;
    const page = el === document.body || el === root;
    const dir = event.key === 'ArrowDown' || event.key === 'PageDown' || (event.key === ' ' && page && !event.shiftKey) ? 1
      : event.key === 'ArrowUp' || event.key === 'PageUp' || (event.key === ' ' && page && event.shiftKey) ? -1 : 0;
    if (!dir) return;
    if (frame) { event.preventDefault(); return; }
    if (step(dir, event.key.startsWith('Arrow') ? 40 : innerHeight * .85)) event.preventDefault();
  });
  // 메뉴를 누르거나 화면을 잡으면 진행 중인 이동을 멈추고 기본 동작에 넘긴다.
  for (const type of ['pointerdown', 'touchstart']) addEventListener(type, () => { if (frame) stop(); }, {passive:true});

  // 터치와 스크롤 막대용 보조. 떠나온 장면의 멈춤 지점을 잠시 꺼서, 손을 뗐을 때
  // 가까운 쪽이 아니라 움직인 방향의 다음 장면에 서게 한다.
  let home = null, from = 0, to = 0, timer, lastY = scrollY, lastInput = 0;
  const touched = () => { lastInput = performance.now(); };
  for (const type of ['wheel', 'touchmove', 'keydown', 'pointerdown']) addEventListener(type, touched, {passive:true});
  function settle() {
    if (home) home.removeAttribute('data-leaving');
    home = null;
    if (!scenes.matches || frame) return;
    const y = scrollY;
    for (const el of stops) {
      const [a, b] = span(el);
      if (y >= a - 2 && y <= b + 2) { home = el; from = a; to = b; break; }
    }
  }
  function move() {
    clearTimeout(timer);
    timer = setTimeout(settle, 160);
    const y = scrollY, change = y - lastY;
    lastY = y;
    if (!home || frame) return;
    const slack = innerHeight * .04;
    const side = y < from - slack ? -1 : y > to + slack ? 1 : 0;
    home.toggleAttribute('data-leaving', side !== 0);
    // 손을 뗐는데 떠나온 장면으로 되돌아가는 중이면 가던 방향의 장면으로 보낸다.
    if (side && change * side < 0 && performance.now() - lastInput > 40) {
      const spans = stops.filter(el => el !== home).map(span);
      const next = side > 0
        ? Math.min(...spans.map(s => s[0]).filter(a => a > to + 1))
        : Math.max(...spans.map(s => s[1]).filter(b => b < from - 1));
      if (isFinite(next)) glide(next);
    }
  }
  addEventListener('scroll', move, {passive:true});
  addEventListener('scrollend', settle);
  addEventListener('resize', settle);
  scenes.addEventListener('change', () => { if (frame) stop(); settle(); });
  settle();
})();
