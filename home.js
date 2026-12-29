// 화면에 들어온 성과 칸과 개선 막대를 한 번 움직인다. 스크립트가 없으면 처음부터 다 보인다.
document.documentElement.classList.add('js');
const seen = new IntersectionObserver(entries => {
  for (const e of entries) if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); }
}, {threshold: .35});
for (const el of document.querySelectorAll('.ms,.brag-grid')) seen.observe(el);
