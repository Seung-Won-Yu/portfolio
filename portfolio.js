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

// The build renders every example from sample data. Only reveal controls when usable.
for (const demo of document.querySelectorAll(".demo")) {
  const choices = demo.querySelector(".choice");
  const panels = demo.querySelectorAll(".demo-panel");
  const select = () => {
    const index = Number(choices.querySelector(":checked").value);
    panels.forEach((panel, i) => { panel.hidden = i !== index; });
  };
  choices.addEventListener("change", select);
  window.addEventListener("pageshow", select);
  select();
  choices.hidden = false;
}
