// Keep earlier shared links usable without a second project menu.
const legacy = /^#(autolabel|character|aivis)-(problem|implementation|verification)(-title)?$/.exec(location.hash);
if (legacy) location.replace(`cases/${legacy[1]}/#${legacy[2]}${legacy[3] || ""}`);
if (location.hash === "#preview-badajari") location.replace("#preview-haewang");

const menu = [...document.querySelectorAll(".site-header nav a")];
const targets = menu.map(link => document.querySelector(link.hash));
function markSection() {
  const atBottom = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 1;
  const line = Math.max(90, window.innerHeight * 0.3);
  let active = -1;
  targets.forEach((section, index) => {
    if (section.getBoundingClientRect().top <= line) active = index;
  });
  if (atBottom) active = location.hash === "#skills" ? menu.length - 2 : menu.length - 1;
  menu.forEach((link, index) => {
    if (index === active) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
}
window.addEventListener("scroll", markSection, { passive: true });
window.addEventListener("resize", markSection);
window.addEventListener("hashchange", markSection);
markSection();
