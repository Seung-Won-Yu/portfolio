const pageDestination = document.getElementById("page-destination");
const currentUrl = new URL(location.href);
const hasVersion = currentUrl.searchParams.has("v");
const previousSection = document.body.classList.contains("overview-page") &&
  /^#(autolabel|character|aivis)-(problem|implementation|verification)(-title)?$/.exec(currentUrl.hash);

if (hasVersion) currentUrl.searchParams.delete("v");

// Migrate saved preview choices before building the gallery and return links.
const oldSample = currentUrl.searchParams.get("sample-badajari");
if (oldSample !== null) {
  if (!currentUrl.searchParams.has("sample-haewang")) currentUrl.searchParams.set("sample-haewang", oldSample);
  currentUrl.searchParams.delete("sample-badajari");
}
const oldPreview = currentUrl.hash === "#preview-badajari";
if (oldPreview) currentUrl.hash = "preview-haewang";

if (pageDestination) {
  const destination = new URL(pageDestination.href);
  destination.search = currentUrl.search;
  if (currentUrl.hash) destination.hash = currentUrl.hash;
  location.replace(destination.href);
} else if (previousSection) {
  const [, project, section, heading = ""] = previousSection;
  location.replace(new URL(`./cases/${project}/#${section}${heading}`, currentUrl).href);
} else if (hasVersion || oldPreview || oldSample !== null || currentUrl.pathname.endsWith("/index.html")) {
  currentUrl.pathname = currentUrl.pathname.replace(/index\.html$/, "");
  history.replaceState(history.state, "", currentUrl.href);
}

// Cross-page links should open on the evidence, without scrolling past the entire case.
// Let the browser handle history, focus and scroll interruption for local links.
document.addEventListener("click", event => {
  const link = event.target.closest('a[href^="#"]');
  if (!link || event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  const section = document.getElementById(link.hash.slice(1));
  if (!section || Math.abs(section.getBoundingClientRect().top) > innerHeight * 1.6) return;
  document.documentElement.classList.add("local-scroll");
  requestAnimationFrame(() => document.documentElement.classList.remove("local-scroll"));
});

const header = document.querySelector(".site-header");
const caseNav = document.querySelector(".case-jump");
const pageNav = caseNav || (document.body.classList.contains("overview-page") && header?.querySelector("nav"));
if (caseNav) {
  // A bookmark may target a study, its summary or a paragraph inside it.
  function revealStudy(hash) {
    const target = document.getElementById(hash.slice(1));
    if (!target) return;
    let opened = false;
    for (let node = target; node; node = node.parentElement) {
      if (node.matches("details:not([open])")) {
        node.open = true;
        opened = true;
      }
    }
    if (opened) target.scrollIntoView({block: "start", behavior: "instant"});
  }
  window.addEventListener("hashchange", () => revealStudy(location.hash));
  document.addEventListener("click", event => {
    const link = event.target.closest('a[href^="#"]');
    if (link && !event.defaultPrevented && !event.ctrlKey && !event.metaKey && !event.shiftKey) revealStudy(link.hash);
  });
  revealStudy(location.hash);
}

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
      if (link.classList.contains("case-landmark") && !link.offsetWidth) continue;
      if (section.getBoundingClientRect().top > readingLine) break;
      nextLink = link;
    }
    // A short final section can never reach the reading line on tall screens.
    if (caseNav && window.scrollY + innerHeight >= document.documentElement.scrollHeight - 1) {
      const visible = sections.filter(({ link, section }) =>
        link.offsetWidth && section.getBoundingClientRect().top >= navigationBottom - 1);
      const target = visible.find(({ link }) => link.hash === location.hash);
      nextLink = (target || visible.at(-1))?.link || nextLink;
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
  document.addEventListener("toggle", scheduleUpdate, true);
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

// A duration example of the prototype rule, not a video or an accuracy test.
const duration = document.querySelector("#pose-time");
if (duration) {
  const preview = duration.closest(".duration-test");
  const value = preview.querySelector("output");
  const status = preview.querySelector('[role="status"]');
  function previewDuration() {
    const seconds = duration.valueAsNumber;
    const verdict = seconds >= 1 ? "낙상 판정" : "판정까지 " + (1 - seconds).toFixed(1) + "초";
    duration.style.setProperty("--elapsed", (seconds / Number(duration.max) * 100) + "%");
    value.textContent = seconds.toFixed(1) + "초";
    duration.setAttribute("aria-valuetext", value.textContent + " · " + verdict);
    if (status.textContent !== verdict) status.textContent = verdict;
    preview.classList.toggle("detected", seconds >= 1);
  }
  duration.addEventListener("input", previewDuration);
  window.addEventListener("pageshow", previewDuration);
  preview.hidden = false;
  previewDuration();
}

// Follow the selected example into its explanation, accepting only existing options.
for (const [parameter, selector, value] of [
  ["plan", '.query-plan input[name="query-plan"]', input => input.value],
  ["retry", '.tide-retry input[name="tide-retry"]', input => input.value],
  ["days", ".visit-table [data-days]", input => input.dataset.days],
  ["scene", '#dialogue input[name="scene"]', input => input.value],
]) {
  const choice = currentUrl.searchParams.get(parameter);
  const match = [...document.querySelectorAll(selector)].find(input => value(input) === choice);
  if (match) match.checked = true;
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

const allowMotion = matchMedia("(prefers-reduced-motion: no-preference)");
const settle = "cubic-bezier(.2,.75,.18,1)";

// Drag the actual previews. The radios remain the single source of selection.
function projectDeck(stage, inputs, panels) {
  let drag;
  let blockClick = false;
  const width = () => stage.getBoundingClientRect().width;
  const shift = x => `translateX(${x}px)`;
  const comparison = panels.map(panel => panel.querySelector(".quote-answer, .query-result tfoot"));
  const comparing = (a, b) => comparison[a] && comparison[b];

  function clear() {
    for (const [i, panel] of panels.entries()) {
      panel.getAnimations({subtree: true}).forEach(a => a.cancel());
      panel.classList.remove("in-transit");
      panel.style.transform = "";
      if (comparison[i]) comparison[i].style.transform = "";
      inputs[i].closest("label").classList.remove("drag-candidate");
    }
  }

  function slide(from, to) {
    const size = width();
    // Capture the live positions first, including a partially visible previous panel.
    const start = stage.getBoundingClientRect().left;
    const positions = new Map();
    for (const [i, panel] of panels.entries()) {
      if (i === from || panel.classList.contains("in-transit")) {
        positions.set(i, panel.getBoundingClientRect().left - start);
      }
    }
    clear();
    if (!allowMotion.matches || !stage.animate) return;
    if (comparing(from, to) && positions.size === 1) {
      // Keep the stable fields in place and reveal only the changed values.
      comparison[to].animate({opacity: [.24, 1]}, {duration: 220, easing: settle});
      return;
    }

    // On reversal return to the panel already in view. Otherwise append just beyond the visible strip.
    if (!positions.has(to)) {
      const offsets = [...positions.values()];
      positions.set(to, to > from ? Math.max(...offsets) + size : Math.min(...offsets) - size);
    }
    const delta = positions.get(to);
    const duration = Math.min(390, 185 + 175 * Math.abs(delta) / size);
    for (const [i, x] of positions) {
      const panel = panels[i];
      if (i !== to) panel.classList.add("in-transit");
      const movement = panel.animate({transform: [shift(x), shift(x - delta)]}, {
        duration, easing: settle, fill: "forwards",
      });
      movement.onfinish = () => {
        panel.classList.remove("in-transit");
        movement.cancel();
      };
    }
  }
  stage.addEventListener("pointerdown", e => {
    if (!e.isPrimary || e.button !== 0) return;
    blockClick = false;
    const current = panels.findIndex(panel => !panel.hidden);
    drag = {id: e.pointerId, x: e.clientX, y: e.clientY, current, size: width(), dx: 0, start: e.timeStamp};
  });
  stage.addEventListener("pointermove", e => {
    if (!drag || e.pointerId !== drag.id) return;
    if (!drag.active) {
      const dx = e.clientX - drag.x;
      if (Math.max(Math.abs(dx), Math.abs(e.clientY - drag.y)) < 7) return;
      if (Math.abs(dx) <= Math.abs(e.clientY - drag.y)) {
        drag = null;
        return;
      }
      drag.active = true;
      blockClick = true;
      stage.setPointerCapture(e.pointerId);
      stage.classList.add("dragging");
      // If the user takes hold again mid-transition, start at the visible edge.
      const offset = panels[drag.current].getBoundingClientRect().left - stage.getBoundingClientRect().left;
      drag.x -= offset;
      clear();
    }
    const dx = e.clientX - drag.x;
    const direction = dx < 0 ? 1 : -1;
    const next = drag.current + direction;
    if (next !== drag.next) {
      clear();
      drag.next = next;
    }
    const limit = drag.size;
    drag.dx = panels[next] ? Math.max(-limit, Math.min(dx, limit)) : dx / (4 + Math.abs(dx) / 32);
    if (panels[next] && (!allowMotion.matches || comparing(drag.current, next))) {
      inputs[next].closest("label").classList.toggle("drag-candidate", Math.abs(dx) > 12);
      if (allowMotion.matches) comparison[drag.current].style.transform = shift(drag.dx * .035);
      return;
    }
    if (!allowMotion.matches) return;
    panels[drag.current].style.transform = shift(drag.dx);
    if (panels[next]) {
      panels[next].classList.add("in-transit");
      panels[next].style.transform = shift(direction * limit + drag.dx);
    }
  });
  function release(e) {
    // Touch browsers implicitly capture the original child before we take over.
    if (e.type === "lostpointercapture" && e.target !== stage) return;
    if (!drag || drag.id !== e.pointerId) return;
    const {current, next, dx, size, active} = drag;
    if (active) {
      stage.classList.remove("dragging");
      // A quick flick can travel less than a deliberate drag.
      const threshold = Math.min(size * .18, 22 + (e.timeStamp - drag.start) * .16);
      if (e.type === "pointerup" && panels[next] && Math.abs(dx) > threshold) {
        inputs[next].click();
      } else {
        clear();
        if (allowMotion.matches && stage.animate && comparing(current, next)) {
          comparison[current].animate({transform: [shift(dx * .035), "none"]}, {duration: 180, easing: settle});
        } else if (allowMotion.matches && stage.animate) {
          const options = {duration: 240, easing: settle};
          panels[current].animate({transform: [shift(dx), "none"]}, options);
          if (panels[next]) {
            const edge = Math.sign(next - current) * size;
            const neighbor = panels[next];
            neighbor.classList.add("in-transit");
            const back = neighbor.animate({transform: [shift(edge + dx), shift(edge)]}, options);
            back.onfinish = () => neighbor.classList.remove("in-transit");
          }
        }
      }
    }
    drag = null;
  }
  for (const name of ["pointerup", "pointercancel", "lostpointercapture", "pointerleave"]) {
    stage.addEventListener(name, release);
  }
  stage.addEventListener("dragstart", e => e.preventDefault());
  stage.addEventListener("click", e => {
    if (blockClick && e.detail) {
      e.preventDefault();
      e.stopPropagation();
    }
  }, true);
  return slide;
}

// Preserve the unchanged question and answer when switching only the persona.
function showDifference(demo, previous, next, input) {
  if (!allowMotion.matches || !next.animate) return;
  if (demo.id === "dialogue") {
    const selector = input.name === "scene" ? ".dialogue-question, .responses > div:first-child, .dialogue-reason > div:first-child" : "";
    if (selector) {
      next.querySelectorAll(selector).forEach(node => node.animate({opacity: [.48, 1]}, {duration: 180}));
    }
    next.querySelectorAll("mark").forEach((mark, i) => {
      mark.animate({backgroundSize: ["0% 100%", "100% 100%"]},
        {duration: 290, delay: i * 70, easing: settle, fill: "backwards"});
    });
    next.querySelectorAll(".responses > div:last-child, .dialogue-reason > div:not(:first-child)").forEach(node => {
      node.animate({opacity: [.32, 1], transform: ["translateY(3px)", "none"]}, {duration: 235, easing: settle});
    });
  }
  if (demo.matches(".search-cost, .detector-settings")) {
    const earlier = previous.querySelectorAll("i");
    next.querySelectorAll("i").forEach((bar, i) => {
      const ratio = parseFloat(earlier[i].style.getPropertyValue("--value")) / parseFloat(bar.style.getPropertyValue("--value"));
      if (Number.isFinite(ratio)) bar.animate({transform: ["scaleX(" + ratio + ")", "none"], transformOrigin: ["left", "left"]},
        {duration: 330, easing: settle, pseudoElement: "::after"});
    });
  }
}

// State keys follow the order of the selected radio groups, e.g. scene 2, persona 1.
for (const demo of document.querySelectorAll(".demo")) {
  const inputs = demo.querySelectorAll('input[type="radio"]');
  if (!demo.querySelector(":checked")) inputs[0].checked = true;
  const panels = [...demo.querySelectorAll(".demo-panel")];
  const stage = demo.querySelector(".work-stage");
  const switchPreview = stage && projectDeck(stage, inputs, panels);
  const table = demo.querySelector(".visit-table");
  const caption = demo.querySelector(".study-caption");
  const seaCaption = demo.querySelector(".sea-caption");
  const update = event => {
    const selected = Array.from(inputs).filter(input => input.checked);
    const key = selected.map(input => input.value).join("-");
    const from = panels.findIndex(panel => !panel.hidden);
    const to = panels.findIndex(panel => panel.dataset.selection === key);
    panels.forEach((panel, i) => {
      panel.hidden = i !== to;
      panel.inert = panel.hidden;
    });
    if (event?.type === "change" && !document.querySelector(".screen-viewer[open]") && from >= 0 && to >= 0 && from !== to) {
      if (switchPreview) switchPreview(from, to);
      else showDifference(demo, panels[from], panels[to], event.target);
    }
    if (seaCaption) seaCaption.textContent = panels[to].dataset.caption;
    if (caption) {
      caption.hidden = false;
      caption.querySelector(".study-count").textContent = (to + 1) + " / " + panels.length;
      caption.querySelector(".zoom-hint").hidden = !panels[to].querySelector(".screen-expand");
    }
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
  demo.querySelectorAll(".choice, .visit-hint, input[hidden]").forEach(el => { el.hidden = false; });
}

// Catch light on short stretches of water. The print remains complete without motion.
const water = document.querySelector(".shore canvas");
const context = water?.getContext("2d");
if (context && "IntersectionObserver" in window) {
  const shore = water.parentElement;
  const glints = Array.from({length: 290}, () => ({
    spread: Math.random() + Math.random() - 1,
    depth: Math.random(),
    phase: Math.random() * Math.PI * 2,
    length: 1 + Math.random() * 9,
  }));
  let focusX = .68, targetX = .68, lastInput = 0, previous = 0, frame = 0;
  function stop() {
    cancelAnimationFrame(frame);
    frame = 0;
    context.clearRect(0, 0, water.width, water.height);
  }
  function draw(now) {
    const t = now - lastInput;
    if (!allowMotion.matches || t > 1750 || document.hidden) return stop();
    const w = water.width, h = water.height;
    const fade = Math.min(1, (1750 - t) / 1200);
    focusX += (targetX - focusX) * (1 - Math.exp(-Math.max(0, now - previous) / 135));
    previous = now;
    context.clearRect(0, 0, w, h);
    context.fillStyle = "#fff1cb";
    for (const {spread, depth, phase, length} of glints) {
      const pulse = Math.sin(now * .004 + phase);
      if (pulse <= 0) continue;
      const x = focusX * w + h * (spread * (.17 + depth * .5) + .035 * pulse);
      const y = h * (.035 + depth * .87 + .01 * Math.cos(phase + now * .002));
      context.globalAlpha = pulse * pulse * fade * (1 - Math.abs(spread)) * (1 - depth * .86) * .86;
      context.fillRect(x, y, length * (.4 + depth) * h / 150, Math.max(1, h * (.003 + depth * .004)));
    }
    frame = requestAnimationFrame(draw);
  }
  function reflect(x) {
    if (!allowMotion.matches) return;
    targetX = x;
    lastInput = performance.now();
    if (frame) return;
    const ratio = Math.min(2, devicePixelRatio);
    water.width = Math.round(water.clientWidth * ratio);
    water.height = Math.round(water.clientHeight * ratio);
    focusX = targetX;
    previous = lastInput;
    frame = requestAnimationFrame(draw);
  }
  const respond = event => reflect((event.clientX - water.getBoundingClientRect().left) / water.clientWidth);
  shore.addEventListener("pointermove", respond, {passive: true});
  shore.addEventListener("pointerdown", respond, {passive: true});
  new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) stop();
    else if (entry.intersectionRatio >= .8) reflect(.68);
  }, {threshold: [0, .8]}).observe(shore);
  window.addEventListener("pagehide", stop);
  allowMotion.addEventListener("change", stop);
}
