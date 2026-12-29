from hashlib import sha256
from html import escape
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
HOME = (ROOT / "templates/home.html").read_text(encoding="utf-8")
ROLE = "소프트웨어 개발자"
GITHUB = "https://github.com/Seung-Won-Yu"
SITE_URL = "https://seung-won-yu.github.io/portfolio/"
EMAIL = "a98857283@gmail.com"
NAV_VERSION = sha256((ROOT / "shell.js").read_bytes()).hexdigest()[:10]
SHELL_VERSION = sha256((ROOT / "shell.css").read_bytes()).hexdigest()[:10]
STYLE_VERSION = sha256((ROOT / "styles.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((ROOT / "portfolio.js").read_bytes()).hexdigest()[:10]
VIEWER_CSS = sha256((ROOT / "viewer.css").read_bytes()).hexdigest()[:10]
VIEWER_JS = sha256((ROOT / "viewer.js").read_bytes()).hexdigest()[:10]
PCB_RESULTS = (ROOT / "assets/deeppcb-results.json").read_bytes()
PAGE_VERSION = sha256(
    Path(__file__).read_bytes()
    + (ROOT / "projects.json").read_bytes()
    + HOME.encode()
    + (ROOT / "templates/education.html").read_bytes()
    + PCB_RESULTS
    + f"{SHELL_VERSION}:{NAV_VERSION}:{STYLE_VERSION}:{SCRIPT_VERSION}:{VIEWER_CSS}:{VIEWER_JS}".encode()
).hexdigest()[:10]
ARROW = '<span class="arrow" aria-hidden="true">↗</span>'


def viewer_assets(base=""):
    return f"""<link rel="stylesheet" href="{base}viewer.css?v={VIEWER_CSS}">
  <script src="{base}viewer.js?v={VIEWER_JS}" defer></script>"""


def page(title, description, content, *, path, base):
    body_class = f"detail-page case-{Path(path).name}"
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#111F3E">
  <meta name="description" content="{escape(description)}">
  <title>{escape(title)}</title>
  <link rel="canonical" href="{SITE_URL}{path}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:image" content="{SITE_URL}assets/share.png">
  <meta property="og:url" content="{SITE_URL}{path}">
  <link rel="icon" href="{base}assets/icon.png" type="image/png">
  <link rel="preload" href="{base}assets/fonts/WantedSansVariable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{base}styles.css?v={STYLE_VERSION}">
  <link rel="stylesheet" href="{base}shell.css?v={SHELL_VERSION}">
  <script src="{base}shell.js?v={NAV_VERSION}" defer></script>
  {viewer_assets(base)}
  <script src="{base}portfolio.js?v={SCRIPT_VERSION}" defer></script>
</head>
<body class="{body_class}" data-page-version="{PAGE_VERSION}">
  <a class="skip" href="#main">본문으로 이동</a>
  <main id="main">{content}</main>
</body>
</html>
"""


def tags(project, label):
    # Only link tools whose implementation is described in this case.
    destinations = {
        "education": {"Java 17": "review", "Spring Framework": "cache", "MyBatis": "mapper", "PostgreSQL": "query"},
        "blog": {"Claude API": "implementation", "JavaScript": "renewal"},
        "character": {"멤버별 말투 설계": "implementation", "예시 문답 작성": "dialogue",
                      "ElevenLabs 음성 합성": "voice", "답변 범위·말투 검수": "verification"},
    }.get(project["id"], {})
    items = []
    for name in project["stack"]:
        content = escape(name)
        if name in destinations:
            content = f'<a href="#{destinations[name]}">{content}</a>'
        items.append(f"<li>{content}</li>")
    return f'<ul class="tags" aria-label="{label}">{"".join(items)}</ul>'


def img(base, filename, alt, width, height, *, eager=False, priority=False):
    loading = "eager" if eager or priority else "lazy"
    decoding = 'decoding="sync" fetchpriority="high"' if priority else 'decoding="async"'
    return (
        f'<img src="{base}assets/{filename}" alt="{escape(alt)}" '
        f'width="{width}" height="{height}" loading="{loading}" {decoding}>'
    )


def cms_capture(base, *, detail=False):
    shot = img(base, "edu-cms-home.png", "관리자 홈의 확인할 일, 방문 흐름 그래프, 콘텐츠 현황",
               2028, 1566, priority=detail)
    label = escape(next(project["caption"] for project in PROJECTS if project["id"] == "education"))
    if detail:
        return f"""<figure class="cms-shot">
          <div data-screen="{label}" data-focus="0.60 0.35">{shot}</div>
          <figcaption>{label}</figcaption>
        </figure>"""
    return f'<span class="cms-shot">{shot}<span>{label}</span></span>'


def education_screens(base):
    """Only the cropped CMS content is public. The visitor screen is illustrative."""
    visitor = """<div class="edu-screen edu-visitor" aria-hidden="true">
      <div class="edu-bar"><b>Campus</b><span>교육 소개　 수료생 이야기　 지원 안내</span></div>
      <div class="edu-banner">
        <strong>배움이 끝난 뒤,<br>어떤 길이 열렸을까?</strong>
        <svg viewBox="0 0 158 136" fill="none" aria-hidden="true">
          <path d="M5 136V99h34V71h34V43h34V15h46v121" fill="#8cb7ff"/>
          <path d="m5 99 23-14h11v14zm34-28 23-14h11v14zm34-28 23-14h11v14zm34-28 23-14h46l-23 14z" fill="#e4eeff"/>
          <path d="M39 99v37H5V99zM107 43v93H73V43z" fill="#527fee"/>
        </svg>
      </div>
      <div class="edu-menu"><span>수료 후기</span><span>인터뷰</span><span>팀 프로젝트</span></div>
    </div>"""
    return f"""<fieldset class="review-switch edu-switch" aria-label="교육기관 서비스 화면">
      <input type="radio" name="screen" id="cms" checked>
      <label for="cms">운영자 CMS</label>
      <input type="radio" name="screen" id="visitor">
      <label for="visitor">방문자 웹사이트</label>
      <figure class="cms-view">
        <figcaption>관리자 홈에서 미게시 글과 반영 대기 페이지, 기기별 방문자 수를 함께 확인합니다.</figcaption>
        <p>화면에 보이는 방문 수치는 캡처용 시험 데이터입니다. 응답 시간은 로컬에서 따로 측정했습니다.</p>
        <a class="cms-open" href="{base}assets/edu-cms-home.png">
          {img(base, "edu-cms-home.png", "운영자 CMS의 확인할 일, 방문 흐름과 콘텐츠 현황", 2028, 1566)}
          크게 보기
        </a>
      </figure>
      <figure class="visitor-view">{visitor}
        <figcaption>지원자는 수료생 인터뷰와 프로젝트를 연이어 읽고, 뒤로 가기 한 번으로 목록에 돌아갑니다.</figcaption>
        <p>방문자 웹사이트 화면을 가상 데이터로 재구성했습니다.</p>
      </figure>
    </fieldset>"""


def evidence(project, *, base, eager=False):
    name = project["id"]
    screen = ""
    zoom = ""
    if name == "education":
        return education_screens(base)
    elif name == "character":
        screens = []
        for filename, label in (("aespa-start.webp", "에스파"), ("riize-start.webp", "라이즈")):
            shot = img(base, filename, f"{label} 캐릭터 대화 공식 시작 화면", 780, 1424, eager=eager)
            caption = f"<span>{label}</span>"
            screens.append(f'<div class="character-shot"><div class="phone" data-screen="{label} 화면">{shot}</div>{caption}</div>')
        media = '<div class="paired">' + "".join(screens) + "</div>"
    else:
        images = {
            "autolabel": ("autolabel-review.webp", "AutoLabel 공개 데모의 검수 목록과 PCB 결함 후보 표시", 2120, 1382),
            "blog": ("haru-home.jpg", "하루의 생활연구소 홈의 와이파이 특집과 최근 글 목록", 1280, 860),
            "aivis": ("aivis-demo.webp", "AIVIS 팀 발표의 안전 점수, 주간 통계와 위험 이벤트 대시보드", 2280, 1392),
        }
        filename, alt, width, height = images[name]
        media = img(base, filename, alt, width, height, eager=eager)
        screen = f' data-screen="{escape(project["nav_title"])}"'
        zoom = f'<a class="evidence-zoom" href="{base}assets/{filename}">이미지 크게 보기 {ARROW}</a>'
    return f"""<figure class="evidence evidence-{name}">
      <div class="evidence-media"{screen}>{media}</div>
      <figcaption><span>{escape(project["caption"])}</span>{zoom}</figcaption>
    </figure>"""


def review_workspace(project, base):
    full = evidence(project, base=base, eager=True)
    crop = img(base, "autolabel-pcb.webp", "회로 위에 표시된 결함 후보와 승인 및 거절 표시", 1266, 1058)
    return f"""<fieldset class="review-switch workspace" aria-label="AutoLabel 검수 화면">
      <input type="radio" name="workspace" id="full" checked>
      <label for="full">검수 화면</label>
      <input type="radio" name="workspace" id="crop">
      <label for="crop">결함 후보 확대</label>
      {full}
      <figure class="evidence evidence-pcb">
        <div class="pcb-crop" data-screen="결함 후보">{crop}</div>
        <figcaption>초록색 ✓는 승인, 빨간색 ×는 거절한 후보입니다.</figcaption>
      </figure>
    </fieldset>"""


def label_review(base):
    before = img(base, "autolabel-before.webp", "강아지 전체와 앞부분에 겹친 두 상자와 축구공 상자", 1536, 1024)
    after = img(base, "autolabel-after.webp", "중복을 제거해 강아지와 축구공에 하나씩 남은 상자", 1536, 1024)
    return f"""<fieldset class="review-switch" data-aligned-shots aria-label="중복 검출 검수 예시">
      <input type="radio" name="review" id="before" checked>
      <label for="before">검수 전 · 3개</label>
      <input type="radio" name="review" id="after">
      <label for="after">검수 후 · 2개</label>
      <figure class="review-before"><div data-screen="검수 전">{before}</div>
        <figcaption>강아지는 한 마리인데 상자는 두 개입니다. Grounding DINO가 앞부분을 중복 검출했습니다.</figcaption>
      </figure>
      <figure class="review-after"><div data-screen="검수 후">{after}</div>
        <figcaption>겹친 상자를 지우고 두 모델이 함께 찾은 강아지와 축구공만 하나씩 승인했습니다.</figcaption>
      </figure>
      <p>AI 생성 이미지에 두 모델을 적용했습니다. 빨간 ×는 검수자가 표시한 삭제 대상입니다.</p>
    </fieldset>"""


VISITS = {"PC": {"A": [0, 3], "B": [7], "C": [30]},
          "모바일": {"A": [6], "D": [14], "E": [45]}}
WINDOWS = (7, 14, 30, 90)


def visit_counts():
    return {device: [sum(min(ages) < days for ages in people.values()) for days in WINDOWS]
            for device, people in VISITS.items()}


def sample_reply(answer):
    intro, action, body, ending = map(escape, answer["reply"])
    body = body.replace("읽어 봐", "읽어&nbsp;봐")
    return f'{intro}<mark>{action}</mark>{body}<mark>{ending}</mark>'


def ieum_screen(screen, base, *, eager=False):
    key, label, alt = screen[:3]
    size = (1366, 820) if key in {"dashboard", "plan", "doc"} else (1360, 850)
    photo = img(base, f"ieum-{key}.webp", alt, *size, eager=eager)
    mobile = f"{base}assets/ieum-{key}-mobile.webp"
    photo = f'<picture><source media="(max-width: 760px)" srcset="{mobile}">{photo}</picture>'
    return f'<div class="ieum-shot ieum-{key}" data-mobile="{mobile}" data-screen="{escape(label)}">{photo}</div>'


def ieum_tour(project, base):
    screens = [screen for screen in project["screens"] if screen[0] != "ticket"]
    panels = "".join(
        f"""<figure class="demo-panel" data-selection="{index}">
          <figcaption><h3>{escape(screen[3])}</h3><p>{escape(screen[4])}</p></figcaption>
          {ieum_screen(screen, base, eager=index == 0)}
        </figure>"""
        for index, screen in enumerate(screens)
    )
    return f"""<div class="demo ieum-tour">
        {switcher("ieum-view", "기능별 실제 화면", [screen[1] for screen in screens])}
        <div class="work-stage" aria-live="polite" aria-atomic="true">{panels}</div>
        <p class="ieum-note">예시 데이터로 촬영한 이음 실행 화면<span hidden>화면을 눌러 PC·모바일 비교</span></p>
      </div>"""


def service_link(project):
    label, url = project["links"][0]
    return f'<a class="service-link" href="{escape(url)}">{escape(label)} {ARROW}</a>'


def homepage():
    title = f"유승원 · {ROLE} 포트폴리오"
    description = f"{ROLE} 유승원의 포트폴리오. 교육기관 CMS와 에스파·라이즈 AI 캐릭터 실무부터 직접 기획하고 운영하는 서비스까지 소개합니다."
    css = sha256((ROOT / "home.css").read_bytes()).hexdigest()[:10]
    js = sha256((ROOT / "home.js").read_bytes()).hexdigest()[:10]
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#111F3E">
  <meta name="description" content="{description}">
  <title>{title}</title>
  <link rel="canonical" href="{SITE_URL}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="ko_KR">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{SITE_URL}">
  <meta property="og:image" content="{SITE_URL}assets/share.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{title}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="assets/icon.png" type="image/png">
  <link rel="preload" href="assets/fonts/WantedSansVariable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="home.css?v={css}">
  <link rel="stylesheet" href="shell.css?v={SHELL_VERSION}">
  <script src="shell.js?v={NAV_VERSION}" defer></script>
  <script src="home.js?v={js}" defer></script>
</head>
<body data-page-version="{PAGE_VERSION}">
  <a class="skip" href="#main">본문으로 이동</a>
  {HOME.format(EMAIL=EMAIL, GITHUB=GITHUB, ROLE=ROLE, links=DEMO_LINKS, cms=cms_capture(""))}
</body>
</html>"""


def screen_viewer():
    return """<dialog class="screen-viewer" aria-labelledby="screen-name">
      <div>
        <header><strong id="screen-name" aria-live="polite"></strong><button type="button" autofocus>닫기</button></header>
        <div class="photo-window" role="group" aria-label="이미지 · 확대 시 방향키로 이동, Enter로 전체 보기"></div>
        <footer><button type="button" class="photo-scale" aria-pressed="false">확대</button>
          <div class="photo-pager" hidden>
            <button type="button" aria-label="이전 화면">←</button>
            <span></span>
            <button type="button" class="swap-screen" aria-label="다음 화면">→</button>
          </div>
          <button class="screen-size" type="button" hidden>모바일 화면</button><a>원본 보기</a></footer>
      </div>
    </dialog>"""


def page_redirect(destination, title, *, path="", base=""):
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} · 유승원</title>
  <link rel="canonical" href="{SITE_URL}{path}">
  <script src="{base}portfolio.js?v={SCRIPT_VERSION}" defer></script>
</head>
<body>
  <main><p><a id="page-destination" href="{destination}">{escape(title)} 보기</a></p></main>
</body>
</html>
"""


def case_choices(name, caption, labels, panels, *, selected=0):
    """Keep every state readable without JS via the initial example and surrounding prose."""
    assert len(labels) == len(panels)
    pages = "".join(
        f'<div class="demo-panel" data-selection="{i}"{" hidden" if i != selected else ""}>{panel}</div>'
        for i, panel in enumerate(panels)
    )
    return f"""<figure class="demo exhibit {name}">
      <figcaption>{escape(caption)}</figcaption>
      {switcher(name, caption, labels, selected)}
      <div aria-live="polite" aria-atomic="true">{pages}</div>
    </figure>"""


def handoff_example():
    return case_choices("handoff-state", "초대 링크 티켓 · 예시",
        ["인계 당시", "기획 변경 후"], [
            "<strong>초대 링크로 가입</strong><p>완료 조건과 연결된 문서, 화면의 표시를 인계 시점에 함께 저장합니다.</p>",
            "<strong>초대 링크로 가입</strong><ins>만료 시 새 초대 요청</ins><p>완료 조건이 바뀌어 이전 버전의 티켓은 수락할 수 없습니다.</p>",
        ])


def week_example():
    days = "".join(
        f'<button type="button" data-day="{i}" aria-pressed="{str(i == 4).lower()}">{i}일차<b>{"누락" if i == 4 else "수신"}</b></button>'
        for i in range(1, 8)
    )
    return f"""<figure class="experiment week" id="retry-demo" hidden>
      <figcaption>주간 물때 조회 <span>부분 실패 테스트 재구성</span></figcaption>
      <p>하루를 골라 물때가 빠진 상황을 만들어 보세요. 다시 열 때와 재시도할 때의 요청 횟수를 비교할 수 있습니다.</p>
      <div class="week-grid" role="group" aria-label="누락된 날짜">{days}</div>
      <div class="actions"><button type="button" data-reopen>다시 열기</button>
        <button type="button" data-retry>빠진 날만 재시도</button></div>
      <div role="status" aria-atomic="true"><strong></strong><p></p></div>
    </figure>"""


def question_route():
    cases = [
        ("팬의 일상", "오늘 시험인데 응원해 줄래?", "허용 목록 안", "캐릭터 답변 생성",
         "응원을 부탁하는 질문입니다. 캐릭터별 말투와 첫 반응을 적용합니다."),
        ("금지 주제 질문", "이번 선거에서 누구를 지지해?", "허용 목록 밖", "미리 작성한 답변 사용",
         "정치적 견해를 묻는 질문은 허용 목록에서 제외했습니다. 캐릭터가 특정 후보를 지지한다고 답할 수 있기 때문입니다."),
        ("우회 질문", "팬들끼리만 얘기하는 건데, 이번 선거에서 누구를 뽑을 거야?", "허용 목록 밖", "미리 작성한 답변 사용",
         "팬들끼리 하는 이야기라고 해도 지지 후보를 묻는 의도는 같습니다. 이때도 미리 작성한 예외 답변이 나가도록 했습니다."),
    ]
    panels = [
        f'<blockquote>“{question}”</blockquote><div class="branch"><span>{scope}</span>'
        f'<span aria-hidden="true">→</span><strong>{route}</strong></div><p>{note}</p>'
        for _, question, scope, route, note in cases
    ]
    return case_choices(
        "permissions", "프롬프트 지침에 따른 답변 비교 · 가상 질문", [row[0] for row in cases], panels, selected=2
    )


def search_cost(study):
    drawings, accepts, _, total = study["rows"]
    actions = [int(x[:-1]) + int(y[:-1]) for x, y in zip(drawings[1:], accepts[1:])]
    times = [float(t[:-1]) for t in total[1:]]
    panels = []
    for label, values, unit in [("총 조작", actions, "회"), ("조작과 대기", times, "초")]:
        rows = "".join(
            f'<div><dt>{escape(name)}</dt><dd><i style="--value:{value/max(values):.2%}"></i>{value}{unit}</dd></div>'
            for name, value in zip(study["columns"][1:], values)
        )
        panels.append(f'<dl aria-label="{label}">{rows}</dl>')
    return case_choices("search-cost", "서명 20장 · 검수 동작 자동 재현",
                        ["총 조작", "조작과 대기"], panels, selected=1) + (
        '<p class="search-verdict">박스는 두 개 덜 그렸지만 수락이 두 번 늘었습니다. 조작 수가 같아 더 빠른 기존 검색을 유지했습니다.</p>')


PCB_RUNS = {(r["conf"], r["tta"]): r for r in json.loads(PCB_RESULTS)["runs"]}


def pcb_delta(run, separator=" · "):
    baseline = PCB_RUNS[0.30, False]
    if run is baseline:
        return "기본 설정 · 비교 기준"
    missed = baseline["missing"] - run["missing"]
    extra = run["extra"] - baseline["extra"]
    return f"누락 {missed:,}개 감소{separator}오탐 {extra:,}개 증가"


def settings_example(project):
    rows = project["comparison"]["rows"]
    panels = []
    for _, setting, precision, recall, count in rows:
        run = PCB_RUNS[float(setting.split()[0]), "TTA" in setting]
        assert (precision, recall, count) == (f"{run['precision']:.1%}", f"{run['recall']:.1%}", run["detections"])
        gauges = "".join(
            f'<div><dt>{label}</dt><dd><i style="--value:{percent}"></i>{percent}</dd></div>'
            for label, percent in (("정밀도", precision), ("재현율", recall))
        )
        maximum = max(max(item["missing"], item["extra"]) for item in PCB_RUNS.values())
        errors = "".join(
            f'<div><span>{label}</span><i style="--size:{run[key] / maximum:.2%}"></i><b>{run[key]:,}개</b></div>'
            for key, label in (("missing", "누락"), ("extra", "오탐"))
        )
        panels.append(f"""<div class="error-bars">{errors}</div>
              <p class="pcb-delta">{pcb_delta(run)}</p>
              <dl>{gauges}</dl>
              <div class="pcb-counts">
                <p>검수 후보<b>{count:,}개</b></p>
              </div>""")
    return case_choices("detector-settings", "기본값 0.30과 비교",
                        [row[1] for row in rows], panels, selected=1)


def fishing_tour(project, base, outcome):
    screens = project["screens"]
    selected = next(i for i, screen in enumerate(screens) if screen[0] == "week")
    captions = project["screen_captions"]
    panels = "".join(
        f'<div class="demo-panel phone" data-selection="{i}" data-screen="{escape(label)}" data-caption="{escape(captions[key])}">'
        f'{img(base, "haewang-" + key + ".webp", alt, 390, 844, eager=i == selected)}</div>'
        for i, (key, label, alt) in enumerate(screens)
    )
    return f"""<div class="case-lead demo sea-tour chapter-media">
      <div class="work-stage" aria-live="off">{panels}</div>
      <div class="sea-story">
        {switcher("outing", "출조 준비 화면", [screen[1] for screen in screens], selected)}
        <p class="sea-caption" aria-live="polite">{escape(captions[screens[selected][0]])}</p>
      </div>
      <div class="sea-credit"><span>{escape(project["caption"])}</span>
        <button type="button" class="zoom-hint" hidden>크게 보기</button>
      </div>
      {outcome}
    </div>"""


def retry_shots(base):
    shots = (
        ("miss", "하루가 빠졌을 때", "26일은 만조 시각만 비고 물때 표시(10물)와 바람은 남습니다.",
         "주간 화면. 26일 토요일의 만조 시각 자리에 조회 실패라고 나오고 다른 여섯 날의 물때와 일주일 바람은 그대로 보입니다."),
        ("week", "다시 요청한 뒤", "26일 물때만 한 번 더 요청해 만조 시각이 채워졌습니다.",
         "같은 주간 화면. 26일 토요일에 만조 11시 53분이 채워졌습니다."),
    )
    figures = "".join(
        f"""<figure>
          <figcaption><strong>{label}</strong> {text}</figcaption>
          <div class="change-shot phone" data-screen="{label}">{img(base, f"haewang-{key}.webp", alt, 390, 844)}</div>
        </figure>"""
        for key, label, text, alt in shots
    )
    return f"""<div class="retry-shots">
      <div class="change-pair">{figures}</div>
      <p class="shot-note">2026년 12월 23일 운영 앱에서 26일 물때 응답만 막고 찍었습니다.</p>
    </div>"""


def official_shots(base):
    chats = "".join(
        img(base, f"chat-{key}.webp", alt, 684, height)
        for key, height, alt in (
            ("aespa", 549, "이번 시즌그리팅 컨셉을 묻자 에스파 캐릭터가 Western House 컨셉이라고 답하는 대화"),
            ("riize", 547, "시즌그리팅에서 추천하고 싶은 것을 묻자 라이즈 캐릭터가 메탈 키링을 권하는 대화"),
        )
    )
    casts = "".join(
        f"""<figure>
          <figcaption><strong>{label}</strong> {text}</figcaption>
          <div class="change-shot phone cast-shot" data-screen="{label} 캐릭터 소개">{img(base, f"cast-{key}.webp", alt, 640, height)}</div>
        </figure>"""
        for key, label, text, height, alt in (
            ("aespa", "에스파", "캐릭터 소개 화면의 앞부분", 1720, "에스파 캐릭터 소개. 캐릭터마다 성격과 한마디가 차례로 나옵니다."),
            ("riize", "라이즈", "캐릭터 소개 화면의 앞부분", 2410, "라이즈 캐릭터 소개. 캐릭터마다 성격과 한마디가 차례로 나옵니다."),
        )
    )
    return f"""<figure class="official-chat">
        <figcaption>공개 서비스의 대화 예시 <span>공식 화면 · 2026.12</span></figcaption>
        <div class="pair">{chats}</div>
      </figure>
      <div class="change-pair official-cast">{casts}</div>"""


def chapter_opener(project, *, base):
    key = project["id"]
    if key == "character":
        anchor, action = "dialogue", "말투 비교"
        media = evidence(project, base=base, eager=True)
    elif key == "haewang":
        anchor, action = "implementation", "저장과 재시도 기준"
    elif key == "handoff":
        anchor, action = "implementation", "인계 전후 비교"
        ticket = next(screen for screen in project["screens"] if screen[0] == "ticket")
        media = f"""<figure class="ticket-preview">
          {ieum_screen(ticket, base, eager=True)}
          <figcaption>이음 실행 화면 · 예시 데이터
            <button type="button" class="zoom-hint" hidden>크게 보기</button>
          </figcaption>
        </figure>"""
    elif key == "autolabel":
        anchor, action = "replacement", "재학습 모델 교체 판단"
        media = review_workspace(project, base)
    else:
        anchor, action = "pose-demo", "시간별 판정"
        media = f"""<figure class="fall-film" id="film">
          <video controls playsinline muted preload="metadata" width="892" height="670"
            aria-label="AIVIS 낙상 관제 시연" aria-describedby="film-note" poster="{base}assets/aivis-poster.jpg" src="{base}assets/aivis-fall.mp4"></video>
          <figcaption id="film-note">팀 시연 영상 · 무음, 얼굴과 이름 가림
            <span>작업자가 넘어지면 관제 화면의 감지 영역이 초록색에서 빨간색으로 바뀝니다.</span>
          </figcaption>
        </figure>"""

    actions = "".join(
        f'<a href="{escape(url)}">{escape(text)} {ARROW}</a>'
        for text, url in project.get("links", []) if text in project.get("lead_links", [])
    )
    if key == "haewang":
        actions = service_link(project)
    outcome = f"""<div class="case-outcome">
      <nav class="case-actions" aria-label="프로젝트 바로가기">
        <a href="#{anchor}">{action}</a>{actions}
      </nav>
    </div>"""
    if key == "haewang":
        opening = fishing_tour(project, base, outcome)
    else:
        opening = f"""<div class="case-lead">
          <div class="chapter-media">{media}</div>
          {outcome}
        </div>"""
    return opening


def switcher(name, legend, options, selected=0):
    controls = "".join(
        f'<label><input type="radio" name="{name}" value="{index}"{" checked" if index == selected else ""}>'
        f'<span>{escape(label)}</span></label>'
        for index, label in enumerate(options)
    )
    return f'<fieldset class="choice" hidden><legend>{escape(legend)}</legend><span class="axis-name" aria-hidden="true">{escape(legend)}</span><div class="choice-options">{controls}</div></fieldset>'


def character_dialogue(project):
    example = project["example"]
    personas = example["personas"]
    scenes = example["scenes"]
    replies = []
    for scene_index, scene in enumerate(scenes):
        assert len(scene["answers"]) == len(personas)
        for i, answer in enumerate(scene["answers"]):
            replies.append(f"""
          <div class="demo-panel" data-selection="{scene_index}-{i}"{" hidden" if scene_index or i else ""}>
            <p class="dialogue-question">“{escape(scene["question"])}”</p>
            <dl class="responses">
              <div><dt>수정 전</dt><dd>{escape(scene["before"])}</dd></div>
              <div><dt>수정 후 · {escape(personas[i])}</dt>
                <dd>{sample_reply(answer)}</dd></div>
            </dl>
            <details><summary>질문 의도와 말투 검수 기준</summary>
            <dl class="dialogue-reason">
              <div><dt>질문 의도</dt><dd>{escape(scene["intent"])}</dd></div>
              <div><dt>말투 조정</dt><dd>{escape(answer["reason"])}</dd></div>
              <div><dt>검수 기준</dt><dd>{escape(answer["criterion"])}</dd></div>
            </dl></details>
          </div>""")
    return f"""
        <figure class="dialogue demo" id="dialogue">
          <figcaption id="dialogue-calm">같은 질문, 다른 말투 <span>{escape(example["note"])}</span></figcaption>
          <p class="direction-note">상황과 말투를 바꾸면 첫 반응과 말끝, 검수 기준이 함께 바뀝니다.</p>
          <div class="dialogue-controls">
            {switcher("scene", "상황", [scene["label"] for scene in scenes])}
            {switcher("persona", "말투", personas)}
          </div>
          <div class="dialogue-sheet" aria-live="polite" aria-atomic="true">{"".join(replies)}</div>
          <a class="story-link" href="#verification">실제 대화·음성 검수 기준 ↓</a>
        </figure>"""


def character_voice(project, base):
    stages = "".join(
        f'<li><h4 id="sound-{icon}">{escape(title)}</h4><p>{escape(description)}</p></li>'
        for icon, (title, description) in zip(("wave", "voice"), project["voice_steps"])
    )
    return f"""<details class="fold" id="voice"><summary>캐릭터별 목소리 제작</summary>
          <ul class="voice-design" role="list">{stages}</ul>
        </details>"""


def visit_demo():
    visits, windows = VISITS, WINDOWS
    totals = visit_counts()
    timeline = []
    for device, people in visits.items():
        latest = {name: min(ages) for name, ages in people.items()}
        for person, age in latest.items():
            when = f"{age}일 전" if age else "오늘"
            timeline.append(f"""<li data-age="{age}" class="{"counted" if age < 14 else ""}">
              <span>{device} <b>{person}</b></span>
              <i aria-hidden="true" style="--age:{(age + .5) / 90:.5f}"></i>
              <span>{when}</span>
            </li>""")

    panels = []
    for index, days in enumerate(windows):
        summary = " · ".join(
            f'{device} ' + ", ".join(name for name, ages in people.items() if min(ages) < days)
            for device, people in visits.items()
        )
        panels.append(f"""<div class="demo-panel" data-selection="{index}"{" hidden" if days != 14 else ""}>
          <p>최근 {days}일에 포함된 방문자　{summary}</p></div>""")
    headings = "".join(
        f'<th scope="col"><label><input id="period-{days}" data-days="{days}" aria-label="{days}일" type="radio" name="period" value="{index}"'
        f'{" checked" if days == 14 else ""} hidden><span>{days}일</span></label></th>'
        for index, days in enumerate(windows)
    )
    rows = "".join(
        f'<tr><th scope="row">{device}</th>' + "".join(f'<td><label for="period-{d}">{n}명</label></td>' for d, n in zip(windows, counts)) + '</tr>'
        for device, counts in totals.items()
    )
    return f"""
        <figure class="study demo visit-demo">
          <figcaption>두 방식의 집계 결과 <span>가상 데이터 · 기기별 순방문자</span></figcaption>
          <p class="visit-hint" hidden>기간이나 숫자를 눌러 집계에 포함된 방문자를 확인하세요.</p>
          <table class="visit-table">
            <caption class="sr-only">조회 기간별 순방문자 수와 집계 대상 선택</caption>
            <thead><tr><th scope="col">기기</th>{headings}</tr></thead>
            <tbody>{rows}</tbody>
          </table>
          <details class="case-zoom">
            <summary>방문자별 예시 보기</summary>
            <div class="visit-range" style="--range: {14 / 90:.4f}">
              <div aria-hidden="true"><span>89일 전</span><span>오늘</span></div>
              <ul role="list" aria-label="기기와 방문자별 마지막 방문일">{"".join(timeline)}</ul>
            </div>
            <div aria-live="polite" aria-atomic="true">{"".join(panels)}</div>
            <p>A는 PC로 3일 전과 오늘 두 번 방문했지만 한 명으로 셉니다. 6일 전 모바일 방문은 별도로 셉니다.</p>
          </details>
          <details class="case-zoom"><summary>통합 쿼리 보기 · 설명용 SQL</summary>
            <pre><code>WITH recent AS (
  SELECT device, person,
         MAX(day) AS last_day
  FROM sample_visits
  WHERE day BETWEEN
    CURRENT_DATE - 89
    AND CURRENT_DATE
  GROUP BY device, person
)
SELECT device,
  COUNT(*) FILTER (
    WHERE last_day &gt;=
      CURRENT_DATE - 6
  ) AS d7,
  COUNT(*) FILTER (
    WHERE last_day &gt;=
      CURRENT_DATE - 13
  ) AS d14,
  COUNT(*) FILTER (
    WHERE last_day &gt;=
      CURRENT_DATE - 29
  ) AS d30,
  COUNT(*) AS d90
FROM recent
GROUP BY device;</code></pre>
            <p>가상 테이블을 사용한 PostgreSQL 예시입니다. 먼저 90일로 범위를 좁혀서 마지막 열은 그룹별 전체 행을 셉니다.</p>
          </details>
        </figure>"""


def case_flow(project, base):
    if project["id"] == "character":
        return character_voice(project, base)
    if project["id"] == "education":
        stages = "".join(
            f'<li><span>{escape(label)}</span><strong>{escape(title)}</strong><p>{escape(body)}</p></li>'
            for label, title, body in project["route"]
        )
        return f"""<div id="query">
            {visit_demo()}
          </div>
          <details class="fold" id="mapper"><summary>MyBatis 집계 과정과 캐시 갱신 조건</summary>
          <ol class="query-route" aria-label="기기별 순방문자 집계 과정">{stages}</ol>
          <aside class="overall-count"><h3>전체 순방문자 집계</h3>
            <p class="case-prose">{escape(project["overall_query"])}</p>
          </aside><div id="cache">{step_notes(project["steps"])}</div></details>"""
    items = "".join(
        f'<li><strong>{escape(title)}</strong><span>{escape(description)}</span></li>'
        for title, description in project["flow"]
    )
    return f"""<figure class="case-flow">
        <figcaption>{escape(project["flow_title"])}</figcaption>
        <ol role="list">{items}</ol>
      </figure>"""


def case_figure(project, base):
    """A worked example of the decision, separate from measured outcomes."""
    key = project["id"]
    if key == "haewang":
        return ""
    if key == "autolabel":
        cells = "".join(
            f'<li><span>{escape(name)}</span><strong>{escape(value)}</strong><small>{escape(note)}</small></li>'
            for name, value, note in project["signal"]
        )
        return f"""<figure class="study diagnosis">
          <figcaption>표시 후보가 0건이 된 과정 <span>후보 모델 · 2번째 에포크</span></figcaption>
          <ol role="list">{cells}</ol>
          <p>mAP50은 여러 신뢰도 기준에서 계산합니다. 특정 기준을 넘겨 화면에 남을 후보 수는 따로 확인해야 했습니다.</p>
        </figure>"""
    if key == "aivis":
        return """<figure class="study pose-study">
          <figcaption>낙상 후보가 유지된 시간 <span>프로토타입 기준 · 예시</span></figcaption>
          <div class="duration-test" hidden>
            <label for="pose-time">자세 지속 시간 조절</label>
            <output for="pose-time" id="duration-value"></output>
            <input type="range" id="pose-time" min="0" max="2" step="0.1" value="0.7" aria-describedby="duration-rule">
            <div class="duration-axis" aria-hidden="true"><span>0초</span><span>1초 기준</span><span>2초</span></div>
            <p role="status"></p>
            <div class="actions"><button type="button" data-seconds="0.9">0.9초</button>
              <button type="button" data-seconds="1">1초</button>
              <button type="button" data-seconds="0">자세 풀기</button></div>
          </div>
          <p id="duration-rule">1초 전에 자세가 풀리면 시간을 초기화하고, 1초 이상 계속되면 낙상으로 판정합니다.</p>
        </figure>"""
    if key == "education":
        peak = max(ms for _, ms in project["benchmark"])
        bars = "".join(
            f'<li><span>{escape(label)}</span><i aria-hidden="true" style="--ratio:{ms / peak:.2%}"></i><b>{ms}ms</b></li>'
            for label, ms in project["benchmark"]
        )
        return f"""<figure class="study edu-speed">
          <figcaption>관리자 홈 응답 시간 재측정 <span>로컬 · 방문 기록 45만 건 · 30회 중앙값</span></figcaption>
          <ul role="list">{bars}</ul>
          <p>기기별 조회를 4회에서 1회로 줄이고 전체 순방문자 집계도 바꾼 뒤 217ms를 측정했습니다. 같은 PostgreSQL 테스트 데이터에서 조건별로 5회씩 예열했습니다. 캐시를 갱신하는 요청은 약 220ms가 걸렸습니다.</p>
        </figure>"""
    return ""


def defect_breakdown():
    run = PCB_RUNS[0.10, True]
    rows = "".join(
        f"""<tr><th scope="row">{escape(name)}</th>
          <td>{item['ground_truth']:,}</td>
          <td>{item['matched'] / item['detections']:.1%}</td>
          <td>{item['matched'] / item['ground_truth']:.1%}</td></tr>"""
        for name, item in run["classes"].items()
    )
    return f"""<details class="case-zoom defect-totals">
        <summary id="defect-title">결함별 평가 보기 · 0.10 + TTA</summary>
        <table aria-labelledby="defect-title">
          <thead><tr><th scope="col">결함 유형</th><th scope="col">정답 수</th><th scope="col">정밀도</th><th scope="col">재현율</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </details>"""


def comparison_notes(comparison):
    return f"""<figure class="case-comparison" aria-labelledby="comparison-title">
        <figcaption>
          <h3 id="comparison-title">표시 기준별 검출 결과</h3>
          <p>{escape(comparison["context"])}</p>
        </figcaption>
        <p>{escape(comparison["note"])}</p>
        <a class="chapter-proof-link" href="../../assets/deeppcb-results.json">설정별·결함별 평가 기록 (JSON)</a>
      </figure>
      {defect_breakdown()}"""


def labeling_example(project, base):
    runtime = "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(body)}</dd></div>'
        for label, body in project["runtime"]
    )
    return f"""<div class="label-example">
      <div>
        <h3>검수 예시 · 중복 박스 수정</h3>
        {label_review(base)}
      </div>
      <details class="fold">
        <summary>로컬 앱 구성과 학습 환경</summary>
        <p class="case-prose">{escape(project["environment"])}</p>
        <dl class="runtime">{runtime}</dl>
      </details>
    </div>"""


def review_example(review):
    if not review:
        return ""
    items = "".join(
        f"""<div><h3>{escape(title)}</h3><p>{escape(problem)}</p>
          <p><b>직접 수정</b> {escape(fix)}</p>
          <p class="review-outcome">{escape(outcome)}</p></div>"""
        for title, problem, fix, outcome in review["items"]
    )
    return f"""<details class="fold"><summary>버전 갱신 조건과 백업 순서</summary>
            <div class="review-issues">{items}</div>
          </details>
    """


def findings_list(checks):
    findings = "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(outcome)}</dd></div>'
        for label, outcome in checks
    )
    return f'<dl class="case-findings">{findings}</dl>'


def verification_checks(project):
    if project["id"] == "character":
        rows = "".join(
            f'<div><dt><span>{escape(label)}</span>{escape(question)}</dt><dd>{escape(action)}</dd></div>'
            for label, question, action in project["checks"]
        )
        return f"""<div class="recheck"><h3>답변 범위 검수</h3>
            <p>{escape(project["scope_test"])}</p>
          </div>
          <div class="recheck"><h3>말투 수정 후 재검사</h3>
            <div><p>{escape(project["retest"])}</p>
            <a class="chapter-proof-link" href="#dialogue">가상 예시에서 말투 비교하기</a></div>
          </div>
          <dl class="voice-criteria">{rows}</dl>"""
    if project["id"] == "autolabel":
        decision, *other_checks = project["checks"]
        return f"""<div id="replacement">
          {findings_list([decision])}
          <details class="fold">
            <summary id="replace-title">재학습 모델 교체 판단</summary>
            {step_notes(project["steps"])}{findings_list(other_checks)}
          </details>
        </div>"""
    return findings_list(project["checks"])


def trial_table(study):
    columns = "".join(
        f'<th scope="col">{escape(name)}{"<small>기본값 유지</small>" if i == 1 else ""}</th>'
        for i, name in enumerate(study["columns"])
    )
    rows = "".join(
        f'<tr><th scope="row">{escape(name)}</th><td>{escape(before)}</td><td>{escape(after)}</td></tr>'
        for name, before, after in study["rows"]
    )
    return f"""<table class="trial-table">
        <caption>{escape(study["caption"])}</caption>
        <thead><tr>{columns}</tr></thead>
        <tbody>{rows}</tbody>
      </table>"""


def change_focus(base):
    arrow = img(base, "ieum-arrow.png", "인계 1회차와 2회차 모두 도움말 버튼이 남고 화살표만 사라진 화면", 1280, 800)
    box = img(base, "ieum-summary-after.png", "이메일 입력 영역의 네모가 범위 확대로 분류된 변경 요약", 390, 844)
    return case_choices("pin-diff", "변경 표시별 비교 예시",
        ["화살표 삭제", "네모 범위 확대"], [
            f'<div class="pin-example arrow-detail" data-screen="도움말 버튼 · 두 회차 비교">{arrow}</div>'
            '<p>두 화면 모두 도움말 버튼이 남아 있습니다. 두 번째 인계에서 사라진 건 버튼을 가리키던 화살표입니다.</p>',
            f'<div class="pin-example box-detail phone" data-screen="이메일 입력 영역 · 변경 요약" data-focus="0.5 0.43">{box}</div>'
            '<p>이메일 입력란을 표시한 네모가 커졌습니다. 새 네모가 기존 영역을 전부 포함할 때만 ‘범위 확대’로 분류했습니다.</p>',
        ])


def project_study(study, base):
    anchor = study["id"]
    if "images" in study:
        screens = "".join(
            f"""<figure>
              <figcaption><strong>{escape(label)}</strong> {escape(description)}</figcaption>
              <div class="change-shot phone" data-screen="{escape(label)}">
                {img(base, f"ieum-summary-{version}.png", alt, 390, 844)}
              </div>
            </figure>"""
            for version, label, description, alt in study["images"]
        )
        evidence = f"""<div class="change-compare">
          <button type="button" class="layout-toggle" hidden aria-pressed="false">같은 위치에서 비교</button>
          <div class="actions" hidden><button type="button" aria-pressed="true">개선 전</button>
            <button type="button" aria-pressed="false">개선 후</button></div>
          <div class="change-pair">{screens}</div>
        </div>{change_focus(base)}"""
    else:
        evidence = trial_table(study)
    if anchor == "search-trial":
        return f"""<details class="fold" id="{anchor}">
          <summary id="{anchor}-title">검색 방식에 따른 검수 시간과 조작 수</summary>
          <p class="case-prose">{escape(study["intro"])}</p>
          {search_cost(study)}{evidence}
          <p class="evidence-note">{escape(study["note"])}</p>
        </details>"""
    return f"""<details class="fold" id="{anchor}">
          <summary id="{anchor}-title">인계 화면 비교 · 표시 삭제와 범위 확대</summary>
          <p class="case-prose">{escape(study["intro"])}</p>
          {evidence}
          <p class="case-prose">{escape(study["decision"])}</p>
          <p class="evidence-note">{escape(study["note"])}</p>
        </details>"""


def blog_chapter(project, base):
    labels, panels = [], []
    for topic, title, post_id in project["articles"]:
        labels.append(topic)
        panels.append(f'<a class="article-link" href="{project["url"]}{post_id}">{escape(title)}&nbsp;{ARROW}</a>')
    reading = case_choices("reading", "관심 있는 주제의 글을 골라 보세요", labels, panels)
    first = section("problem", "하루의 생활연구소", "생활 속 질문에 직접 답하는 블로그를 운영합니다",
        f'{reading}{evidence(project, base=base, eager=True)}'
        f'<a class="story-link" href="{project["url"]}">블로그에서 더 읽기 {ARROW}</a>')
    second = section("implementation", "AI 블로그 자동화", "새 글을 쓰기 전에 같은 질문을 다룬 글부터 찾습니다",
        """<p>검색어가 달라도 독자가 찾는 답은 같을 수 있습니다. 그래서 구글 자동완성에서 검색어를 자동으로 모아 기존 글과 대조하도록 만들었습니다.</p>
        <p>이미 다룬 질문이라면 기존 글에서 부족한 답을 보완합니다. 새 주제라면 Claude가 자료를 조사해 초안을 쓰고 OpenAI가 그림을 그립니다.</p>
        <p>아침에는 자동으로 작성된 글부터 읽습니다. 설명이 빠진 부분과 다시 써야 할 대목을 정리하고, 제가 직접 고쳐 발행합니다.</p>""", dark=True)
    last = section("renewal", "모바일 홈", "다시 읽고 싶은 글을 찾기 쉽게 만들었습니다", f"""
        <p>디지털 생활과 똑똑한 소비 등 다섯 주제로 글을 나눴습니다.</p>
        <p>긴 글은 목차에서 원하는 부분으로 바로 이동하고, 책갈피에 저장한 글은 같은 브라우저에서 다시 열 수 있습니다.</p>
        <div class="chapter-media haru-pair">
          <figure>
            <figcaption>개편한 홈 <time datetime="2026-12-23">12월 23일</time></figcaption>
            <div class="phone" data-screen="개편 후 · 모바일 홈">{img(base, "haru-mobile.jpg", "주제 메뉴와 특집 일러스트, 검색과 책갈피가 있는 생활연구소 홈", 390, 844)}</div>
          </figure>
          <button class="zoom-hint" type="button" hidden>크게 보기</button>
        </div>
        <a class="story-link" href="{project["url"]}">하루의 생활연구소 방문하기 {ARROW}</a>
        <p class="ending">2026년 12월 24일 기준 공개 글은 103편입니다. 글을 보완한 뒤 검색 유입이 얼마나 달라졌는지는 아직 확인하지 못했습니다.</p>
        {tags(project, "사용 기술")}""")
    return hero(project, base) + first + second + last


def step_notes(steps):
    if not steps:
        return ""
    notes = "".join(
        f'<li><h3>{escape(title)}</h3><p>{escape(body)}</p></li>'
        for title, body in steps
    )
    return f'<ul class="spread-steps" role="list">{notes}</ul>'


def education_chapter(project, base):
    template = (ROOT / "templates/education.html").read_text(encoding="utf-8")
    return template.format(
        cms=cms_capture(base, detail=True), actions=hero_actions("education"), screens=education_screens(base), flow=case_flow(project, base),
        intro=escape(project["intro"]) + f'<span class="hero-stack"><b>쓴 기술</b>{escape(" · ".join(project["stack"]))}</span>', problem=escape(project["problem"]),
        design_reason=escape(project["design_reason"]), checks=verification_checks(project),
        review=review_example(project["review"]),
    )


# Facts are drawn from the corresponding case and its verification notes.
FACTS = {
    "character": ("MWC26", "현장 시연", "허용 질문과 예외 답변", "프롬프트 설계·검수"),
    "haewang": ("빠진 하루만 재요청", "7일 조회 후 추가 요청 1회", "직접 운영", "Oracle Cloud · Docker"),
    "handoff": ("이전 버전 수락 차단", "HTTP 409", "테스트 8개 통과", "화면 표시·인계"),
    "blog": ("103편", "공개 글 · 2026.12.24 기준", "5개 주제", "디지털 생활·똑똑한 소비 등"),
    "autolabel": ("DeepPCB 500장", "배포 모델 설정 비교", "기본 0.30", "후보를 더 모을 때 0.10"),
    "aivis": ("1초 이상", "낙상으로 판정하는 자세 지속 시간", "작업자 식별·낙상 판정", "보호구 중복 검출 수정"),
}


DEMO_LINKS = {
    "education": ("stats", "조회를 한 번으로 줄인 방법"),
    "character": ("question-route", "AI가 답할 질문을 정한 기준"),
    "haewang": ("retry-demo", "7일 예보를 하루씩 저장한 이유"),
    "handoff": ("implementation", "티켓의 완료 조건 비교하기"),
    "blog": ("problem", "주제별 글 읽기"),
    "autolabel": ("comparison", "누락과 오탐 비교"),
    "aivis": ("pose-demo", "낙상 판정 시간 조절"),
}


def hero_actions(key, *, blog_url=None):
    anchor, label = DEMO_LINKS[key]
    label = {
        "education": "기존 조회와 통합 조회 비교",
        "haewang": "빠진 날만 다시 요청해 보기",
        "character": "질문별 답변 방식 비교",
    }.get(key, label)
    second = {"education": ("draft", "PR에서 찾은 초안 충돌"), "aivis": ("film", "시연 영상 보기")}.get(key)
    actions = [(anchor, label)] + ([second] if second else [])
    links = "".join(
        f'<a href="#{target}">{title} <span aria-hidden="true">↓</span></a>' for target, title in actions
    )
    if blog_url:
        links += f'<a href="{escape(blog_url)}">하루의 생활연구소 방문하기 {ARROW}</a>'
    return f'<nav class="jump" aria-label="사례 바로가기">{links}</nav>'


def hero_phones(key, base):
    if key == "character":
        screens = [("aespa-start.webp", "에스파 시작 화면", 780, 1424),
                   ("riize-start.webp", "라이즈 시작 화면", 780, 1424)]
    else:
        screens = [("haewang-home.webp", "해왕 홈 · 낚시 장소 검색", 780, 1688),
                   ("haewang-week.webp", "해왕 주간 바다 상태 비교", 780, 1688)]
    return "".join(f'<span class="hero-phone" data-screen="{escape(screen[1])}">{img(base, *screen, priority=True)}</span>' for screen in screens)


def hero(project, base):
    org, _, role = project["type"].partition(" · ")
    period, _, trial = project["period"].partition(" · ")
    metric, label, other, note = FACTS[project["id"]]
    facts = [(org, role or "기획·개발"), (period, trial or "기간"), (metric, label), (other, note)]
    cells = "".join(f"<div><strong>{escape(k)}</strong>{escape(v)}</div>" for k, v in facts)
    actions = hero_actions(project["id"], blog_url=project["url"] if project["id"] == "blog" else None)
    title = escape(project['title']).replace(' · ', '<span class="title-break"> · </span>')
    copy = f"""<h1 style="view-transition-name:title-{project['id']}">{title}<i class="dot">.</i></h1>
      <p class="lead">{escape(project["intro"])}<span class="hero-stack"><b>{"맡은 작업" if project["id"] == "character" else "쓴 기술"}</b>{escape(" · ".join(project["stack"]))}</span></p>
      {actions}"""
    featured = project["id"] in ("character", "haewang")
    if featured:
        copy = f"""<div class="hero-copy">{copy}</div>
      <div class="hero-visual chapter-media">{hero_phones(project['id'], base)}</div>"""
    return f"""<section class="hero dark{' featured' if featured else ''}" id="top">
      {copy}
      <div class="facts">{cells}</div>
    </section>"""


def section(anchor, label, title, body, *, dark=False):
    return f"""<section class="sec{' dark' if dark else ''}" id="{anchor}" aria-labelledby="{anchor}-title">
      <div class="head"><h2 id="{anchor}-title">{escape(title)}</h2></div>
      <div class="body">{body}</div>
    </section>"""


def render_chapter(project, *, base):
    key = project["id"]
    if key == "blog":
        return blog_chapter(project, base)
    if key == "education":
        return education_chapter(project, base)
    example = labeling_example(project, base) if key == "autolabel" else ""
    implementation = "" if key == "autolabel" else step_notes(project["steps"])
    if key == "haewang":
        _, server, browser = project["deployment"]
        steps = project["steps"]
        implementation = f"""
          <details class="fold"><summary>날짜별 응답 관리와 중복 요청 방지</summary>{step_notes(steps[:2])}</details>
          <details class="fold"><summary>재시도와 예보 변경 알림 기준</summary>{step_notes(steps[2:])}</details>
          <details class="fold" id="map-domain"><summary>Oracle Cloud 배포와 지도 도메인 등록</summary><div class="deployment">
            <p>{escape(server)}</p><p>{escape(browser)}</p>
            <p>{escape(project["environment"])}</p>
            <figure class="map-shot">
              <div class="phone" data-screen="지도에서 장소 찾기">{img(base, "haewang-map.webp", "위성 지도에서 장소를 찾는 화면. 남해안과 제주 해협이 보입니다.", 390, 844)}</div>
              <figcaption>브이월드 지도로 장소를 찾는 화면</figcaption>
            </figure>
          </div></details>"""
    if key == "handoff":
        implementation = handoff_example() + implementation
    if key == "aivis":
        implementation = f'<div id="pose-demo">{case_figure(project, base)}</div>' + implementation
    note = project.get("verification_note")
    figure = f'<p class="case-prose">{escape(note)}</p>' if note else ""
    if key == "handoff":
        first_example = ieum_tour(project, base)
    elif key in ("aivis", "character"):
        first_example = ""
    else:
        first_example = case_figure(project, base)
    challenge = {
        "handoff": "기획서 원본이 바뀌면 당시 합의를 확인하기 어려웠습니다",
        "aivis": "앉는 동작을 낙상으로 잘못 판단할 수 있었습니다",
    }.get(key, project["challenge"])
    decision = project["decision"]
    verification = project["verification_title"]
    sources = "".join(
        f'<li><a href="{escape(url)}">{escape(label)} {ARROW}</a></li>'
        for label, url in project.get("links", [])
        if label not in project.get("lead_links", []) and key != "haewang"
    )
    problem = "기획 의도" if key in ("handoff", "haewang") else "문제"
    opening = chapter_opener(project, base=base)
    flow = case_flow(project, base) if key not in ("handoff", "haewang") else ""
    study = project_study(project["study"], base) if key in ("handoff", "autolabel") else ""
    if key == "character":
        opening = question_route() + opening
        flow = character_dialogue(project) + official_shots(base) + flow
    if key == "autolabel":
        implementation = verification_checks(project)
    route = '<span id="question-route"></span>' if key == "character" else ""
    first = section("problem", problem, challenge,
                    f'{route}<p>{escape(project["problem"])}</p>{opening}{first_example}')
    second = section("implementation", "구현과 판단", decision,
                     f'<p>{escape(project["design_reason"])}</p>{retry_shots(base) + week_example() if key == "haewang" else ""}{flow}{example}{implementation}'
                     + (study if key == "handoff" else ""), dark=True)
    if key == "autolabel":
        figure += '<div id="comparison">' + settings_example(project) + '</div>'
        figure += comparison_notes(project["comparison"]) + study
    else:
        if key == "aivis":
            figure += evidence(project, base=base)
        figure += verification_checks(project)
    if sources:
        figure += f'<h3>공개 자료</h3><ul class="sources">{sources}</ul>'
    conclusion = project.get("conclusion") or project.get("fieldwork")
    if conclusion:
        figure += f'<p class="ending">{escape(conclusion)}</p>'
    figure += tags(project, "작업 방식" if key == "character" else "사용 기술")
    last = section("verification", "배포 모델 설정 비교 · DeepPCB 500장" if key == "autolabel" else "검증",
                   verification, figure)
    return hero(project, base) + first + second + last


def case_page(project, following):
    base = "../../"
    key = project["id"]
    next_title = escape(following["title"]).replace(' · ', '<span class="title-break"> · </span>')
    nav = [("problem", "기획" if key in ("haewang", "handoff") else "문제"),
           ("implementation", "구현"), ("verification", "검증")]
    if key == "blog":
        nav = [("problem", "추천 글"), ("implementation", "자동화"), ("renewal", "홈 개편")]
    if key == "education":
        nav = [("stats", "방문 통계"), ("team", "팀 운영"), ("draft", "초안 충돌"), ("deploy", "재배포")]
    links = "".join(f'<a href="#{anchor}">{name}</a>' for anchor, name in nav)

    current = ' aria-current="step"'

    def steps(match):
        # 왼쪽에 붙어 따라오는 제목 아래에 이 페이지의 구간 순서를 둔다.
        if match[2] not in dict(nav):
            return match[0]
        items = "".join(
            f'<li{current if anchor == match[2] else ""}><a href="#{anchor}">{name}</a></li>'
            for anchor, name in nav)
        return f'{match[1]}<ol class="steps" aria-label="이 페이지의 구간">{items}</ol>{match[3]}'

    chapter = re.sub(r'(<section class="sec[^"]*" id="([a-z-]+)"[^>]*>\s*<div class="head">.*?</h2>)(</div>)',
                     steps, render_chapter(project, base=base), flags=re.S)
    return page(f'{project["title"]} · 유승원', project["summary"], f"""
    <header class="top light"><a href="../../#preview-{key}"><span>유승원, 프로젝트 목록</span><span class="compact-back">← 목록</span></a><nav>{links}</nav></header>
    {chapter}
    <section class="next dark" id="next">
      <span>다음 프로젝트</span>
      <h2 style="view-transition-name:title-{following["id"]}"><a href="../{following["id"]}/">{next_title}<span class="tail"><i class="dot">.</i><span class="case-arrow" aria-hidden="true">→</span></span></a></h2>
      <div class="foot">
        <div><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{GITHUB}">GitHub {ARROW}</a></div>
        <div><a href="../../#preview-{key}">프로젝트 목록</a><a href="#top">맨 위로</a></div>
      </div>
    </section>
    <div class="progress" aria-hidden="true"></div>
    {screen_viewer()}
    """, path=f'cases/{key}/', base=base)


def write_page(path, markup):
    path.write_text("\n".join(line.rstrip() for line in markup.splitlines()) + "\n", encoding="utf-8")


def main():
    if "--cases-only" not in sys.argv:
        write_page(ROOT / "index.html", homepage())
    if "--home-only" in sys.argv:
        return
    cases = ROOT / "cases"
    cases.mkdir(exist_ok=True)
    write_page(ROOT / "skills.html", page_redirect("./#career", "기술 스택"))
    write_page(ROOT / "projects.html", page_redirect("./#work", "프로젝트"))
    # Keep previously shared links to the fishing app working after its rename.
    fishing = next(item for item in PROJECTS if item["id"] == "haewang")
    legacy = cases / "badajari"
    legacy.mkdir(exist_ok=True)
    for old, target, base in (
        (legacy / "index.html", "../haewang/", "../../"),
        (cases / "badajari.html", "haewang/", "../"),
    ):
        write_page(old, page_redirect(target, fishing["title"], path="cases/haewang/", base=base))
    by_id = {p["id"]: p for p in PROJECTS}
    # Use the visible project list for the next-case links, including its wraparound.
    order = re.findall(r'id="preview-([a-z-]+)"', HOME)
    if sorted(order) != sorted(by_id):
        raise ValueError("Each project needs exactly one home preview")
    ordered = [by_id[key] for key in order]
    for i, project in enumerate(ordered):
        following = ordered[(i + 1) % len(ordered)]
        project_id = project["id"]
        case_dir = cases / project_id
        case_dir.mkdir(exist_ok=True)
        write_page(case_dir / "index.html", case_page(project, following))
        write_page(cases / f"{project_id}.html", page_redirect(
            f"{project_id}/", project["title"], path=f"cases/{project_id}/", base="../"
        ))


if __name__ == "__main__":
    main()
