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
  (document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(place);
  addEventListener('resize',place);
})();


// 왼쪽 글이 화면 가운데를 지날 때 오른쪽 무대의 화면을 바꿈
(function(){
  var it=[].slice.call(document.querySelectorAll('.p-item')),md=[].slice.call(document.querySelectorAll('.p-media'));
  if(!it.length)return;
  // 날짜를 복제하지 않고 좁은 화면에서는 원래 그림 앞자리로 돌려놓는다.
  const wide = matchMedia('(min-width: 901px)');
  const dates = md.map(panel => panel.firstElementChild);
  function placeDates() {
    dates.forEach((date, i) => (wide.matches ? it[i] : md[i]).prepend(date));
    document.getElementById('work').classList.toggle('dates-left', wide.matches);
  }
  // Match the reading order to the stacked layout as well as its visual order.
  const compact = matchMedia('(max-width: 860px)');
  const stage = document.querySelector('.p-stage');
  function placeMedia() {
    md.forEach((panel, i) => {
      if (compact.matches) it[i].after(panel);
      else if (panel.parentNode !== stage) stage.append(panel);
    });
  }
  placeMedia();
  compact.addEventListener('change', placeMedia);
  placeDates();
  wide.addEventListener('change', placeDates);

  var now=-1;
  function up(){
    if(innerWidth<=860||matchMedia('(prefers-reduced-motion:reduce)').matches||!CSS.supports('animation-timeline:view()'))return;
    var k=0;it.forEach(function(x,i){if(x.getBoundingClientRect().top<=innerHeight/2)k=i});
    if(k===now)return;now=k;
    md.forEach(function(m,i){m.classList.toggle('on',i===k)});
  }
  addEventListener('scroll',up,{passive:true});addEventListener('resize',up);up();
})();


// Keep the preview inside the viewport. Do not animate the first hover from (0,0).
const finePointer = matchMedia('(min-width:861px) and (hover:hover) and (pointer:fine) and (prefers-reduced-motion:no-preference)');
const cover = document.querySelector('.cover');
const art = cover.querySelector('.art');
cover.addEventListener('pointermove', event => {
  if (!finePointer.matches) return;
  const rect = cover.getBoundingClientRect();
  art.style.setProperty('--mx', ((event.clientX - rect.left) / rect.width - .5) * -18 + 'px');
  art.style.setProperty('--my', ((event.clientY - rect.top) / rect.height - .5) * -18 + 'px');
});

const peek = document.querySelector('.peek');
const rows = [...document.querySelectorAll('.row')];
const previews = rows.map(row => {
  const image = row.querySelector('img').cloneNode();
  image.fetchPriority = 'low';
  return peek.appendChild(image);
});
// Warm the gallery near the list, after the cover and main examples.
if ('IntersectionObserver' in window && finePointer.matches) {
  const preload = new IntersectionObserver(entries => {
    if (!entries.some(entry => entry.isIntersecting)) return;
    previews.forEach(image => { image.loading = 'eager'; });
    preload.disconnect();
  }, {rootMargin: '400px'});
  preload.observe(document.querySelector('.list'));
}
let x, y, tx, ty, frame, leftLimit, rightLimit;
function follow() {
  x += (tx - x) * .16;
  y += (ty - y) * .16;
  peek.style.setProperty('--px', x + 'px');
  peek.style.setProperty('--py', y + 'px');
  frame = Math.abs(tx-x) + Math.abs(ty-y) > .5 ? requestAnimationFrame(follow) : 0;
}
function move(event) {
  if (!finePointer.matches || rightLimit - leftLimit < 96) return;
  const w = peek.offsetWidth, h = peek.offsetHeight;
  tx = Math.max(leftLimit, Math.min(rightLimit - w, event.clientX - w/2));
  ty = Math.max(0, Math.min(innerHeight - h, event.clientY - h/2));
  if (!peek.classList.contains('on')) { x = tx; y = ty; }
  if (!frame) follow();
}
rows.forEach((row, index) => {
  function showPreview(event) {
    if (!finePointer.matches) return;
    // Use one clear lane, even when a tall preview spans two adjacent rows.
    const name = document.createRange();
    leftLimit = Math.max(...rows.map(item => {
      name.selectNodeContents(item.querySelector('strong'));
      return name.getBoundingClientRect().right;
    })) + 24;
    rightLimit = row.querySelector('span').getBoundingClientRect().left - 24;
    if (rightLimit - leftLimit < 96) return;
    const image = previews[index];
    image.loading = 'eager';
    peek.style.setProperty('--peek-ratio', image.getAttribute('width') + ' / ' + image.getAttribute('height'));
    peek.style.setProperty('--peek-width', Math.min(rightLimit - leftLimit, 460) + 'px');
    // Cancel the previous row’s frame so the new preview never crosses the text.
    cancelAnimationFrame(frame);
    frame = 0;
    if (event.type === 'focus') {
      const rect = row.getBoundingClientRect();
      move({clientX: (leftLimit + rightLimit) / 2, clientY: rect.top + rect.height / 2});
    } else {
      move(event);
    }
    previews.forEach((image, i) => image.classList.toggle('on', i === index));
    peek.classList.add('on');
  }
  row.addEventListener('focus', event => {
    if (row.matches(':focus-visible')) showPreview(event);
  });
  row.addEventListener('blur', hidePreview);
  row.addEventListener('pointerenter', showPreview);
  row.addEventListener('pointerleave', hidePreview);
  row.addEventListener('pointermove', move);
});
function hidePreview() {
  cancelAnimationFrame(frame);
  frame = 0;
  peek.classList.remove('on');
}
finePointer.addEventListener('change', hidePreview);
window.addEventListener('resize', hidePreview);
window.addEventListener('scroll', () => {
  if (peek.classList.contains('on') && !document.querySelector('.row:hover')) hidePreview();
}, {passive: true});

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
