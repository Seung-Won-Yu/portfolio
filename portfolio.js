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

// Keep the full list in the native disclosure when scripting is unavailable.
for (const row of document.querySelectorAll(".capability")) {
  const details = row.querySelector("details");
  const examples = details.querySelector("ul");
  const items = [...examples.children];
  let current = 0;
  const buttons = [...row.querySelectorAll(".capability-work li")].map((name, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = name.textContent;
    button.setAttribute("aria-controls", examples.id);
    name.replaceChildren(button);
    button.addEventListener("click", () => {
      const same = index === current;
      current = index;
      details.open = !details.open || !same;
      updateSkill();
    });
    return button;
  });
  function updateSkill() {
    buttons.forEach((button, index) => {
      button.setAttribute("aria-expanded", String(details.open && current === index));
      items[index].hidden = index !== current;
    });
  }
  examples.setAttribute("aria-live", "polite");
  examples.setAttribute("aria-atomic", "true");
  details.addEventListener("toggle", updateSkill);
  updateSkill();
}

// Store only the non-default filter and preview choices in links between cases.
const gallery = document.querySelector("#projects");
const filter = gallery?.querySelector(".project-tools fieldset");
const groups = ["all", "work", "other"];
const params = currentUrl.searchParams;
if (filter) {
  for (const input of gallery.querySelectorAll('input[type="radio"]')) {
    const selection = input.name === "work-filter"
      ? groups.indexOf(params.get("list")) : params.get(input.name);
    if (selection != null && String(selection) === input.value) input.checked = true;
  }
} else if (caseNav) {
  const next = document.querySelector("[data-next]");
  const filtered = next.dataset.next === params.get("list");
  next.hidden = !filtered;
  const regular = document.querySelector(".next-all");
  if (regular) regular.hidden = filtered;
  const choices = new URLSearchParams();
  for (const [key, value] of params) {
    if ((key === "list" && filtered) || (/^sample-[a-z]+$/.test(key) && /^[1-9]$/.test(value))) {
      choices.set(key, value);
    }
  }
  for (const link of document.querySelectorAll(".mobile-return, .case-return, .case-nav a, .header-row nav a[href$='#projects']")) {
    link.search = choices.toString();
  }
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
    if (event?.type === "change" && from >= 0 && to >= 0 && from !== to) {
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

// Enlarge the selected image without losing the reader's position in the case list.
const viewer = document.querySelector(".screen-viewer");
if (viewer?.showModal) {
  const title = viewer.querySelector("strong");
  const photo = viewer.querySelector("img");
  const frame = viewer.querySelector(".photo-window");
  const scaleButton = viewer.querySelector(".photo-scale");
  const pager = viewer.querySelector(".photo-pager");
  const count = pager.querySelector("span");
  const [previous, next] = pager.querySelectorAll("button");
  const source = viewer.querySelector("a");
  const close = viewer.querySelector("header button");
  let origin, collection, position;
  let closing = false;
  // Keep the tapped point in view and use native panning at full resolution.
  function setScale(expanded, x = .5, y = .5) {
    // Keep a useful second zoom level even when the original already fits.
    if (expanded) frame.style.setProperty("--zoom-width", Math.round(photo.offsetWidth * 1.65) + "px");
    frame.classList.toggle("magnified", expanded);
    scaleButton.setAttribute("aria-pressed", String(expanded));
    scaleButton.textContent = expanded ? "전체 보기" : "확대";
    if (expanded) {
      frame.tabIndex = 0;
      frame.scrollLeft = photo.offsetWidth * x - frame.clientWidth / 2;
      frame.scrollTop = photo.offsetHeight * y - frame.clientHeight / 2;
    } else {
      frame.removeAttribute("tabindex");
    }
  }
  function toggleScale(event) {
    if (closing || (event.target === photo && swiped)) return;
    photo.getAnimations().forEach(animation => animation.cancel());
    // Button zoom starts on the detail being compared. Direct taps keep their own focus.
    const focus = origin.closest("[data-screen]").dataset.focus;
    const point = event.target === photo
      ? [event.offsetX / photo.offsetWidth, event.offsetY / photo.offsetHeight]
      : focus ? focus.split(" ").map(Number) : [];
    setScale(!frame.classList.contains("magnified"), ...point);
  }
  scaleButton.addEventListener("click", toggleScale);
  photo.addEventListener("click", toggleScale);
  // Move from the thumbnail's on-screen bounds, even on narrow viewports.
  function zoom(out) {
    if (!allowMotion.matches || !photo.animate) return;
    if (out && (!origin.clientWidth || getComputedStyle(origin).visibility === "hidden" || frame.classList.contains("magnified"))) {
      return viewer.animate({opacity: [1, 0]}, {duration: 150, easing: settle});
    }
    const small = origin.getBoundingClientRect();
    const large = photo.getBoundingClientRect();
    if (!large.width || !large.height) return;
    const x = small.left + small.width / 2 - large.left - large.width / 2;
    const y = small.top + small.height / 2 - large.top - large.height / 2;
    const scale = Math.min(small.width / large.width, small.height / large.height);
    const thumb = `translate(${x}px, ${y}px) scale(${scale})`;
    const options = {duration: out ? 230 : 390, easing: out ? "cubic-bezier(.45,0,.8,.45)" : settle};
    const start = getComputedStyle(photo).transform;
    photo.getAnimations().forEach(a => a.cancel());
    for (const bar of viewer.querySelectorAll("header, footer")) {
      bar.animate({opacity: out ? [1, 0] : [0, 1]}, {duration: out ? 150 : 260, fill: "both", delay: out ? 0 : 80});
    }
    // The alternate AutoLabel crop may not be the selected thumbnail.
    if (out && (small.bottom < 0 || small.top > innerHeight || origin.closest("[hidden]"))) {
      return photo.animate({opacity: [1, 0]}, options);
    }
    return photo.animate({transform: out ? [start, thumb] : [thumb, "none"]}, options);
  }
  function dismiss() {
    if (closing) return;
    closing = true;
    viewer.classList.add("closing");
    const animation = zoom(true);
    const done = () => {
      viewer.close();
      viewer.classList.remove("closing");
      viewer.getAnimations({subtree: true}).forEach(a => a.cancel());
      closing = false;
    };
    if (animation) animation.onfinish = animation.oncancel = done;
    else done();
  }
  // Keep the chosen viewport while browsing other screens in the same project.
  const size = viewer.querySelector(".screen-size");
  let mobile;
  function displayPhoto() {
    setScale(false);
    const screen = origin.closest("[data-screen]").dataset;
    const alternate = screen.mobile;
    const compact = mobile && alternate;
    photo.width = compact ? 390 : Number(origin.getAttribute("width"));
    photo.height = compact ? 640 : Number(origin.getAttribute("height"));
    title.textContent = alternate
      ? screen.screen + (compact ? " · 모바일" : " · PC")
      : screen.screen || origin.alt;
    source.href = photo.src = compact ? alternate : origin.src;
    photo.alt = origin.alt;
    size.hidden = !alternate;
    size.textContent = compact ? "PC 화면" : "모바일 화면";
  }
  size.addEventListener("click", () => {
    if (closing) return;
    mobile = !mobile;
    displayPhoto();
  });
  function show(shots, index) {
    collection = shots;
    position = index;
    origin = shots[index];
    displayPhoto();
    pager.hidden = shots.length < 2;
    count.textContent = (index + 1) + " / " + shots.length;
  }

  function step(direction) {
    if (closing || pager.hidden) return;
    photo.getAnimations().forEach(a => a.cancel());
    show(collection, (position + direction + collection.length) % collection.length);
    if (allowMotion.matches && photo.animate) {
      photo.animate([{opacity: .48, transform: "translateX(" + direction * 18 + "px)"},
        {opacity: 1, transform: "none"}], {duration: 235, easing: settle});
    }
  }
  previous.addEventListener("click", () => step(-1));
  next.addEventListener("click", () => step(1));
  viewer.addEventListener("keydown", event => {
    if (event.metaKey || event.ctrlKey || event.altKey || pager.hidden ||
        frame.classList.contains("magnified")) return;
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    step(event.key === "ArrowLeft" ? -1 : 1);
  });

  // At full resolution the browser owns panning. A short drag at fit size settles back.
  let swipe;
  let swiped = false;
  photo.addEventListener("pointerdown", event => {
    swiped = false;
    if (closing || pager.hidden || event.button !== 0 || !event.isPrimary ||
        frame.classList.contains("magnified")) return;
    swipe = {id: event.pointerId, x: event.clientX, y: event.clientY};
  });
  photo.addEventListener("pointermove", event => {
    if (event.pointerId !== swipe?.id) return;
    const dx = event.clientX - swipe.x;
    if (!swiped) {
      if (Math.abs(dx) < 8) return;
      if (Math.abs(dx) < Math.abs(event.clientY - swipe.y)) { swipe = null; return; }
      photo.setPointerCapture(event.pointerId);
      photo.getAnimations().forEach(a => a.cancel());
      swiped = true;
    }
    if (allowMotion.matches) photo.style.transform = "translateX(" + dx * .42 + "px)";
  });
  function endSwipe(event) {
    if (event.pointerId !== swipe?.id) return;
    const dx = event.clientX - swipe.x;
    swipe = null;
    const start = photo.style.transform;
    photo.style.transform = "";
    if (!swiped) return;
    if (event.type === "pointerup" && Math.abs(dx) >= Math.min(64, photo.clientWidth * .18)) {
      step(dx < 0 ? 1 : -1);
    } else if (start && allowMotion.matches) {
      photo.animate({transform: [start, "none"]}, {duration: 180, easing: settle});
    }
  }
  for (const name of ["pointerup", "pointercancel", "lostpointercapture", "pointerleave"]) {
    photo.addEventListener(name, endSwipe);
  }
  photo.addEventListener("dragstart", event => event.preventDefault());
  for (const study of document.querySelectorAll(".work-study, .chapter-media, .ieum-tour, .change-pair, .label-example")) {
    const shots = [...study.querySelectorAll("[data-screen] > img, [data-screen] > picture > img")];
    if (!shots.length) continue;
    const hint = study.querySelector(".ieum-note span");
    if (hint) hint.hidden = false;
    const zoomHint = study.querySelector(".zoom-hint");
    zoomHint?.addEventListener("click", () => {
      const panel = study.querySelector(".demo-panel:not([hidden])") || study;
      panel.querySelector(".screen-expand")?.click();
    });
    shots.forEach((shot, index) => {
      const trigger = document.createElement("button");
      trigger.className = "screen-expand";
      trigger.type = "button";
      trigger.setAttribute("aria-haspopup", "dialog");
      trigger.setAttribute("aria-label", shot.alt + " 크게 보기");
      const openPhoto = () => {
        mobile = matchMedia("(max-width: 760px)").matches;
        show(shots, index);
        viewer.showModal();
        zoom(false);
      };
      trigger.addEventListener("click", openPhoto);
      (shot.closest("picture") || shot).after(trigger);
      const captionLink = shot.closest("figure")?.querySelector(".evidence-zoom");
      if (captionLink) {
        const button = document.createElement("button");
        button.className = captionLink.className;
        button.type = "button";
        button.textContent = "크게 보기";
        button.setAttribute("aria-haspopup", "dialog");
        button.addEventListener("click", openPhoto);
        captionLink.replaceWith(button);
      }
      if (zoomHint && !shot.closest("[hidden]")) zoomHint.hidden = false;
    });
  }
  close.addEventListener("click", dismiss);
  viewer.addEventListener("cancel", e => {
    e.preventDefault();
    dismiss();
  });
  viewer.addEventListener("click", event => {
    if (event.target === viewer || (event.target === frame && !frame.classList.contains("magnified"))) dismiss();
  });
}


function syncGalleryLinks(event) {
  const choices = new URLSearchParams();
  const group = groups[filter.querySelector(":checked").value];
  if (group !== "all") choices.set("list", group);
  for (const input of gallery.querySelectorAll(".work-study input:checked")) {
    if (input.value !== "0") choices.set(input.name, input.value);
  }
  if (event?.type === "change") {
    const url = new URL(location.href);
    for (const key of [...url.searchParams.keys()]) {
      if (key === "list" || key.startsWith("sample-")) url.searchParams.delete(key);
    }
    for (const [key, value] of choices) url.searchParams.set(key, value);
    if (document.getElementById(url.hash.slice(1))?.closest(".work-item[hidden]")) url.hash = "projects";
    history.replaceState(history.state, "", url);
  }
  for (const link of gallery.querySelectorAll(".work-head a, .work-action a, .work-direct a")) {
    if (link.origin === location.origin) link.search = choices.toString();
  }
}
if (filter) {
  const items = gallery.querySelectorAll("[data-group]");
  function applyFilter(event) {
    const group = groups[filter.querySelector(":checked").value];
    for (const item of items) {
      item.hidden = group !== "all" && group !== item.dataset.group;
    }
    if (event?.type === "change" && allowMotion.matches) {
      const list = document.querySelector(".work-list");
      list.getAnimations().forEach(animation => animation.cancel());
      list.animate({opacity: [.55, 1], transform: ["translateY(5px)", "none"]}, {duration: 230, easing: settle});
    }
  }
  function revealAnchor() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target?.closest(".work-item[hidden]")) return;
    filter.querySelector("input").click();
    target.scrollIntoView();
  }
  gallery.addEventListener("change", syncGalleryLinks);
  window.addEventListener("pageshow", syncGalleryLinks);
  syncGalleryLinks();
  filter.hidden = false;
  filter.addEventListener("change", applyFilter);
  window.addEventListener("hashchange", revealAnchor);
  window.addEventListener("pageshow", event => {
    applyFilter();
    revealAnchor();
    if (oldPreview && !event.persisted) document.getElementById("preview-haewang")?.scrollIntoView();
  });
  applyFilter();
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

// Keep one chronological index for wide screens and the compact disclosure.
if (gallery) {
  const index = gallery.querySelector(".project-index");
  const tools = gallery.querySelector(".project-tools");
  const summary = index.querySelector("summary");
  const label = summary.querySelector(".current-project");
  const wide = matchMedia("(min-width: 901px)");
  const links = Array.from(index.querySelectorAll("a"), link => ({
    link, item: document.getElementById(link.hash.slice(1)),
  }));
  let queued = false;
  function markProject() {
    queued = false;
    const box = gallery.getBoundingClientRect();
    if (box.top > innerHeight || box.bottom < 0) return;
    const edge = Math.max(tools.getBoundingClientRect().bottom + 30, innerHeight * .43);
    let current;
    for (const entry of links) {
      if (entry.item.hidden) continue;
      if (!current || entry.item.getBoundingClientRect().top <= edge) current = entry.link;
    }
    if (!current) return;
    if (!current.hasAttribute("aria-current")) {
      index.querySelector("[aria-current]")?.removeAttribute("aria-current");
      current.setAttribute("aria-current", "location");
      label.textContent = current.firstChild.textContent;
    }
    if (wide.matches) {
      index.style.setProperty("--mark-left", current.offsetLeft + "px");
      index.style.setProperty("--mark-width", current.offsetWidth);
    }
  }
  function scheduleMark() {
    if (!queued) requestAnimationFrame(markProject);
    queued = true;
  }
  function layoutIndex() {
    index.classList.toggle("wide", wide.matches);
    index.open = wide.matches;
    scheduleMark();
  }
  function collapse() {
    if (!wide.matches && index.open) index.open = false;
  }
  document.addEventListener("pointerdown", event => {
    if (!index.contains(event.target)) collapse();
  });
  index.addEventListener("keydown", event => {
    if (event.key === "Escape" && !wide.matches) {
      collapse();
      summary.focus({preventScroll: true});
    }
  });
  index.addEventListener("click", event => {
    const link = event.target.closest("a");
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    collapse();
  });
  document.addEventListener("focusin", event => {
    if (!index.contains(event.target)) collapse();
  });
  wide.addEventListener("change", layoutIndex);
  window.addEventListener("scroll", scheduleMark, {passive: true});
  window.addEventListener("resize", scheduleMark);
  window.addEventListener("pageshow", layoutIndex);
  filter.addEventListener("change", () => {
    // A filter can now be changed from any project in the sticky index.
    collapse();
    const first = gallery.querySelector(".work-item:not([hidden])");
    if (first.getBoundingClientRect().top < tools.getBoundingClientRect().bottom) {
      first.scrollIntoView({block: "start"});
      const url = new URL(location.href);
      url.hash = "projects";
      history.replaceState(history.state, "", url);
    }
    scheduleMark();
  });
  new ResizeObserver(scheduleMark).observe(gallery);
  layoutIndex();
}
