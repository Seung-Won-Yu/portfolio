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

const allowMotion = matchMedia("(prefers-reduced-motion: no-preference)");
const settle = "cubic-bezier(.2,.75,.18,1)";

// Drag the actual previews. The radios remain the single source of selection.
function projectDeck(stage, inputs, panels) {
  let drag;
  let blockClick = false;
  const width = () => stage.getBoundingClientRect().width;
  const shift = x => `translateX(${x}px)`;
  function clear() {
    for (const panel of panels) {
      panel.getAnimations().forEach(a => a.cancel());
      panel.classList.remove("in-transit");
      panel.style.transform = "";
    }
  }
  function slide(from, to, dx = 0) {
    clear();
    if (!allowMotion.matches || !stage.animate) return;
    // The two query results share the same rows. Keep them still for comparison.
    if (!dx && [from, to].every(i => panels[i].querySelector(".query-result"))) {
      panels[to].querySelector("tfoot").animate({opacity: [.25, 1]}, {duration: 230});
      return;
    }
    const step = Math.sign(to - from) * width();
    const options = {duration: dx ? 300 : 380, easing: settle};
    const outgoing = panels[from];
    outgoing.classList.add("in-transit");
    const exit = outgoing.animate({transform: [shift(dx), shift(-step)]}, options);
    exit.onfinish = () => outgoing.classList.remove("in-transit");
    panels[to].animate({transform: [shift(step + dx), "none"]}, options);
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
      panels[drag.next]?.classList.remove("in-transit");
      drag.next = next;
    }
    const limit = drag.size;
    drag.dx = panels[next] ? Math.max(-limit, Math.min(dx, limit)) : dx / (4 + Math.abs(dx) / 32);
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
        if (allowMotion.matches && stage.animate) {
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
  return (from, to) => slide(from, to, drag?.dx);
}

// Keep the example frame in place while replacing its contents and caption.
function showSkill(previous, current) {
  if (!current.animate || !allowMotion.matches) return;
  const field = current.parentElement;
  field.getAnimations({subtree: true}).forEach(a => a.cancel());
  field.querySelector(".in-transit")?.classList.remove("in-transit");
  const image = current.querySelector(".skill-figure");
  previous.classList.add("in-transit");
  const reveal = image.animate({opacity: [0, 1]}, {duration: 280, easing: "ease-out"});
  image.firstElementChild.animate({transform: ["translateY(7px)", "none"]}, {
    duration: 390, easing: settle,
  });
  reveal.onfinish = () => previous.classList.remove("in-transit");
  for (const caption of current.querySelectorAll(":scope > :not(.skill-figure)")) {
    caption.animate({opacity: [0, 1], transform: ["translateY(5px)", "none"]}, {
      duration: 300, easing: settle,
    });
  }
}

// State keys follow the order of the selected radio groups, e.g. scene 2, persona 1.
for (const demo of document.querySelectorAll(".demo, .stack-group")) {
  const inputs = demo.querySelectorAll('input[type="radio"]');
  if (!demo.querySelector(":checked")) inputs[0].checked = true;
  const panels = [...demo.querySelectorAll(".demo-panel")];
  const stage = demo.querySelector(".work-stage");
  const switchPreview = stage && projectDeck(stage, inputs, panels);
  const table = demo.querySelector(".visit-table");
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
      else if (demo.matches(".stack-group")) showSkill(panels[from], panels[to]);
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
  let origin;
  let closing = false;
  // Move from the thumbnail's on-screen bounds, even on narrow viewports.
  function zoom(out) {
    if (!allowMotion.matches || !photo.animate || !origin?.clientWidth) return;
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
    if (out && origin.closest("[hidden]")) {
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
  const show = (current, other) => {
    if (closing) return;
    origin = current;
    photo.width = current.naturalWidth || current.width;
    photo.height = current.naturalHeight || current.height;
    title.textContent = current.alt;
    source.href = photo.src = current.src;
    photo.alt = current.alt;
    swap.textContent = other.parentElement.dataset.screen + " 보기";
    swap.onclick = () => {
      if (closing) return;
      show(other, current);
      if (allowMotion.matches && photo.animate) {
        photo.animate({opacity: [.35, 1]}, {duration: 220, easing: settle});
      }
    };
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
        zoom(false);
      });
      shot.after(trigger);
    });
  }
  close.addEventListener("click", dismiss);
  viewer.addEventListener("cancel", e => {
    e.preventDefault();
    dismiss();
  });
  viewer.addEventListener("click", event => {
    if (event.target === viewer) dismiss();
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
