// Enlarge the selected image without losing the reader's position in the case list.
const viewer = document.querySelector(".screen-viewer");
if (viewer?.showModal) {
  const allowMotion = matchMedia(document.body.classList.contains("detail-page")
    ? "(prefers-reduced-motion: no-preference)" : "not all");
  const settle = "cubic-bezier(.2,.75,.18,1)";
  const title = viewer.querySelector("strong");
  const photo = new Image();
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
    const expand = !frame.classList.contains("magnified");
    setScale(expand, ...point);
    if (event.target === scaleButton && event.detail === 0) {
      (expand ? frame : scaleButton).focus({preventScroll: true});
    }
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
    const options = {duration: out ? 230 : 320, easing: out ? "cubic-bezier(.45,0,.8,.45)" : settle};
    const start = getComputedStyle(photo).transform;
    photo.getAnimations().forEach(a => a.cancel());
    for (const bar of viewer.querySelectorAll("header, footer")) {
      bar.animate({opacity: out ? [1, 0] : [0, 1]}, {duration: out ? 150 : 260, fill: "both", delay: out ? 0 : 80});
    }
    // A thumbnail can be outside the viewport when the viewer closes.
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
  function displayPhoto(keepView = false) {
    if (!keepView) setScale(false);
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
  function show(shots, index, keepView = false) {
    collection = shots;
    position = index;
    origin = shots[index];
    displayPhoto(keepView);
    pager.hidden = shots.length < 2;
    count.textContent = (index + 1) + " / " + shots.length;
  }

  function step(direction) {
    if (closing || pager.hidden) return;
    photo.getAnimations().forEach(a => a.cancel());
    // Aligned before/after frames have identical dimensions. Keep the same viewport.
    const keepView = frame.classList.contains("magnified") && !!origin.closest("[data-aligned-shots]");
    show(collection, (position + direction + collection.length) % collection.length, keepView);
    // Leave the underlying tab and its caption on the last image viewed.
    const tabPanel = origin.closest('[role="tabpanel"]');
    if (tabPanel?.hidden) document.getElementById(tabPanel.getAttribute("aria-labelledby")).click();
    const comparison = origin.closest(".change-compare");
    if (comparison && origin.closest("figure[hidden]")) {
      comparison.querySelectorAll(".actions button")[position].click();
    }
    const panel = origin.closest(".demo-panel");
    const control = panel
      ? panel.closest(".demo").querySelector(`.choice input[value="${panel.dataset.selection}"]`)
      : origin.closest(".review-switch")?.querySelectorAll('input[type="radio"]')[position];
    if (control && !control.checked) {
      control.checked = true;
      control.dispatchEvent(new Event("change", {bubbles: true}));
    }
    if (!keepView && allowMotion.matches && photo.animate) {
      photo.animate([{opacity: .48, transform: "translateX(" + direction * 18 + "px)"},
        {opacity: 1, transform: "none"}], {duration: 235, easing: settle});
    }
  }
  previous.addEventListener("click", () => step(-1));
  next.addEventListener("click", () => step(1));
  viewer.addEventListener("keydown", event => {
    if (event.target === frame && (event.key === "Enter" || event.key === " ")) {
      event.preventDefault();
      scaleButton.click();
      return;
    }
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
  for (const study of document.querySelectorAll(".cms-shot, .work-study, .chapter-media, .body > .evidence, .ieum-tour, .change-pair, .pin-diff, .label-example, .gallery [role=tabpanel]")) {
    const shots = [...study.querySelectorAll("[data-screen] > img, [data-screen] > picture > img")];
    if (!shots.length) continue;
    const hint = study.querySelector(".ieum-note span");
    if (hint) hint.hidden = false;
    const zoomHint = study.querySelector(".zoom-hint");
    zoomHint?.addEventListener("click", () => {
      const panel = study.querySelector(".demo-panel:not([hidden])") || study;
      [...panel.querySelectorAll(".screen-expand")].find(button => button.getClientRects().length)?.click();
    });
    shots.forEach(shot => {
      const trigger = document.createElement("button");
      trigger.className = "screen-expand";
      trigger.type = "button";
      trigger.setAttribute("aria-haspopup", "dialog");
      trigger.setAttribute("aria-label", shot.alt + " 크게 보기");
      const openPhoto = event => {
        mobile = matchMedia("(max-width: 760px)").matches;
        frame.append(photo);
        const gallery = shot.closest(".gallery");
        const group = gallery ? [...gallery.querySelectorAll("[data-screen] img")] : shots;
        show(group, group.indexOf(shot));
        viewer.showModal();
        if (event.currentTarget.matches(".cms-open")) toggleScale(event);
        else zoom(false);
      };
      trigger.addEventListener("click", openPhoto);
      if (study.matches(".cms-shot")) {
        const chart = document.querySelector(".cms-open");
        chart?.setAttribute("aria-haspopup", "dialog");
        chart?.addEventListener("click", event => {
          if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
          event.preventDefault();
          openPhoto(event);
        });
      }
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
      if (zoomHint && (study.matches("[role=tabpanel]") || !shot.closest("[hidden]"))) zoomHint.hidden = false;
    });
  }
  close.addEventListener("click", dismiss);
  viewer.addEventListener("close", () => {
    if (viewer.open) return;
    photo.remove();
    photo.removeAttribute("src");
    // Native focus restoration fails when the original panel is now hidden.
    if (document.activeElement === document.body || viewer.contains(document.activeElement)) {
      origin.closest("[data-screen]").querySelector(".screen-expand")?.focus({preventScroll: true});
    }
  });
  viewer.addEventListener("cancel", e => {
    e.preventDefault();
    dismiss();
  });
  viewer.addEventListener("click", event => {
    if (event.target === viewer || (event.target === frame && !frame.classList.contains("magnified"))) dismiss();
  });
}
