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
  if (atBottom) active = menu.length - 1;
  menu.forEach((link, index) => {
    if (index === active) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
}
window.addEventListener("scroll", markSection, { passive: true });
window.addEventListener("resize", markSection);
window.addEventListener("hashchange", markSection);
markSection();

// Back can return to a scrolled page without a project fragment.
const returning = performance.getEntriesByType("navigation")[0]?.type === "back_forward";
function restorePreview(id) {
  return returning || location.hash === "#" + id;
}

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
  // A named shortcut promises the decision preview. Back navigation keeps the last view.
  const shortcut = document.querySelector(`.cover-foot a[href="#${id}"]`);
  shortcut?.addEventListener("click", event => {
    if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    selectTab(tabs[0]);
  });
  if (restorePreview(id)) {
    let previous;
    try { previous = sessionStorage.getItem(id); } catch { /* Keep the default tab. */ }
    const saved = tabs.find(tab => tab.id === previous);
    if (saved) selectTab(saved);
  }
  list.hidden = false;
}

// The shared control works for periods, conversation prompts and nested place/date choices.
for (const choices of document.querySelectorAll(".interactive > .options")) {
  const panels = choices.parentElement.querySelectorAll(":scope > [data-option], :scope > .results > [data-option]");
  const inputs = [...choices.querySelectorAll("input")];
  const project = choices.closest("article").id;
  const key = project + ":" + inputs[0].name;
  function render() {
    const selected = inputs.find(input => input.checked);
    for (const panel of panels) panel.hidden = panel.dataset.option !== selected.value;
  }
  if (restorePreview(project)) {
    try {
      const saved = sessionStorage.getItem(key);
      const previous = inputs.find(input => input.value === saved);
      if (previous) previous.checked = true;
    } catch { /* Storage is optional. */ }
  }
  choices.addEventListener("change", event => {
    render();
    try { sessionStorage.setItem(key, event.target.value); } catch { /* Storage is optional. */ }
  });
  render();
  window.addEventListener("pageshow", render);
}
