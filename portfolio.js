const inspector = document.querySelector("[data-inspector]");

if (inspector) {
  const tabList = inspector.querySelector('[role="tablist"]');
  const tabs = Array.from(tabList.querySelectorAll('[role="tab"]'));
  const panels = tabs.map((tab) => document.getElementById(tab.getAttribute("aria-controls")));

  function selectTab(index, focus = false) {
    tabs.forEach((tab, tabIndex) => {
      const selected = index === tabIndex;
      tab.setAttribute("aria-selected", String(selected));
      tab.tabIndex = selected ? 0 : -1;
      panels[tabIndex].hidden = !selected;
    });

    if (focus) tabs[index].focus();
  }

  panels.forEach((panel) => { panel.tabIndex = 0; });
  tabList.hidden = false;
  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => selectTab(index));
    tab.addEventListener("keydown", (event) => {
      const destinations = {
        ArrowLeft: (index - 1 + tabs.length) % tabs.length,
        ArrowRight: (index + 1) % tabs.length,
        Home: 0,
        End: tabs.length - 1,
      };
      if (!Object.hasOwn(destinations, event.key)) return;
      event.preventDefault();
      selectTab(destinations[event.key], true);
    });
  });
}

const filters = document.querySelector(".filters");

if (filters) {
  const buttons = Array.from(filters.querySelectorAll("button"));
  const projects = Array.from(document.querySelectorAll(".work-row"));
  const status = document.querySelector("#filter-status");
  filters.hidden = false;

  filters.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-filter]");
    if (!button) return;

    const category = button.dataset.filter;
    buttons.forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
    projects.forEach((project) => {
      project.hidden = category !== "전체" && project.dataset.category !== category;
    });
    status.textContent = `${category} 프로젝트 ${projects.filter((project) => !project.hidden).length}개`;
  });
}
