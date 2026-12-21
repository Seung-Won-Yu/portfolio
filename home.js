// Keep earlier shared links usable without a second project menu.
const legacy = /^#(autolabel|character|aivis)-(problem|implementation|verification)(-title)?$/.exec(location.hash);
if (legacy) location.replace(`cases/${legacy[1]}/#${legacy[2]}${legacy[3] || ""}`);
if (location.hash === "#preview-badajari") location.replace("#preview-haewang");

const menu = [...document.querySelectorAll(".site-header nav a")];
const contact = document.querySelector("#contact");
const targets = menu.map(link => document.querySelector(link.hash));
function markSection() {
  const atBottom = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 1;
  const line = Math.max(90, window.innerHeight * 0.3);
  let active = -1;
  targets.forEach((section, index) => {
    if (section.getBoundingClientRect().top <= line) active = index;
  });
  if (atBottom || contact.getBoundingClientRect().top <= line) active = 0;
  menu.forEach((link, index) => {
    if (index === active) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
}
window.addEventListener("scroll", markSection, { passive: true });
window.addEventListener("resize", markSection);
window.addEventListener("hashchange", markSection);
markSection();

// Each project has an independent, manually browsed set of views.
for (const list of document.querySelectorAll('.gallery [role="tablist"]')) {
  const tabs = [...list.querySelectorAll('[role="tab"]')];
  const id = list.closest("article").id;
  function selectTab(active) {
    try { sessionStorage.setItem(id, active.id); } catch { /* Storage is optional. */ }
    for (const tab of tabs) {
      const selected = tab === active;
      tab.setAttribute("aria-selected", String(selected));
      tab.tabIndex = selected ? 0 : -1;
      document.getElementById(tab.getAttribute("aria-controls")).hidden = !selected;
    }
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => selectTab(tab));
    tab.addEventListener("keydown", event => {
      if (event.ctrlKey || event.altKey || event.metaKey || event.shiftKey) return;
      const next = {
        ArrowLeft: (index + tabs.length - 1) % tabs.length,
        ArrowRight: (index + 1) % tabs.length,
        Home: 0,
        End: tabs.length - 1
      }[event.key];
      if (next === undefined) return;
      event.preventDefault();
      selectTab(tabs[next]);
      tabs[next].focus();
    });
  });
  if (location.hash === "#" + id) {
    let previous;
    try { previous = sessionStorage.getItem(id); } catch { /* Keep the default tab. */ }
    const saved = tabs.find(tab => tab.id === previous);
    if (saved) selectTab(saved);
  }
  list.hidden = false;
}

// Keep content visible without JS, and never reanimate a scene on return.
if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const reveal = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      reveal.unobserve(entry.target);
      entry.target.classList.add("enter");
    }
  });
  document.querySelectorAll(".scene:not(#cover) > :nth-child(2)").forEach(body => reveal.observe(body));
}
