const pageDestination = document.getElementById("page-destination");
const currentUrl = new URL(location.href);
const hasVersion = currentUrl.searchParams.has("v");

if (hasVersion) currentUrl.searchParams.delete("v");

if (pageDestination) {
  const destination = new URL(pageDestination.href);
  destination.search = currentUrl.search;
  if (currentUrl.hash) destination.hash = currentUrl.hash;
  location.replace(destination.href);
} else if (hasVersion || currentUrl.pathname.endsWith("/index.html")) {
  currentUrl.pathname = currentUrl.pathname.replace(/index\.html$/, "");
  history.replaceState(history.state, "", currentUrl.href);
}

if (document.body.classList.contains("overview-page")) {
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
