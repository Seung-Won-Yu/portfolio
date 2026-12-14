const pageDestination = document.getElementById("page-destination");
const currentUrl = new URL(location.href);
const hasVersion = currentUrl.searchParams.has("v");
const previousSection = document.body.classList.contains("overview-page") &&
  /^#(autolabel|character|aivis)-(problem|implementation|verification)(-title)?$/.exec(currentUrl.hash);

if (hasVersion) currentUrl.searchParams.delete("v");

if (pageDestination) {
  const destination = new URL(pageDestination.href);
  destination.search = currentUrl.search;
  if (currentUrl.hash) destination.hash = currentUrl.hash;
  location.replace(destination.href);
} else if (previousSection) {
  const [, project, section, heading = ""] = previousSection;
  location.replace(new URL(`./cases/${project}/#${section}${heading}`, currentUrl).href);
} else if (hasVersion || currentUrl.pathname.endsWith("/index.html")) {
  currentUrl.pathname = currentUrl.pathname.replace(/index\.html$/, "");
  history.replaceState(history.state, "", currentUrl.href);
}

const header = document.querySelector(".site-header");
const caseNav = document.querySelector(".case-jump");
const pageNav = caseNav || (document.body.classList.contains("overview-page") && header?.querySelector("nav"));
if (pageNav) {
  const sections = Array.from(pageNav.querySelectorAll('a[href^="#"]'), link => ({
    link,
    section: document.getElementById(link.hash.slice(1)),
  }));
  let currentLink;
  let pending = false;

  function updateCurrentSection() {
    pending = false;
    const navigationBottom = (caseNav || header).getBoundingClientRect().bottom;
    const readingLine = Math.max(navigationBottom + 24, window.innerHeight * 0.3);
    let nextLink;
    for (const {link, section} of sections) {
      if (section.getBoundingClientRect().top > readingLine) break;
      nextLink = link;
    }
    if (currentLink === nextLink) return;
    currentLink?.removeAttribute("aria-current");
    nextLink?.setAttribute("aria-current", "location");
    currentLink = nextLink;
  }

  function scheduleUpdate() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(updateCurrentSection);
  }

  window.addEventListener("scroll", scheduleUpdate, {passive: true});
  window.addEventListener("resize", scheduleUpdate);
  window.addEventListener("pageshow", scheduleUpdate);
  window.addEventListener("hashchange", scheduleUpdate);
  updateCurrentSection();
}

// Local illustration only. No requests to the unreleased CMS.
const queryDemo = document.querySelector(".query-demo");
if (queryDemo) {
  const controls = queryDemo.querySelector("fieldset");
  const output = queryDemo.querySelector("output");
  const updateRange = () => {
    const total = 86;
    const count = Number(queryDemo.elements.namedItem("count").value);
    const lastPage = Math.ceil(total / count);
    const first = (lastPage - 1) * count + 1;
    output.value = `검색어 ‘공지’ · 마지막 ${lastPage}페이지 · ${first}~${total}번째 글`;
  };
  controls.hidden = false;
  queryDemo.addEventListener("change", updateRange);
  window.addEventListener("pageshow", updateRange);
  updateRange();
}

// State keys follow the order of the selected radio groups, e.g. scene 2, persona 1.
for (const demo of document.querySelectorAll(".demo, .stack-group")) {
  const inputs = demo.querySelectorAll('input[type="radio"]');
  if (!demo.querySelector(":checked")) inputs[0].checked = true;
  const panels = demo.querySelectorAll(".demo-panel");
  const table = demo.querySelector(".visit-table");
  const update = () => {
    const selected = Array.from(inputs).filter(input => input.checked);
    const key = selected.map(input => input.value).join("-");
    panels.forEach(panel => { panel.hidden = panel.dataset.selection !== key; });
    if (table) {
      const column = selected[0].closest("th").cellIndex;
      for (const row of table.tBodies[0].rows) {
        for (const cell of row.cells) cell.classList.toggle("current-period", cell.cellIndex === column);
      }
    }
  };
  demo.addEventListener("change", update);
  window.addEventListener("pageshow", update);
  update();
  demo.querySelectorAll(".choice, .skill-uses, .visit-hint, input[hidden]").forEach(el => { el.hidden = false; });
}

const skillHint = document.querySelector(".skill-hint");
if (skillHint) skillHint.hidden = false;
