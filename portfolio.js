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
    const verdict = seconds === 0 ? "자세 해제 · 시간 초기화" : seconds >= 1 ? "낙상 판정" : "판정까지 " + (1 - seconds).toFixed(1) + "초";
    duration.style.setProperty("--elapsed", (seconds / Number(duration.max) * 100) + "%");
    value.textContent = seconds.toFixed(1) + "초";
    duration.setAttribute("aria-valuetext", value.textContent + " · " + verdict);
    if (status.textContent !== verdict) status.textContent = verdict;
    preview.classList.toggle("detected", seconds >= 1);
  }
  duration.addEventListener("input", previewDuration);
  window.addEventListener("pageshow", previewDuration);
  preview.querySelectorAll('[data-seconds]').forEach(button => {
    button.addEventListener('click', () => {
      duration.value = button.dataset.seconds;
      previewDuration();
    });
  });
  preview.hidden = false;
  previewDuration();
}

// Follow the selected example into its explanation, accepting only existing options.
for (const [parameter, selector, value] of [
  ["plan", '.query-plan input[name="query-plan"]', input => input.value],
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

// State keys follow the order of the selected radio groups, e.g. scene 2, persona 1.
for (const demo of document.querySelectorAll(".demo")) {
  const inputs = demo.querySelectorAll('input[type="radio"]');
  if (!demo.querySelector(":checked")) inputs[0].checked = true;
  const panels = [...demo.querySelectorAll(".demo-panel")];
  const table = demo.querySelector(".visit-table");
  const caption = demo.querySelector(".study-caption");
  const seaCaption = demo.querySelector(".sea-caption");
  const update = () => {
    const selected = Array.from(inputs).filter(input => input.checked);
    const key = selected.map(input => input.value).join("-");
    const to = panels.findIndex(panel => panel.dataset.selection === key);
    panels.forEach((panel, i) => {
      panel.hidden = i !== to;
      panel.inert = panel.hidden;
    });
    if (seaCaption) seaCaption.textContent = panels[to].dataset.caption;
    if (caption) {
      caption.hidden = false;
      caption.querySelector(".study-count").textContent = (to + 1) + " / " + panels.length;
      caption.querySelector(".zoom-hint").hidden = !panels[to].querySelector(".screen-expand");
    }
    if (table) {
      const column = selected[0].closest("th").cellIndex;
      const days = Number(selected[0].dataset.days);
      const output = document.querySelector(".query-summary");
      if (output) {
        const counts = Array.from(table.tBodies[0].rows, row =>
          row.cells[0].textContent + " " + row.cells[column].textContent);
        output.textContent = "최근 " + days + "일 순방문자 · " + counts.join(" · ") + " (예시)";
        document.querySelectorAll("[data-window]").forEach(button => {
          button.setAttribute("aria-pressed", button.dataset.window === String(days));
        });
      }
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

// Both views use the same visit table, including keyboard selections.
for (const button of document.querySelectorAll("[data-window]")) {
  button.addEventListener("click", () => document.getElementById("period-" + button.dataset.window).click());
}

// Manual choices always win, including keyboard changes before the first crossing.
const comparisons = document.querySelectorAll('.fig[data-auto], .handoff-state, [data-aligned-shots]');
for (const figure of comparisons) {
  const touch = () => { figure.dataset.manual = 'true'; };
  figure.addEventListener('change', touch);
  figure.addEventListener('click', event => {
    if (event.target.closest('button, label, input')) touch();
    const button = event.target.closest('[data-set]');
    if (button) setState(figure, button.dataset.set);
  });
}
function setState(figure, state) {
  figure.dataset.state = state;
  figure.querySelectorAll('[data-set]').forEach(button => {
    button.setAttribute('aria-pressed', button.dataset.set === state);
  });
}
if ('IntersectionObserver' in window && CSS.supports('animation-timeline:view()')) {
  const calm = matchMedia('(prefers-reduced-motion:reduce)');
  const pending = new Set(comparisons);
  let observer;
  function observe() {
    observer?.disconnect();
    if (calm.matches) return;
    observer = new IntersectionObserver(entries => {
      for (const {target, isIntersecting} of entries) {
        if (!isIntersecting || !pending.delete(target)) continue;
        observer.unobserve(target);
        setTimeout(() => {
          if (target.dataset.manual || calm.matches || target.contains(document.activeElement)) return;
          if (target.hasAttribute('data-auto')) setState(target, 'b');
          else target.querySelectorAll('input[type=radio]')[1].click();
        }, 500);
      }
    }, {rootMargin: '-' + Math.floor(innerHeight * .45) + 'px 0px'});
    pending.forEach(figure => observer.observe(figure));
  }
  addEventListener('resize', observe);
  calm.addEventListener('change', observe);
  observe();
}

// Local simulations use the same decision boundaries as the examples in the text.
const week = document.querySelector('.week');
if (week) {
  const days = [...week.querySelectorAll('[data-day]')];
  const retry = week.querySelector('[data-retry]');
  const reopen = week.querySelector('[data-reopen]');
  const total = week.querySelector('[role=status] strong');
  const explanation = week.querySelector('[role=status] p');
  let missing = days.find(button => button.matches('[aria-pressed=true]'));
  function showWeek(day, stage) {
    missing = day;
    for (const button of days) {
      button.setAttribute('aria-pressed', button === day);
      button.querySelector('b').textContent = button === day
        ? (stage === 'retry' ? '재요청' : '누락')
        : (stage === 'first' ? '수신' : '보관');
    }
    retry.disabled = stage === 'retry';
    reopen.disabled = stage !== 'first';
    total.textContent = stage === 'retry' ? '누적 8회 · 추가 요청 1회' : '누적 7회 · 추가 요청 0회';
    explanation.textContent = {
      first: day.dataset.day + '일차 물때만 누락됐습니다. 다른 여섯 날은 비교할 수 있습니다.',
      reopen: '화면을 다시 열어도 저장된 여섯 날을 그대로 보여 줍니다.',
      retry: day.dataset.day + '일차만 다시 요청했습니다. 다른 날은 저장된 결과를 썼습니다.'
    }[stage];
  }
  days.forEach(day => day.addEventListener('click', () => showWeek(day, 'first')));
  reopen.addEventListener('click', () => showWeek(missing, 'reopen'));
  retry.addEventListener('click', () => showWeek(missing, 'retry'));
  const initial = days[Number(currentUrl.searchParams.get('day')) - 1] || missing;
  showWeek(initial, ['first', 'reopen', 'retry'][currentUrl.searchParams.get('retry')] || 'first');
  week.hidden = false;
}

// Keep the before/after screenshots registered to the same origin when flipping.
const compare = document.querySelector('.change-compare');
if (compare) {
  const toggle = compare.querySelector('.layout-toggle');
  const actions = compare.querySelector('.actions');
  const shots = compare.querySelectorAll('.change-pair figure');
  const choices = actions.querySelectorAll('button');
  function showChange(single, index) {
    actions.hidden = !single;
    toggle.setAttribute('aria-pressed', single);
    toggle.textContent = single ? '두 화면 나란히 보기' : '같은 위치에서 비교';
    shots.forEach((shot, i) => {
      choices[i].setAttribute('aria-pressed', i === index);
      shot.hidden = single && i !== index;
    });
  }
  toggle.addEventListener('click', () => showChange(actions.hidden, 0));
  choices.forEach((button, i) => button.addEventListener('click', () => showChange(true, i)));
  toggle.hidden = false;
}
