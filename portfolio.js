const filters = document.querySelector(".filters");
const showcase = document.querySelector(".showcase");

if (showcase) {
  const controls = showcase.querySelector(".showcase-controls");
  const tabs = Array.from(controls.querySelectorAll('[role="tab"]'));
  const panels = Array.from(showcase.querySelectorAll(".showcase-panel"));

  function selectWork(index) {
    const panelId = tabs[index].getAttribute("aria-controls");
    controls.style.setProperty("--work-index", index);

    tabs.forEach((tab, tabIndex) => {
      const selected = tabIndex === index;
      tab.setAttribute("aria-selected", String(selected));
      tab.tabIndex = selected ? 0 : -1;
    });

    panels.forEach((panel) => {
      const inactive = panel.id !== panelId;
      panel.setAttribute("aria-hidden", String(inactive));
      panel.inert = inactive;
    });
  }

  selectWork(0);
  showcase.classList.add("showcase-ready");
  panels.forEach((panel) => { panel.hidden = false; });
  controls.hidden = false;

  controls.addEventListener("click", (event) => {
    const index = tabs.indexOf(event.target.closest('[role="tab"]'));
    if (index >= 0) selectWork(index);
  });

  controls.addEventListener("keydown", (event) => {
    const index = tabs.indexOf(event.target);
    if (index < 0) return;

    const targets = {
      ArrowLeft: (index + tabs.length - 1) % tabs.length,
      ArrowRight: (index + 1) % tabs.length,
      Home: 0,
      End: tabs.length - 1,
    };
    if (!Object.hasOwn(targets, event.key)) return;

    event.preventDefault();
    const nextIndex = targets[event.key];
    selectWork(nextIndex);
    tabs[nextIndex].focus();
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
