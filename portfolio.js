const filters = document.querySelector(".filters");
const showcaseControls = document.querySelector(".showcase-controls");

if (showcaseControls) {
  const buttons = Array.from(showcaseControls.querySelectorAll("button"));
  const panels = Array.from(document.querySelectorAll(".showcase-panel"));
  showcaseControls.hidden = false;

  showcaseControls.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-work]");
    if (!button) return;
    const panelId = button.getAttribute("aria-controls");
    buttons.forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
    panels.forEach((panel) => { panel.hidden = panel.id !== panelId; });
  });
}

if (filters) {
  const buttons = Array.from(filters.querySelectorAll("button"));
  const cards = Array.from(document.querySelectorAll(".work-card"));
  const status = document.querySelector("#filter-status");
  filters.hidden = false;

  filters.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-filter]");
    if (!button) return;

    const category = button.dataset.filter;
    buttons.forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
    cards.forEach((card) => {
      card.hidden = category !== "전체" && card.dataset.category !== category;
    });
    status.textContent = `${category} 프로젝트 ${cards.filter((card) => !card.hidden).length}개`;
  });
}
