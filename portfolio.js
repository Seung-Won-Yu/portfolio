if (document.body.classList.contains("profile-page")) {
  const movedSections = {
    "#skills": "skills.html",
    "#projects": "projects.html",
    "#all-projects": "projects.html#all-projects",
  };
  const destination = movedSections[location.hash];
  if (destination) {
    const url = new URL(destination, location.href);
    url.searchParams.set("v", document.body.dataset.pageVersion);
    location.replace(url);
  }
}

const tabList = document.querySelector(".project-tabs");

if (tabList) {
  const tabs = Array.from(tabList.querySelectorAll("button"));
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

  tabs.forEach((tab, index) => {
    const panel = panels[index];
    tab.setAttribute("role", "tab");
    panel.setAttribute("role", "tabpanel");
    panel.setAttribute("aria-labelledby", tab.id);
    panel.tabIndex = 0;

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

  selectTab(0);
  tabList.hidden = false;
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
