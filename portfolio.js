const sectionDestination = document.getElementById("section-destination");

if (sectionDestination) {
  const destination = new URL(sectionDestination.href);
  if (location.hash) destination.hash = location.hash;
  location.replace(destination.href);
} else if (document.body.classList.contains("overview-page")) {
  const header = document.querySelector(".site-header");
  const sections = Array.from(header.querySelectorAll("nav a"), link => ({
    link,
    section: document.getElementById(link.hash.slice(1)),
  }));
  let currentLink;
  let pending = false;

  function updateCurrentSection() {
    pending = false;
    const readingLine = Math.max(header.offsetHeight + 24, window.innerHeight * 0.3);
    let nextLink = sections[0].link;
    for (const {link, section} of sections) {
      if (section.getBoundingClientRect().top > readingLine) break;
      nextLink = link;
    }
    if (currentLink === nextLink) return;
    currentLink?.removeAttribute("aria-current");
    nextLink.setAttribute("aria-current", "location");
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
  updateCurrentSection();
}
