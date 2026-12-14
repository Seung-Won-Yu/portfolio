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
  // Keep the reading marker inside the active link so it follows font and layout changes.
  const marker = document.createElement("span");
  marker.className = "reading-mark";
  marker.setAttribute("aria-hidden", "true");
  const narrow = matchMedia("(max-width: 760px)");
  const motion = matchMedia("(prefers-reduced-motion: no-preference)");
  let currentLink;
  let pending = false;

  function updateCurrentSection() {
    pending = false;
    const horizontalCaseNav = caseNav && narrow.matches;
    const navigationBottom = (horizontalCaseNav ? caseNav : header).getBoundingClientRect().bottom;
    const readingLine = Math.max(navigationBottom + 24, window.innerHeight * 0.3);
    let nextLink;
    for (const {link, section} of sections) {
      if (section.getBoundingClientRect().top > readingLine) break;
      nextLink = link;
    }
    if (currentLink === nextLink) return;
    const from = currentLink && motion.matches && marker.getBoundingClientRect();
    currentLink?.removeAttribute("aria-current");
    currentLink = nextLink;
    if (!currentLink) {
      marker.remove();
      return;
    }
    currentLink.setAttribute("aria-current", "location");
    currentLink.append(marker);
    if (from && marker.animate) {
      marker.getAnimations().forEach(animation => animation.cancel());
      const to = marker.getBoundingClientRect();
      const start = caseNav && !horizontalCaseNav
        ? `translateY(${from.top - to.top}px)`
        : `translateX(${from.left - to.left}px) scaleX(${from.width / to.width})`;
      marker.animate([{ transform: start }, { transform: "none" }], {
        duration: 180, easing: "cubic-bezier(.22,.72,.22,1)",
      });
    }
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

// Carry the chosen voice through the example link, including when opened in a new tab.
const previewVoice = document.querySelector('#preview-character .work-study');
if (previewVoice) {
  const link = document.querySelector('#preview-character .work-shortcut');
  const syncExample = () => {
    link.hash = previewVoice.querySelector("input:checked").value === "2" ? "dialogue-calm" : "dialogue";
  };
  previewVoice.addEventListener("change", syncExample);
  window.addEventListener("pageshow", syncExample);
  syncExample();
}

const dialogue = document.getElementById("dialogue");
if (dialogue && location.hash === "#dialogue-calm") {
  dialogue.querySelector('input[name="persona"][value="1"]').checked = true;
}

// Align one hairline with the selected label, including after font swaps and rotation.
for (const rail of document.querySelectorAll(".choice-options")) {
  const align = () => {
    const text = rail.querySelector("input:checked")?.closest("label").querySelector("span");
    if (!text) return;
    const {left, width} = text.getBoundingClientRect();
    rail.style.setProperty("--start", (left - rail.getBoundingClientRect().left) + "px");
    rail.style.setProperty("--length", width);
  };
  const reset = () => {
    rail.classList.remove("moving");
    align();
  };
  rail.addEventListener("change", () => {
    rail.classList.add("moving");
    align();
  });
  window.addEventListener("pageshow", reset);
  const observer = new ResizeObserver(reset);
  observer.observe(rail);
  rail.querySelectorAll("label span").forEach(text => observer.observe(text));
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
      const days = Number(selected[0].dataset.days);
      const timeline = demo.querySelector(".visit-range");
      timeline.style.setProperty("--range", days / 90);
      for (const record of timeline.querySelectorAll("[data-age]")) {
        record.classList.toggle("counted", Number(record.dataset.age) < days);
      }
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

// Enlarge the selected image without losing the reader's position in the case list.
const viewer = document.querySelector(".screen-viewer");
if (viewer?.showModal) {
  const title = viewer.querySelector("strong");
  const photo = viewer.querySelector("img");
  const swap = viewer.querySelector(".swap-screen");
  const source = viewer.querySelector("a");
  const close = viewer.querySelector("header button");
  const show = (current, other) => {
    title.textContent = current.alt;
    source.href = photo.src = current.src;
    photo.alt = current.alt;
    swap.textContent = other.parentElement.dataset.screen + " 보기";
    swap.onclick = () => show(other, current);
  };
  for (const study of document.querySelectorAll(".work-study")) {
    const shots = [...study.querySelectorAll("[data-screen] > img")];
    if (shots.length !== 2) continue;
    shots.forEach((shot, index) => {
      const trigger = document.createElement("button");
      trigger.className = "screen-expand";
      trigger.type = "button";
      trigger.setAttribute("aria-haspopup", "dialog");
      trigger.setAttribute("aria-label", shot.alt + " 크게 보기");
      trigger.addEventListener("click", () => {
        show(shot, shots[1 - index]);
        viewer.showModal();
      });
      shot.after(trigger);
    });
  }
  close.addEventListener("click", () => viewer.close());
  viewer.addEventListener("click", event => {
    if (event.target === viewer) viewer.close();
  });
}

// On small screens keep the selected technology and its example together.
const types = document.querySelector(".skill-types");
if (types) {
  const picker = document.querySelector(".skill-picker");
  const fields = [...picker.querySelectorAll("section")];
  const buttons = [...types.querySelectorAll("button")];
  const syncField = () => {
    const current = picker.querySelector(":checked").closest("section");
    buttons.forEach((button, i) => {
      button.setAttribute("aria-pressed", String(fields[i] === current));
    });
  };
  buttons.forEach((button, i) => {
    let last = fields[i].querySelector(`[value="${button.dataset.default}"]`);
    fields[i].addEventListener("change", event => { last = event.target; });
    button.addEventListener("click", () => last.click());
  });
  picker.addEventListener("change", syncField);
  window.addEventListener("pageshow", syncField);
  syncField();
  types.hidden = false;
}
