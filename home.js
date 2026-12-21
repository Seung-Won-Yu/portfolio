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


// 600에서 217로 한 번만 내려가는 숫자
(function(){
  var el=document.getElementById('ms');
  if(!CSS.supports('animation-timeline:view()')||!el||matchMedia('(prefers-reduced-motion: reduce)').matches||!('IntersectionObserver' in window))return;
  var bar=document.getElementById('bar');
  new IntersectionObserver(function(es,o){
    if(!es[0].isIntersecting)return;o.disconnect();
    var t0=performance.now(),d=1400;
    (function f(t){var p=Math.max(0,Math.min(1,(t-t0)/d)),e=1-Math.pow(1-p,3);
      var v=600-(600-217)*e;el.textContent=Math.round(v);if(bar)bar.style.width=(v/6)+'%';if(p<1)requestAnimationFrame(f)})(t0);
  },{threshold:.6}).observe(el);
})();


// 왼쪽 글이 화면 가운데를 지날 때 오른쪽 무대의 화면을 바꿈
(function(){
  var it=[].slice.call(document.querySelectorAll('.p-item')),md=[].slice.call(document.querySelectorAll('.p-media'));
  if(!it.length)return;
  var now=-1;
  function up(){
    if(innerWidth<=860||matchMedia('(prefers-reduced-motion:reduce)').matches||!CSS.supports('animation-timeline:view()'))return;
    var k=0;it.forEach(function(x,i){if(x.getBoundingClientRect().top<=innerHeight/2)k=i});
    if(k===now)return;now=k;
    md.forEach(function(m,i){m.classList.toggle('on',i===k);m.classList.toggle('past',i<k)});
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
const previews = rows.map(row => peek.appendChild(row.querySelector('img').cloneNode()));
let x, y, tx, ty, frame;
function follow() {
  x += (tx - x) * .16;
  y += (ty - y) * .16;
  peek.style.setProperty('--px', x + 'px');
  peek.style.setProperty('--py', y + 'px');
  frame = Math.abs(tx-x) + Math.abs(ty-y) > .5 ? requestAnimationFrame(follow) : 0;
}
function move(event) {
  if (!finePointer.matches) return;
  const w = peek.offsetWidth, h = peek.offsetHeight;
  tx = event.clientX + 28 + w < innerWidth ? event.clientX + 28 : event.clientX - w - 28;
  ty = Math.max(0, Math.min(innerHeight - h, event.clientY - h/2));
  if (!peek.classList.contains('on')) { x = tx; y = ty; }
  if (!frame) follow();
}
rows.forEach((row, index) => {
  row.addEventListener('pointerenter', event => {
    if (!finePointer.matches) return;
    move(event);
    previews.forEach((image, i) => image.classList.toggle('on', i === index));
    peek.classList.add('on');
  });
  row.addEventListener('pointerleave', () => peek.classList.remove('on'));
  row.addEventListener('pointermove', move);
});
finePointer.addEventListener('change', () => peek.classList.remove('on'));
