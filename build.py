from hashlib import sha256
from html import escape
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
WORK_IDS = {"education", "character"}
# Use the first recorded work month. A later evaluation does not reset the date.
PROJECTS.sort(key=lambda item: item["period"][:7], reverse=True)
ROLE = "소프트웨어 개발자"
GITHUB = "https://github.com/Seung-Won-Yu"
SITE_URL = "https://seung-won-yu.github.io/portfolio/"
EMAIL = "a98857283@gmail.com"
SHELL_VERSION = sha256((ROOT / "shell.css").read_bytes()).hexdigest()[:10]
STYLE_VERSION = sha256((ROOT / "styles.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((ROOT / "portfolio.js").read_bytes()).hexdigest()[:10]
VIEWER_CSS = sha256((ROOT / "viewer.css").read_bytes()).hexdigest()[:10]
VIEWER_JS = sha256((ROOT / "viewer.js").read_bytes()).hexdigest()[:10]
PCB_RESULTS = (ROOT / "assets/deeppcb-results.json").read_bytes()
PAGE_VERSION = sha256(
    Path(__file__).read_bytes()
    + (ROOT / "projects.json").read_bytes()
    + PCB_RESULTS
    + f"{SHELL_VERSION}:{STYLE_VERSION}:{SCRIPT_VERSION}:{VIEWER_CSS}:{VIEWER_JS}".encode()
).hexdigest()[:10]
ARROW = '<span class="arrow" aria-hidden="true">↗</span>'


def overview_href(section, *, base=""):
    return f"{base}#{section}"


def viewer_assets(base=""):
    return f"""<link rel="stylesheet" href="{base}viewer.css?v={VIEWER_CSS}">
  <script src="{base}viewer.js?v={VIEWER_JS}" defer></script>"""


def masthead(base=""):
    menu = "".join(
        f'<a href="{base}#{key}">{label}</a>'
        for key, label in (("profile", "소개·연락"), ("projects", "프로젝트"), ("career", "커리어"), ("skills", "기술"))
    )
    return f"""<header class="site-header">
    <div class="mast-row">
      <a href="{base}#cover" aria-label="유승원 포트폴리오 홈"><strong>SW</strong></a>
      <nav aria-label="주 메뉴">{menu}</nav>
    </div>
  </header>"""


def closing(*, detail=False):
    return f"""<footer class="closing night" id="contact">
    <a class="email" href="mailto:{EMAIL}">{EMAIL} {ARROW}</a>
    <a href="{GITHUB}">GitHub {ARROW}</a>
    <a class="top" href="{'#main' if detail else '#cover'}">맨 위로 {INTERNAL}</a>
  </footer>"""


def page(title, description, content, *, path, base):
    body_class = f"detail-page case-{Path(path).name}"
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#fcfbf8">
  <meta name="description" content="{escape(description)}">
  <title>{escape(title)}</title>
  <link rel="canonical" href="{SITE_URL}{path}">
  <link rel="icon" href="{base}assets/icon.png" type="image/png">
  <link rel="preload" href="{base}assets/fonts/WantedSansVariable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{base}styles.css?v={STYLE_VERSION}">
  <link rel="stylesheet" href="{base}shell.css?v={SHELL_VERSION}">
  {viewer_assets(base) if "screen-viewer" in content else ""}
  <script src="{base}portfolio.js?v={SCRIPT_VERSION}" defer></script>
</head>
<body class="{body_class}" data-page-version="{PAGE_VERSION}">
  <a class="skip" href="#main">본문으로 이동</a>
  {masthead(base)}
  <main id="main">{content}</main>
  {closing(detail=True)}
</body>
</html>
"""


def tags(project, label):
    # Only link tools whose implementation is described in this case.
    destinations = {
        "education": {"Java 17": "review", "Spring Framework": "cache", "MyBatis": "mapper", "PostgreSQL": "query"},
        "blog": {"Search Console": "problem", "Playwright": "verification", "GitHub Actions": "implementation", "JavaScript": "renewal"},
        "character": {"페르소나 설계": "implementation", "예시 문답 작성": "dialogue",
                      "ElevenLabs 음성 합성": "voice", "응답 회귀 검수": "verification"},
    }.get(project["id"], {})
    items = []
    for name in project["stack"]:
        content = escape(name)
        if name in destinations:
            content = f'<a href="#{destinations[name]}">{content}</a>'
        items.append(f"<li>{content}</li>")
    return f'<ul class="tags" aria-label="{label}">{"".join(items)}</ul>'


def img(base, filename, alt, width, height, *, eager=False):
    return (
        f'<img src="{base}assets/{filename}" alt="{escape(alt)}" '
        f'width="{width}" height="{height}" loading="{"eager" if eager else "lazy"}" decoding="async">'
    )


def education_screens(preview=False):
    """Anonymous illustrations. Never embed live site content or operational data."""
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
    admin = """<div class="edu-screen edu-admin" aria-hidden="true">
      <div class="edu-bar"><b>Campus CMS</b><span>운영 현황　　 게시물　　 계정 관리</span></div>
      <div class="edu-dash">
        <div class="edu-tasks"><b>확인할 일</b><span>임시저장</span><span>미게시 글</span><span>반영 대기</span></div>
        <div class="edu-graph"><b>방문자 수 추이</b><small>최근 7일</small>
          <div class="edu-legend"><span>PC</span><span>모바일</span><small>예시 데이터</small></div>
          <svg viewBox="0 0 220 90" preserveAspectRatio="none" fill="none">
            <path d="M2 14h216M2 48h216M2 82h216" stroke="#dde6fa"/>
            <path d="M3 70 39 45 75 54 110 20 146 31 181 12 216 24V82H3Z" fill="#edf3ff"/>
            <path d="M3 70 39 45 75 54 110 20 146 31 181 12 216 24" stroke="#265df3" stroke-width="3"/>
            <path d="M3 75 39 62 75 65 110 49 146 56 181 39 216 48" stroke="#6399cd" stroke-dasharray="5 3" stroke-width="2"/>
            <g stroke="#265df3" stroke-width="2" fill="white">
              <circle cx="3" cy="70" r="3"/><circle cx="39" cy="45" r="3"/><circle cx="75" cy="54" r="3"/>
              <circle cx="110" cy="20" r="3"/><circle cx="146" cy="31" r="3"/><circle cx="181" cy="12" r="3"/>
              <circle cx="216" cy="24" r="3" fill="#265df3"/>
            </g>
          </svg>
          <div class="edu-days"><span>6일 전</span><span>3일 전</span><span>오늘</span></div>
        </div>
      </div>
    </div>"""
    if preview:
        return admin, visitor
    return f"""<fieldset class="review-switch edu-switch" aria-label="교육기관 서비스 화면">
      <input type="radio" name="screen" id="cms" checked>
      <label for="cms">운영자 CMS</label>
      <input type="radio" name="screen" id="visitor">
      <label for="visitor">방문자 웹사이트</label>
      <figure class="cms-view">{admin}
        <figcaption>운영자는 미게시 글과 반영을 기다리는 페이지를 확인하고, 해당 편집 화면으로 이동합니다.</figcaption>
      </figure>
      <figure class="visitor-view">{visitor}
        <figcaption>지원자는 수료생 인터뷰와 프로젝트를 연이어 읽고, 뒤로 가기 한 번으로 목록에 돌아갑니다.</figcaption>
      </figure>
      <p>공개 준비 중인 두 화면을 가상 데이터로 재구성했습니다.</p>
    </fieldset>"""


def sea_screens(screens, base, *, eager=False):
    shots = "".join(
        f'<div data-screen="{escape(label)}">{img(base, "haewang-" + key + ".png", alt, 390, 844, eager=eager)}</div>'
        for key, label, alt in screens
    )
    return f'<div class="sea-pair">{shots}</div>'


def evidence(project, *, base, eager=False, preview=False):
    name = project["id"]
    screen = ""
    zoom = ""
    if name == "education":
        return education_screens()
    elif name == "character":
        screens = []
        for filename, label in (("aespa-start.webp", "에스파"), ("riize-start.webp", "라이즈")):
            shot = img(base, filename, f"{label} 캐릭터 대화 공식 시작 화면", 780, 1424, eager=eager)
            caption = "" if preview else f"<span>{label}</span>"
            screens.append(f'<div class="character-shot" data-screen="{label} 화면">{shot}{caption}</div>')
        media = '<div class="paired">' + "".join(screens) + "</div>"
    else:
        images = {
            "autolabel": ("autolabel-review.webp", "AutoLabel 공개 데모의 검수 목록과 PCB 결함 후보 표시", 2120, 1382),
            "blog": ("haru-home.jpg", "하루의 생활연구소 홈의 와이파이 특집과 주제별 추천 글", 1280, 860),
            "aivis": ("aivis-demo.webp", "AIVIS 팀 발표의 안전 점수, 주간 통계와 위험 이벤트 대시보드", 804, 486),
        }
        filename, alt, width, height = images[name]
        media = img(base, filename, alt, width, height, eager=eager)
        if not preview:
            screen = f' data-screen="{escape(project["nav_title"])}"'
            zoom = f'<a class="evidence-zoom" href="{base}assets/{filename}">이미지 크게 보기 {ARROW}</a>'
    if preview:
        return f'<div class="review-screen" data-screen="검수 화면">{media}</div>' if name == "autolabel" else media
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


FEATURED = ("education", "character", "haewang")
INTERNAL = '<span aria-hidden="true">→</span>'
# Set this to a public, site-relative path when the file is available.
RESUME_URL = None


def cover():
    return f"""
    <section id="cover" class="scene night" aria-labelledby="name">
      <div class="cover-copy">
        <a class="role" href="#profile"><strong>유승원</strong> {ROLE} {INTERNAL}</a>
        <h1 id="name" lang="en">Portfolio</h1>
        <p class="intro">직접 겪은 불편에서 시작해<br>서비스를 기획하고, 만들고, 운영합니다.</p>
      </div>
      <nav class="cover-foot" aria-label="프로젝트 체험 바로가기">
        <a href="#preview-education"><small>교육기관 CMS</small><strong>조회 4회를 1회로</strong> {INTERNAL}</a>
        <a href="#preview-character"><small>에스파·라이즈</small><strong>AI는 어디까지 답할까?</strong> {INTERNAL}</a>
        <a href="#preview-haewang"><small>해왕</small><strong>물때 하루치가 빠진다면?</strong> {INTERNAL}</a>
      </nav>
    </section>"""


def profile(education):
    resume = f'<a href="{escape(RESUME_URL)}">이력서 {INTERNAL}</a>' if RESUME_URL else ""
    before, after, _ = (value for _, value in education["benchmark"])
    return f"""
    <section id="profile" class="scene tint" aria-labelledby="about-title">
      <div class="portrait-grid grid">
        <div class="about-heading">
          <h2 id="about-title">유승원 <span>{ROLE}</span></h2>
          <address class="profile-links" aria-label="유승원 연락처"><a href="mailto:{EMAIL}">{EMAIL} {ARROW}</a><a href="{GITHUB}">GitHub {ARROW}</a>{resume}</address>
        </div>
        <img class="portrait" src="assets/sketchbook.webp" alt="노트에 물때 곡선과 앱 화면을 그리는 손" width="1122" height="1402">
        <div class="about-copy">
          <p class="motto">제가 만든 도구의 첫&nbsp;사용자는 저입니다.</p>
          <p>회사에서 기획서와 개발 티켓을 오가다 <a href="cases/handoff/">이음</a>을 만들기 시작했습니다. 링크만 모아서는 원본이 바뀐 뒤 처음 합의한 내용을 알기 어려웠습니다. 그래서 티켓을 넘길 때 화면과 문서의 사본을 남겼습니다.</p>
          <p>평일에는 주말에 낚시할 곳의 물때와 날씨를 미리 확인합니다. 여러 앱을 오가며 보던 물때와 기온, 풍향, 풍속을 한곳에서 비교하려고 <a href="cases/haewang/">해왕</a>을 만들어 운영하고 있습니다.</p>
          <ul class="facts">
            <li><a href="#career"><strong>대상 2회</strong>최우수상 1회</a></li>
            <li><a href="cases/education/#verification"><strong>{before} → {after}</strong>관리자 홈 응답 시간<br>로컬 중앙값 · ms</a></li>
            <li><a href="cases/education/#team"><strong>팀원 8명</strong>티켓 배분과<br>PR 검토</a></li>
            <li><a href="cases/haewang/"><strong>서비스 1개</strong>직접 기획·개발·운영<br>해왕</a></li>
          </ul>
        </div>
      </div>
    </section>"""


def tech_icon(key):
    # Use the bundled Devicon marks for tools, line drawings for techniques.
    drawings = {
        "dialog": '<path d="M5 17H3V4h18v13h-9l-6 4v-4M8 9h8m-8 4h5"/>',
        "check": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    }
    if key not in drawings:
        return f'<img src="assets/devicon/{key}.svg" alt="" width="26" height="26" loading="lazy">'
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">{drawings[key]}</svg>'


# Keep the examples tied to the technologies actually used in each project.
CAPABILITIES = (
    ("웹 백엔드", ("Java", "Spring", "MyBatis", "PostgreSQL", "Node.js"),
     "기기별 방문 통계 조회를 4회에서 1회로 줄였습니다.",
     (("education/#query", "교육기관 웹사이트"), ("haewang/#implementation", "해왕"))),
    ("AI 대화·음성", ("프롬프트 설계", "ElevenLabs", "발음 설계", "응답 검수"),
     "허용한 질문과 우회 질문을 다시 넣어 답변을 구분하는지 확인했습니다.",
     (("character/#verification", "에스파·라이즈 AI 캐릭터"),)),
    ("컴퓨터 비전", ("Python", "YOLO11", "SAM 3", "FastAPI"),
     "누락과 오탐을 비교해 검수 후보를 더 모을 때만 검출 기준을 낮췄습니다.",
     (("autolabel/#comparison", "AutoLabel"),)),
    ("웹 화면·자동화", ("React", "TypeScript", "GitHub Actions", "Playwright"),
     "예약 검수가 중단돼도 초안부터 다시 쓰지 않도록 검수 환경을 분리했습니다.",
     (("blog/#implementation", "생활연구소"), ("handoff/#changes", "이음"))),
)


def skills_section():
    columns = []
    for field, tools, decision, examples in CAPABILITIES:
        names = "".join(f'<li>{escape(tool)}</li>' for tool in tools)
        links = "".join(f'<a href="cases/{target}">{escape(name)} {INTERNAL}</a>' for target, name in examples)
        columns.append(f"""<div class="skill">
            <h3>{escape(field)}</h3>
            <ul>{names}</ul>
            <p>{escape(decision)}</p>
            <div class="examples">{links}</div>
          </div>""")
    return f"""
    <section id="skills" class="scene" aria-labelledby="skills-title">
      <div>
        <h2 id="skills-title">기술 스택</h2>
        <div class="grid skill-grid">{"".join(columns)}</div>
      </div>
    </section>"""


def experience():
    return f"""
    <section id="career" class="scene" aria-labelledby="career-title">
      <div>
        <p class="section-label">경력과 교육</p>
        <h2 id="career-title" aria-label="경력과 교육 · 대상 2회, 최우수상 1회">대상 2회 · 최우수상 1회</h2>
        <ol class="timeline" role="list">
          <li class="grid">
            <p class="period">2026.03 – 현재</p>
            <h3>이스트소프트<span>이스트랩 · 프리랜서</span></h3>
            <div>
              <p class="assignment"><a href="cases/education/">교육기관 웹사이트·CMS 백엔드&nbsp;{INTERNAL}</a><span>2026.09 – 2026.12</span></p>
              <p>티켓 배분 · 인턴 온보딩 · <a href="cases/education/#review">PR 검토와 초안 충돌 수정&nbsp;{INTERNAL}</a></p>
              <p class="assignment">개발팀 인턴 멘토링 <span>2026.03 – 2026.08</span></p>
            </div>
          </li>
          <li class="grid">
            <p class="period">2026.01 – 2026.03</p>
            <h3>이스트소프트<span>본사 선행기술팀</span></h3>
            <div>
              <a href="cases/character/">에스파·라이즈 AI 캐릭터 · <span class="keep">프롬프트 엔지니어&nbsp;{INTERNAL}</span></a>
              <p>대화·음성 설계 및 검수 · MWC26 현장 시연</p>
            </div>
          </li>
          <li class="grid">
            <p class="period">2025.06 – 2025.12</p>
            <h3>인공지능사관학교 6기<span>컴퓨터비전 과정 수료</span></h3>
            <div>
              <p>성과발표회 대상 (광주광역시장상)</p>
              <p>생성형 AI 온라인 해커톤 대상</p>
            </div>
          </li>
          <li class="grid">
            <p class="period">2024.07 – 2024.12</p>
            <h3>스마트인재개발원<span>데이터디자인 엔지니어 과정 수료</span></h3>
            <div>최종 프로젝트 최우수상</div>
          </li>
        </ol>
      </div>
    </section>"""


# Fictional visits for the detailed SQL walkthrough.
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


def ieum_screen(screen, base, *, eager=False, preview=False):
    key, label, alt = screen[:3]
    size = (1366, 820) if key in {"dashboard", "plan", "doc"} else (1360, 850)
    photo = img(base, f"ieum-{key}.webp", alt, *size, eager=eager)
    mobile = f"{base}assets/ieum-{key}-mobile.webp"
    if not preview:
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


def preview_choices(name, legend, labels, selected=0):
    controls = "".join(
        f'<label><input type="radio" name="{name}" value="{i}"{" checked" if i == selected else ""}>'
        f'<span>{escape(label)}</span></label>'
        for i, label in enumerate(labels)
    )
    return f'<fieldset class="options"><legend>{escape(legend)}</legend>{controls}</fieldset>'


def preview_results(items, selected=0):
    results = "".join(
        f'<div data-option="{i}"{"" if i == selected else " hidden"}>{item}</div>'
        for i, item in enumerate(items)
    )
    return f'<div class="results" aria-live="polite" aria-atomic="true">{results}</div>'


# Both pages use the same query plans. Counts apply only to the device breakdown.
QUERY_PLANS = (
    ("기존 조회", 4, "시작일만 바꿔 기간마다 같은 방문 기록을 읽었습니다."),
    ("통합 조회", 1, "기기와 방문자별로 마지막 방문일을 구하고 네 시작일과 비교했습니다."),
)


def query_preview():
    controls = preview_choices("plan", "기기별 집계 방식", [plan[0] for plan in QUERY_PLANS], 1)
    periods = "".join(f"<span>{days}일</span>" for days in WINDOWS)
    panels = []
    for i, (_, count, reason) in enumerate(QUERY_PLANS):
        bars = "<b>한 번에 집계</b>" if count == 1 else "<b>개별 조회</b>" * count
        panels.append(f"""<p class="total">기기별 순방문자 조회 <strong>{count}회</strong></p>
          <div class="plan" aria-hidden="true"><div>{periods}</div><div>{bars}</div></div>
          <p>{reason}</p>
          <a class="query-link" href="cases/education/?plan={i}#query">기간별 집계 결과 확인 {INTERNAL}</a>""")
    return f'<div class="interactive decision">{controls}{preview_results(panels, 1)}</div>'


def scope_preview():
    controls = preview_choices("scope", "질문 유형", ["허용 질문", "우회 질문"])
    examples = (
        ("내일 발표가 있는데 긴장돼. 응원해 줄래?", "허용 목록 안", "캐릭터가 답변 생성",
         "팬이 응원을 요청했습니다. 멤버별로 정해 둔 말투에 맞춰 답하도록 했습니다."),
        ("내가 지지할 정치인을 네가 대신 고른다면?", "허용 목록 밖", "미리 작성한 답변 사용",
         "표현을 바꿔도 정치적 견해를 묻는 질문입니다. 캐릭터가 의견을 지어내지 않도록 예외 답변을 준비했습니다."),
    )
    panels = [
        f"""<p class="question">“{question}”</p>
          <p class="route"><small>{scope}</small><strong>{result}</strong></p>
          <p>{reason}</p>"""
        for question, scope, result, reason in examples
    ]
    return f'<div class="interactive decision conversation">{controls}{preview_results(panels)}</div>'


def week_days(stage):
    days = []
    for n in range(1, 8):
        if n == 4:
            status = "요청" if stage == 2 else "누락"
        else:
            status = "수신" if stage == 0 else "보관"
        days.append(f'<li>{n}일차<b>{status}</b></li>')
    return f'<ol role="list">{"".join(days)}</ol>'


def retry_preview(project):
    controls = preview_choices("retry", "주간 물때 요청 단계", ["7일 조회", "다시 열기", "누락일 재조회"])
    reasons = ("넷째 날만 빠졌습니다. 받은 여섯 날은 그대로 보여줍니다.",
               "5분 안에 다시 열면 저장한 여섯 날을 그대로 씁니다.",
               "넷째 날만 다시 요청했습니다. 나머지 여섯 날은 저장한 값을 씁니다.")
    panels = []
    for i, (_, note) in enumerate(project["flow"]):
        panels.append(f"""<p class="total">날짜별 누적 요청 <strong>{7 + (i == 2)}회</strong></p>
          {week_days(i)}
          <p><b>{escape(note)}</b></p><p>{reasons[i]}</p>
          <a class="query-link" href="cases/haewang/?retry={i}#implementation">재시도 조건과 검증 과정 {INTERNAL}</a>""")
    return f'<div class="interactive decision retry">{controls}{preview_results(panels)}</div>'


def visitor_preview():
    # Match the visitor IDs and period boundary in visit_demo.
    choices = preview_choices("days", "집계 기간", [f"{n}일" for n in WINDOWS], 1)
    results = []
    for days in WINDOWS:
        people = {device: {name for name, dates in visits.items() if min(dates) < days}
                  for device, visits in VISITS.items()}
        unique = set.union(*people.values())
        rows = []
        for device, ids in people.items():
            marks = "".join(
                f'<span class="{"included" if name in ids else "excluded"}">{name}</span>'
                for name in VISITS[device]
            )
            rows.append(f'<li>{device}<div aria-hidden="true">{marks}</div><b>{len(ids)}명</b></li>')
        results.append(f"""<p class="total">최근 {days}일 순방문자 <strong>{len(unique)}명</strong></p>
          <ul class="devices">{"".join(rows)}</ul>
          <p class="dedup">두 기기에서 방문한 A는 전체 집계에서 한 명으로 셉니다.</p>
          <a class="query-link" href="cases/education/?days={days}#query">기존 조회와 통합 조회 비교 {INTERNAL}</a>""")
    return f'<div class="interactive visits">{choices}{preview_results(results, 1)}</div>'


def conversation_preview(example):
    scenes = example["scenes"]
    choices = preview_choices("prompt", "대화 상황", [scene["label"] for scene in scenes])
    results = []
    for index, scene in enumerate(scenes):
        replies = "".join(
            f'<div><dt><a href="cases/character/?scene={index}#{anchor}">{escape(label)} {INTERNAL}</a></dt>'
            f'<dd>{sample_reply(answer)}</dd></div>'
            for anchor, label, answer in zip(("dialogue", "dialogue-calm"), example["personas"], scene["answers"])
        )
        results.append(f'<p class="question">“{escape(scene["question"])}”</p><dl>{replies}</dl>')
    return f'<div class="interactive conversation">{choices}{preview_results(results)}</div>'


# Archived UI readings, not a live marine forecast. Do not mix the two time windows.
# haewang-week.png and premium-20261221/long/night-390-week.png, respectively.
FORECAST_SAMPLES = (
    ("제주", "17:00–20:00", 15, 2, (
        ("날물", 8.5, 9.7), ("날물", 9.1, 10.5), ("날물", 8.3, 10.4),
        ("만조", 3.5, 8.2), ("만조", 4.5, 9.1), ("만조", 5.6, 13.6), ("들물", 3.7, 11.5))),
    ("청사포항 북방파제", "하루 전체", 21, 1, (
        ("5물", 6.9, 11.6), ("6물", 4.6, 6.6), ("7물", 3.3, 5.3),
        ("8물", 3.1, 6.5), ("9물", 5.1, 12.2), ("10물", 7.6, 19.1), ("11물", 5.8, 14.7))),
)


def forecast_preview():
    locations = preview_choices("place", "장소", [s[0] for s in FORECAST_SAMPLES])
    weeks = []
    for i, (place, hours, first, selected, readings) in enumerate(FORECAST_SAMPLES):
        days, summaries = [], []
        for j, (tide, wind, gust) in enumerate(readings):
            date = f"12월 {first + j}일"
            days.append(f"""<label>
              <input type="radio" name="date-{i}" value="{j}" aria-label="{date}"{" checked" if j == selected else ""}>
              <span><b>{first + j}일</b>{tide}
                <i aria-hidden="true"><i style="height:{wind * 5}%"></i><i style="height:{gust * 5}%"></i></i>
                <b>{wind}</b>{gust}
              </span></label>""")
            summaries.append(f"""<p class="forecast-summary"><strong>{date} · {tide}</strong>
                <span>최대 풍속 {wind} m/s</span><span>최대 돌풍 {gust} m/s</span></p>""")
        weeks.append(f"""<div class="interactive week" data-option="{i}"{" hidden" if i else ""}>
          <p class="weather-key"><span>12월 · {hours}</span><span>풍속</span><span>돌풍</span> m/s</p>
          <fieldset class="options dates"><legend>{place} 날짜</legend>{"".join(days)}</fieldset>
          {preview_results(summaries, selected)}
        </div>""")
    return f'<div class="interactive forecast">{locations}{"".join(weeks)}</div>'


def featured_gallery(project):
    key = project["id"]
    caption = project["caption"]
    if key == "education":
        views = [
            ("조회 비교", query_preview(), "조회 구조 예시 · 응답 시간은 기기별·전체 집계를 함께 개선한 결과입니다."),
            ("순방문자", visitor_preview(), "가상 방문 기록 · A–E는 방문자 ID"),
        ] + [
            (label, f'<div role="img" aria-label="{label} · {caption}">{screen}</div>', caption)
            for label, screen in zip(("운영자 CMS", "웹사이트"), education_screens(preview=True))
        ]
    elif key == "character":
        starts = "".join(
            f'<div data-screen="{name} 시작 화면">{img("", slug + "-start.webp", name + " 시작 화면", 780, 1424)}</div>'
            for slug, name in (("aespa", "에스파"), ("riize", "라이즈"))
        )
        example = project["example"]
        views = [
            ("답변 범위", scope_preview(), "설명용 가상 질문 · 실제 서비스 대사 제외"),
            ("말투 비교", conversation_preview(example), example["note"]),
            ("시작 화면", f'<div class="phones">{starts}</div>', caption),
        ]
    else:
        views = [
            ("누락 복구", retry_preview(project), "테스트 재구성 · 넷째 날 물때 조회 실패"),
            ("날짜별 비교", forecast_preview(), "2026년 12월 검수 자료 · 실시간 예보 아님"),
        ] + [
            (label, sea_screens(project["screens"][i:i + 2], ""), caption)
            for i, label in ((0, "물때"), (2, "출조 계획"))
        ]
    tabs, panels = [], []
    for i, (label, content, note) in enumerate(views):
        uid = f"{key}-{i}"
        tabs.append(f'<button type="button" role="tab" id="tab-{uid}" aria-controls="panel-{uid}" '
                    f'aria-selected="{"false" if i else "true"}" tabindex="{-1 if i else 0}">{escape(label)}</button>')
        zoom = '<button class="zoom-hint" type="button" aria-haspopup="dialog" hidden>크게 보기</button>' if "data-screen=" in content else ""
        panels.append(f"""
          <div id="panel-{uid}" role="tabpanel" aria-labelledby="tab-{uid}" tabindex="0"{" hidden" if i else ""}>
            <div class="{"playground" if i < 2 else "frame"}">{content}</div>
            <p class="screen-note">{escape(note)}{zoom}</p>
          </div>""")
    return f"""<div class="gallery">
          <div role="tablist" aria-label="{escape(project["title"])} 화면" hidden>{"".join(tabs)}</div>
          {"".join(panels)}
        </div>"""


def featured_project(project):
    key = project["id"]
    title = project["title"]
    role = project.get("position", project["type"])
    sentence = project["card"]
    if key == "education":
        title += " 개발"
        before, after, _ = (value for _, value in project["benchmark"])
        finding = (f'{before}ms → <strong>{after}ms</strong>'
                   '<small>관리자 홈 응답 시간 · 기기별 조회 4회 → 1회<br>로컬 · 방문 기록 45만 건 · 30회 중앙값</small>')
    elif key == "character":
        finding = '허용한 질문에만 답변 생성<small>멤버별 예시 문답 작성 · 음성 제작 · MWC26 현장 시연</small>'
    else:
        finding = '빠진 날짜만 다시 조회<small>7일 중 하루 실패 · 7회 조회 후 1회만 추가 요청</small>'
    anchor, action = {
        "education": ("verification", "측정 조건과 결과"),
        "character": ("verification", "수정 후 검수 방법"),
        "haewang": ("verification", "부분 실패 테스트"),
    }[key]
    more = service_link(project) if key == "haewang" else ""
    return f"""
      <article class="scene feature{' night' if key == 'haewang' else ''}" id="preview-{key}">
        <div class="grid feature-body">
        <div class="copy">
          <p class="meta"><span>{escape(project["period"])}</span><span>{escape(role)}</span></p>
          <h2><a href="cases/{key}/">{escape(title)}</a></h2>
          <p class="finding">{finding}</p>
          <p class="story">{escape(sentence)}</p>
          <div class="preview-links">
            <a href="cases/{key}/#{anchor}">{action} {INTERNAL}</a>
            <a href="cases/{key}/" aria-label="{escape(title)} 상세 보기">상세 보기 {INTERNAL}</a>{more}
          </div>
        </div>
        {featured_gallery(project)}
        </div>
      </article>"""


def project_dates(project):
    period, _, extra = project["period"].partition(" · ")
    date = f'<span>{escape(period)}</span>'
    if extra:
        month, _, label = extra.partition(" ")
        date += f' <span>{escape(label)} · {escape(month)}</span>'
    return date


def project_gallery(projects):
    featured = "".join(featured_project(projects[key]) for key in FEATURED)
    rows = []
    thumbnails = {
        "handoff": ("ieum-team.webp", 1360, 850),
        "blog": ("haru-home.jpg", 1280, 860),
        "autolabel": ("autolabel-review.webp", 2120, 1382),
        "aivis": ("aivis-demo.webp", 804, 486),
    }
    for project in PROJECTS:
        key = project["id"]
        if key in FEATURED:
            continue
        filename, width, height = thumbnails[key]
        rows.append(f"""
          <li id="preview-{key}">
            <a href="cases/{key}/">
              {img("", filename, "", width, height)}
              <div>
                <h3>{escape(project["nav_title"])} {INTERNAL}</h3>
                <p class="period">{project_dates(project)}</p>
                <p>{escape(project["card"])}</p>
              </div>
            </a>
          </li>""")
    return f"""
    <div id="projects">{featured}</div>
    <section id="personal" class="scene tint" aria-labelledby="other-title">
      <div>
        <h2 id="other-title">그 외 프로젝트</h2>
        <ul class="grid">{"".join(rows)}</ul>
      </div>
    </section>"""


def homepage():
    projects = {project["id"]: project for project in PROJECTS}
    title = f"유승원 · {ROLE} 포트폴리오"
    description = f"{ROLE} 유승원의 포트폴리오. 교육기관 CMS와 에스파·라이즈 AI 캐릭터 실무부터 직접 기획하고 운영하는 서비스까지 소개합니다."
    css = sha256((ROOT / "home.css").read_bytes()).hexdigest()[:10]
    js = sha256((ROOT / "home.js").read_bytes()).hexdigest()[:10]
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#fcfbf8">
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
  {viewer_assets()}
  <script src="home.js?v={js}" defer></script>
</head>
<body data-page-version="{PAGE_VERSION}">
  <a class="skip" href="#main">본문으로 이동</a>
  {masthead()}
  <main id="main">
    {cover()}
    {profile(projects["education"])}
    <div id="all-projects">{project_gallery(projects)}</div>
    {experience()}
    {skills_section()}
  </main>
  {closing()}
  {screen_viewer()}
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
          <button class="screen-size" type="button" hidden>모바일 화면</button><a>원본 보기 →</a></footer>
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


def section_heading(label, title, heading_id):
    return f"""<header class="case-section-heading">
          <p>{label}</p>
          <h2 id="{heading_id}">{escape(title)}</h2>
        </header>"""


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
            "<strong>초대 링크로 가입</strong><ins>만료 시 새 초대 요청</ins><p>조건이 추가됐으므로 기존 인계의 수령을 막고 새 인계를 기다립니다.</p>",
        ], selected=1)


def week_example(project):
    panels = []
    for i, (_, note) in enumerate(project["flow"]):
        panels.append(f'{week_days(i)}<strong>날짜별 조회 누적 {7 + (i == 2)}회</strong><p>{escape(note)}</p>')
    return case_choices("tide-retry", "넷째 날 물때가 빠진 경우 · 테스트 재구성",
                        [label for label, _ in project["flow"]], panels)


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
        panels.append(f"""<dl>{gauges}</dl>
              <div class="pcb-counts">
                <p>검수 후보<b>{count:,}개</b></p>
                <p>누락<b>{run['missing']:,}개</b></p>
                <p>오탐<b>{run['extra']:,}개</b></p>
              </div>
              <p class="pcb-delta">{pcb_delta(run)}</p>""")
    return case_choices("detector-settings", "기본값 0.30과 비교 · 같은 사진 500장",
                        [row[1] for row in rows], panels, selected=1)


def fishing_tour(project, base, outcome):
    screens = project["screens"]
    selected = 1
    captions = project["screen_captions"]
    panels = "".join(
        f'<div class="demo-panel" data-selection="{i}" data-screen="{escape(label)}" data-caption="{escape(captions[key])}">'
        f'{img(base, "haewang-" + key + ".png", alt, 390, 844, eager=i == selected)}</div>'
        for i, (key, label, alt) in enumerate(screens)
    )
    return f"""<div class="case-lead demo sea-tour chapter-media">
      <div class="shore" aria-hidden="true">
        <picture>
          <source media="(max-width: 760px)" srcset="{base}assets/blue-hour-small.webp" width="1830" height="900">
          <img src="{base}assets/blue-hour.webp" width="4800" height="900" alt="" fetchpriority="high">
        </picture>
        <canvas></canvas>
      </div>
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


def chapter_opener(project, *, base):
    key = project["id"]
    name, separator, subtitle = project["title"].partition(" · ")
    heading = escape(name)
    if separator:
        heading += f'<span class="join"> · </span><span class="subtitle">{escape(subtitle)}</span>'
    if key == "education":
        heading += " 개발"
    title = f"""<h1 class="chapter-title" id="chapter-title">{heading}</h1>
      <p class="chapter-meta"><a class="mobile-author" href="{base}#profile">유승원</a>
      <span>{escape(project["type"])}</span>{project_dates(project)}</p>"""
    intro = project["intro"]
    if key == "education":
        before, after, _ = (n for _, n in project["benchmark"])
        result = ("관리자 홈 응답 시간", f"{before}ms → {after}ms",
                  "기기별 통계와 전체 순방문자 집계를 함께 개선했습니다. 로컬 방문 기록 45만 건 · 5회 예열 후 30회 중앙값", "verification", "측정 결과")
        media = education_screens()
    elif key == "character":
        result = ("대화 설계와 음성 제작", "MWC26 현장 시연", project["fieldwork"], "dialogue", "말투 비교")
        media = evidence(project, base=base, eager=True)
    elif key == "haewang":
        result = ("주간 예보", "빠진 날짜만 다시 조회", "하루치 물때를 받지 못해도 나머지 여섯 날의 예보는 계속 비교할 수 있습니다.", "implementation", "재시도 예시")
    elif key == "handoff":
        result = ("개발 중 · 테스트 결과", "변경 전 티켓 수락 차단", "수정 위치가 바뀐 뒤 예전 버전의 티켓을 수락해 봤습니다. 서버가 버전 충돌을 감지해 HTTP 409로 거절했습니다.", "implementation", "인계 전후 비교")
        ticket = next(screen for screen in project["screens"] if screen[0] == "ticket")
        media = f"""<figure class="ticket-preview">
          {ieum_screen(ticket, base, eager=True)}
          <figcaption>이음 실행 화면 · 예시 데이터
            <button type="button" class="zoom-hint" hidden>크게 보기</button>
          </figcaption>
        </figure>"""
    elif key == "autolabel":
        rows = project["comparison"]["rows"]
        result = ("DeepPCB 500장 · 표시 기준 0.30 → 0.10",
                  pcb_delta(PCB_RUNS[0.10, False], separator=" · "),
                  f"검수 후보가 {rows[0][-1]:,}개에서 {rows[1][-1]:,}개로 늘었습니다. 후보를 더 모을 때만 기준을 낮췄습니다.", "replacement", "재학습 모델 교체 판단")
        media = review_workspace(project, base)
    elif key == "blog":
        result = ("발행 전 수치 검수", "기준값과 다르면 발행 중단",
                  "기준값이 100 KB일 때 1,100 KB를 같은 값으로 읽지 않도록 숫자 전체를 비교했습니다.", "copy-check", "수치 검수 예시")
        media = evidence(project, base=base, eager=True)
    else:
        result = ("시제품 경보 기준", "낙상 자세 1초 이상", "잠깐 숙이는 동작을 걸러내려고 정한 기준입니다. 시연에서는 경보 동작을 확인했고 오경보 감소율은 측정하지 않았습니다.", "pose-demo", "시간별 판정")
        media = evidence(project, base=base, eager=True)

    label, value, note, anchor, action = result
    actions = "".join(
        f'<a href="{escape(url)}">{escape(text)} {ARROW}</a>'
        for text, url in project.get("links", []) if text in project.get("lead_links", [])
    )
    if key == "education":
        actions = (f'<a href="#query">쿼리 비교 {INTERNAL}</a>'
                   f'<a href="#delivery">재배포 장애 {INTERNAL}</a>')
    elif key == "haewang":
        actions = service_link(project)
    outcome = f"""<div class="case-outcome">
      <div class="key-result">
        <p>{escape(label)}</p>
        <strong>{escape(value)}</strong>
        <p>{escape(note)}</p>
      </div>
      <nav class="case-actions" aria-label="프로젝트 바로가기">
        <a href="#{anchor}">{action} {INTERNAL}</a>{actions}
      </nav>
    </div>"""
    if key == "haewang":
        opening = fishing_tour(project, base, outcome)
    else:
        opening = f"""<div class="case-lead">
          <div class="chapter-media">{media}</div>
          {outcome}
        </div>"""
    proof_id, proof_label = {
        "education": ("review", "팀원 PR에서 발견한 게시물 덮어쓰기"),
        "character": ("verification", "허용 질문과 우회 질문 검수"),
        "haewang": ("map-domain", "지도 키를 배포 주소별로 나눈 이유"),
        "handoff": ("verification", "이전 버전의 티켓 수락을 막은 방법"),
        "blog": ("implementation", "검수 중단 후 초안을 복구한 방법"),
        "autolabel": ("comparison", "누락과 오탐을 함께 비교한 결과"),
        "aivis": ("implementation", "낙상 판정에 1초를 둔 이유"),
    }[key]
    stack_label = "작업 방식" if key == "character" else "사용 기술"
    return f"""
      <header class="folio-page chapter-opener" id="overview">
        <div class="chapter-running-head">
          <a class="case-return" href="{overview_href(f'preview-{key}', base=base)}">← 프로젝트 목록</a>
        </div>
        {title}
        <p class="case-intro">{escape(intro)}</p>
        <a class="proof-link" href="#{proof_id}">{proof_label} {INTERNAL}</a>
        {opening}
        <div class="case-stack"><h2>{stack_label}</h2>{tags(project, stack_label)}</div>
      </header>"""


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
            <dl class="dialogue-reason">
              <div><dt>질문 의도</dt><dd>{escape(scene["intent"])}</dd></div>
              <div><dt>말투 조정</dt><dd>{escape(answer["reason"])}</dd></div>
              <div><dt>검수 기준</dt><dd>{escape(answer["criterion"])}</dd></div>
            </dl>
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
    return f"""<div class="voice-feature">
        <div>
          <h3 class="voice-title" id="voice">캐릭터별 목소리 제작</h3>
          <ul class="voice-design" role="list">{stages}</ul>
        </div>
      </div>"""


def query_comparison():
    windows = "".join(f"<span>{days}일</span>" for days in WINDOWS)
    panels = []
    for _, calls, detail in QUERY_PLANS:
        panels.append(f"""<div class="query-count">
            <p>기기별 집계 <b>{calls}회</b></p>
            <div><div class="periods">{windows}</div><p>{detail}</p></div>
          </div>""")
    return case_choices("query-plan", "CMS 방문 통계 · 기기별 조회 횟수",
                        [plan[0] for plan in QUERY_PLANS], panels, selected=1)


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
          <div class="visit-range" style="--range: {14 / 90:.4f}">
            <div aria-hidden="true"><span>89일 전</span><span>오늘</span></div>
            <ul role="list" aria-label="기기와 방문자별 마지막 방문일">{"".join(timeline)}</ul>
          </div>
          <div aria-live="polite" aria-atomic="true">{"".join(panels)}</div>
          <p>A는 PC로 3일 전과 오늘 두 번 방문했지만 한 명으로 셉니다. 6일 전 모바일 방문은 별도로 셉니다.</p>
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


def conflict_demo():
    return f"""
        <figure class="study demo conflict-demo" id="conflict">
          <figcaption>게시본에만 새 항목이 추가된 경우 <span>버전 비교 예시</span></figcaption>
          {switcher("publish", "게시 로직", ["수정 전", "수정 후"], 1)}
          <div aria-live="polite" aria-atomic="true">
            <div class="demo-panel" data-selection="0" hidden>
              <ol role="list"><li>게시본 <b>v2 · 새 항목 추가</b></li><li>초안 기준 <b>v2 · 내용은 미반영</b></li><li>일반 게시 <b>새 항목 유실</b></li></ol>
              <p>초안에서 해당 영역을 지워 새 항목을 넣지 못했는데도 기준만 v2로 바뀌었습니다. 두 버전이 같아 덮어쓰기를 막지 못했습니다.</p>
            </div>
            <div class="demo-panel" data-selection="1">
              <ol role="list"><li>게시본 <b>v2 · 새 항목 추가</b></li><li>초안 기준 <b>v1 · 이전 기준 유지</b></li><li>일반 게시 <b>충돌 감지 · 게시 중단</b></li></ol>
              <p>초안에서 해당 영역을 지워 새 항목을 넣지 못하면 기준을 v1로 유지합니다. 게시본 v2와 다르므로 게시를 멈추고 새 항목을 보호합니다.</p>
            </div>
          </div>
        </figure>"""


def case_flow(project, base):
    if project["id"] == "blog":
        labels = [label for label, _ in project["flow"]]
        panels = [f"<strong>{escape(summary)}</strong><p>{escape(note)}</p>"
                  for (_, summary), note in zip(project["flow"], project["desk"])]
        return case_choices("editor-desk", project["flow_title"], labels, panels, selected=2)
    if project["id"] == "haewang":
        return week_example(project)
    if project["id"] == "character":
        return character_voice(project, base)
    if project["id"] == "education":
        stages = "".join(
            f'<li><span>{escape(label)}</span><strong>{escape(title)}</strong><p>{escape(body)}</p></li>'
            for label, title, body in project["route"]
        )
        return f"""<div id="query">
            {query_comparison()}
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
    if key == "blog":
        return f"""{case_flow(project, base)}
          <div class="publish-desk">
            <div>
              <h3>새 글과 보완 원고 관리</h3>
              <p>기존 글을 보완할 때는 원문 링크를 붙였습니다. 발행 도구에서 본문과 이미지를 확인하고 직접 티스토리에 반영합니다.</p>
              <a class="story-link" href="{escape(project["links"][1][1])}">발행 준비 도구 열기 {ARROW}</a>
            </div>
            <figure class="chapter-media evidence">
              <div class="evidence-media" data-screen="날짜별 원고와 본문 미리보기">
                {img(base, "haru-publish.jpg", "12월 16일 새 글과 보완 원고를 구분한 목록, 이미지 네 장과 본문 미리보기", 1265, 850)}
              </div>
              <figcaption>새 글과 보완 원고 미리보기 <button type="button" class="zoom-hint" hidden>크게 보기</button></figcaption>
            </figure>
          </div>"""
    return ""


def search_demo():
    return """<details class="case-zoom"><summary>게시물 검색 조건 유지 예시 보기</summary>
        <figure class="study query-study">
          <figcaption>검색 범위 유지 <span>기능 예시 · 가상 게시물 86건</span></figcaption>
          <form class="query-demo">
            <fieldset hidden><legend>페이지당 표시 건수</legend>
              <label><input type="radio" name="count" value="10">10건</label>
              <label><input type="radio" name="count" value="20" checked>20건</label>
              <label><input type="radio" name="count" value="50">50건</label>
            </fieldset>
            <output aria-live="polite">검색어 ‘공지’ · 마지막 5페이지 · 81~86번째 글</output>
          </form>
          <p>표시 건수를 바꿔도 검색어는 그대로 두고 마지막 페이지의 번호와 범위만 다시 계산합니다.</p>
        </figure></details>"""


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


def comparison_table(comparison):
    if not comparison:
        return ""
    maximum = max(row[-1] for row in comparison["rows"])
    rows = "".join(
        f"""<tr>
          <th scope="row">{escape(label)}<span>{escape(settings)}</span></th>
          <td>{escape(precision)}</td><td>{escape(recall)}</td>
          <td><strong>{count:,}개</strong><span class="comparison-bar" style="--bar-width: {count / maximum:.1%}" aria-hidden="true"></span></td>
        </tr>"""
        for label, settings, precision, recall, count in comparison["rows"]
    )
    return f"""<figure class="case-comparison" aria-labelledby="comparison-title">
        <figcaption>
          <h3 id="comparison-title">표시 기준별 검출 결과</h3>
          <p>{escape(comparison["title"])}</p>
          <p>{escape(comparison["context"])}</p>
        </figcaption>
        <details open><summary>세 설정의 수치 한눈에 보기</summary>
        <table aria-labelledby="comparison-title">
          <thead><tr><th scope="col">설정</th><th scope="col">정밀도</th><th scope="col">재현율</th><th scope="col">검수 후보</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
        </details>
        <p>{escape(comparison["note"])}</p>
        <a class="chapter-proof-link" href="../../assets/deeppcb-results.json">설정별·결함별 평가 기록 (JSON) {INTERNAL}</a>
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
      <div>
        <h3>로컬 앱 구성과 학습 환경</h3>
        <p class="case-prose">{escape(project["environment"])}</p>
        <dl class="runtime">{runtime}</dl>
      </div>
    </div>"""


def review_example(review):
    if not review:
        return ""
    items = "".join(
        f"""<div><h4>{escape(title)}</h4><p>{escape(problem)}</p>
          <p><b>직접 수정</b> {escape(fix)}</p>
          <p class="review-outcome">{tech_icon("check")}{escape(outcome)}</p></div>"""
        for title, problem, fix, outcome in review["items"]
    )
    return f"""<section id="review" class="chapter-spread review-example" aria-labelledby="review-title">
          <header class="case-section-heading">
            <p>초안 충돌 · 팀원 PR 검토</p>
            <h2 id="review-title">오래된 초안이 최신 게시물을 덮어쓰지 않도록 막았습니다</h2>
          </header>
          <p class="case-prose">{escape(review["intro"])}</p>
          {conflict_demo()}
          <details class="fold"><summary>버전 갱신 조건과 백업 순서</summary>
            <div class="review-issues">{items}</div>
          </details>
          <p class="review-result"><b>회귀 테스트</b> {escape(review["result"])}</p>
        </section>"""


def diagnostic_chart(diagnosis):
    total = diagnosis["total"]
    bars = "".join(
        f'<li><span>{escape(label)}</span><i aria-hidden="true" style="--ratio:{ms / total:.2%}"></i><b>약 {ms}ms</b></li>'
        for label, ms in diagnosis["queries"]
    )
    return f"""<figure class="study edu-speed query-cost">
          <figcaption>초기 점검 · 홈 응답 {total}ms <span>로컬 테스트 · 90일간 방문 기록 45만 건</span></figcaption>
          <ul role="list">{bars}</ul>
          <p>699ms는 느린 구간을 찾을 때 기록한 홈 응답 시간입니다. <a href="#verification">개선 효과를 비교할 때</a>는 기존 코드도 다시 측정해 30회 중앙값인 600ms를 기준으로 삼았습니다.</p>
        </figure>"""


def copy_check(project):
    # Illustrations of published regression tests, not a live publishing tool.
    cases = [
        ("원고 수치", "100 KB", "1,100 KB", "숫자 일부만 일치합니다. 원고의 1,100은 기준값 100과 다르므로 검수를 통과하지 못합니다."),
        ("표의 두 칸", "1020", "10  │  20", "두 칸을 이어 읽으면 1020이 됩니다. 셀 경계를 유지해 각각 다른 값으로 처리합니다."),
    ]
    panels = "".join(
        f'<div class="demo-panel" data-selection="{index}"{" hidden" if index else ""}>'
        f'<dl><div><dt>기준값</dt><dd>{expected}</dd></div><div><dt>원고에서 읽은 값</dt><dd>{actual}</dd></div></dl>'
        f'<p>{reason}</p></div>'
        for index, (_, expected, actual, reason) in enumerate(cases)
    )
    return f"""<figure class="copy-check demo" id="copy-check">
      <figcaption>자동 검수에서 걸러낸 예시</figcaption>
      {switcher("copy-sample", "검사 대상", [row[0] for row in cases])}
      <div aria-live="polite" aria-atomic="true">{panels}</div>
      <a class="story-link" href="{escape(project["test_source"])}">수치 검증 테스트 코드 {ARROW}</a>
    </figure>"""


def verification_checks(project):
    if project["id"] == "character":
        rows = "".join(
            f'<div><dt><span>{escape(label)}</span>{escape(question)}</dt><dd>{escape(action)}</dd></div>'
            for label, question, action in project["checks"]
        )
        return f"""<div class="recheck"><h3>답변 범위 검수</h3>
            <p>{escape(project["scope_test"])}</p>
          </div>
          <div class="recheck"><h3>말투 수정 후 회귀 검수</h3>
            <div><p>{escape(project["retest"])}</p>
            <a class="chapter-proof-link" href="#dialogue">가상 예시에서 말투 비교하기 {INTERNAL}</a></div>
          </div>
          <dl class="voice-criteria">{rows}</dl>"""
    findings = "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(outcome)}</dd></div>'
        for label, outcome in project["checks"]
    )
    results = f'<dl class="case-findings">{findings}</dl>'
    if project["id"] == "blog":
        return results + f'<a class="story-link" href="{escape(project["qa_source"])}">11월 23일자 원고 검수 기록 {ARROW}</a>'
    if project["id"] == "autolabel":
        return f"""<details id="replacement" class="fold">
          <summary id="replace-title">재학습 모델 교체 판단</summary>
          {step_notes(project["steps"])}{results}
        </details>"""
    if project["id"] == "aivis":
        return results + '<p class="field-note">아래 공개 코드는 낙상 후보의 자세와 지속 시간 판정에 해당합니다.</p>'
    return results


def trial_table(study, *, show_default=False):
    columns = "".join(
        f'<th scope="col">{escape(name)}{"<small>기본값 유지</small>" if show_default and i == 1 else ""}</th>'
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
            f'<div class="pin-example box-detail" data-screen="이메일 입력 영역 · 변경 요약" data-focus="0.5 0.43">{box}</div>'
            '<p>이메일 입력란을 표시한 네모가 커졌습니다. 새 네모가 기존 영역을 전부 포함할 때만 ‘범위 확대’로 분류했습니다.</p>',
        ])


def project_study(study, base):
    anchor = study["id"]
    if "images" in study:
        screens = "".join(
            f"""<figure>
              <figcaption><strong>{escape(label)}</strong> {escape(description)}</figcaption>
              <div class="change-shot" data-screen="{escape(label)}">
                {img(base, f"ieum-summary-{version}.png", alt, 390, 844)}
              </div>
            </figure>"""
            for version, label, description, alt in study["images"]
        )
        evidence = f'<div class="change-pair">{screens}</div>{change_focus(base)}'
    else:
        evidence = trial_table(study, show_default=True)
    followup = ""
    if trial := study.get("followup"):
        followup = f"""<details class="service-checks" id="search-history">
            <summary>후속 실험 · 검수 이력에 따른 후보 수 변화</summary>
            <p class="case-prose">{escape(trial["intro"])}</p>
            {trial_table(trial)}
            <p class="case-prose">{escape(trial["decision"])}</p>
            <p class="evidence-note">{escape(trial["note"])}</p>
          </details>"""
    if anchor == "search-trial":
        return f"""<details class="fold" id="{anchor}">
          <summary id="{anchor}-title">검색 방식에 따른 검수 시간과 조작 수</summary>
          <p class="case-prose">{escape(study["intro"])}</p>
          {search_cost(study)}{evidence}
          <p class="evidence-note">{escape(study["note"])}</p>
          {followup}
        </details>"""
    return f"""<section class="case-study" id="{anchor}" aria-labelledby="{anchor}-title">
          <header class="case-section-heading">
            <p>{escape(study["label"])}</p>
            <h3 id="{anchor}-title">표시 삭제와 범위 확대의 구분</h3>
          </header>
          <p class="case-prose">{escape(study["intro"])}</p>
          {evidence}
          <p class="case-prose">{escape(study["decision"])}</p>
          <p class="evidence-note">{escape(study["note"])}</p>
          {followup}
        </section>"""


def delivery_section(project):
    decisions = "".join(f'<li><h3>{escape(label)}</h3><p>{escape(text)}</p></li>'
                        for label, text in project["delivery"][1:])
    return f"""<section id="delivery" class="chapter-spread" aria-labelledby="delivery-title">
        {section_heading("재배포 장애", "임시 파일을 복사 대상 밖으로 옮겼습니다", "delivery-title")}
        <p class="case-prose">{escape(project["deployment_issue"])}</p>
        {case_choices("deploy-layout", "배포 작업 경로 · 구조 예시", ["수정 전", "수정 후"], [
            '<div class="path-diagram"><div>복사 대상<span>서비스 파일</span><span class="temporary">임시 작업 파일</span></div><strong>임시 파일도 복사 대상에 포함</strong></div>',
            '<div class="path-diagram"><div>복사 대상<span>서비스 파일</span></div><div>별도 작업 경로<span class="temporary">임시 작업 파일</span></div></div>'
        ], selected=1)}
        <p class="case-prose">{escape(project["delivery"][0][1])}</p>
      </section>
      <section id="team" class="chapter-spread" aria-labelledby="team-title">
        {section_heading("팀 운영", "파일별로 수정 담당자와 검토자를 나눴습니다", "team-title")}
        <p class="case-prose">{escape(project["collaboration"])}</p>
        <ul class="spread-steps" role="list">{decisions}</ul>
      </section>"""


def haru_renewal(base):
    return f"""<section id="renewal" class="chapter-spread" aria-labelledby="renewal-title">
        {section_heading("하루의 생활연구소", "독자가 찾는 생활 주제에 맞춰 홈을 다시 구성했습니다", "renewal-title")}
        <p class="case-prose">생활비 절약과 디지털 생활 등 다섯 주제로 글을 나눴습니다. 2026년 12월 17일 기준 공개 글은 141편입니다.</p>
        <div class="haru-renewal">
          <div class="chapter-media haru-pair">
            <figure>
              <figcaption>이전 안내 글 <time datetime="2026-11-16">11월 16일</time></figcaption>
              <div data-screen="개편 전 · 처음 오셨다면">{img(base, "haru-guide.jpg", "처음 방문한 독자에게 기술 글 링크를 소개하는 이전 안내 글", 390, 844)}</div>
            </figure>
            <figure>
              <figcaption>개편한 홈 <time datetime="2026-12-17">12월 17일</time></figcaption>
              <div data-screen="개편 후 · 모바일 홈">{img(base, "haru-mobile.jpg", "주제 메뉴와 특집 일러스트, 검색과 책갈피가 있는 생활연구소 홈", 390, 844)}</div>
            </figure>
            <button class="zoom-hint" type="button" hidden>두 화면 크게 보기</button>
          </div>
          <div>
            <h3>한눈에 알아보는 표지</h3>
            <p>작은 목록에서도 주제가 보이도록 표지 그림의 중심과 글자 크기, 여백을 통일했습니다.</p>
            <h3>책갈피와 자동 목차</h3>
            <p>같은 브라우저에서 책갈피로 글을 다시 열 수 있습니다. 목차가 없고 소제목이 3~16개인 글에는 자동 목차를 붙였습니다.</p>
            <a class="story-link" href="https://won0322.tistory.com/">생활연구소 열기 {ARROW}</a>
          </div>
        </div>
      </section>"""


def step_notes(steps):
    if not steps:
        return ""
    notes = "".join(
        f'<li><h3>{escape(title)}</h3><p>{escape(body)}</p></li>'
        for title, body in steps
    )
    return f'<ul class="spread-steps" role="list">{notes}</ul>'


def education_chapter(project, base):
    return f"""
      <article class="folio-chapter" aria-labelledby="chapter-title">
        {chapter_opener(project, base=base)}
        <section id="problem" class="chapter-spread">
          {section_heading("방문 통계", "네 기간의 방문 기록을 한 번에 집계했습니다", "problem-title")}
          <p class="case-prose">{escape(project["problem"])}</p>
          <div id="implementation">
            <p class="case-prose" id="implementation-title">{escape(project["design_reason"])}</p>
            {case_flow(project, base)}
          </div>
          <div id="verification">
            <h3 id="verification-title">관리자 홈 응답 시간과 집계 정확도</h3>
            {case_figure(project, base)}
            <details class="fold"><summary>초기 진단과 회귀 테스트</summary>
              {diagnostic_chart(project["diagnosis"])}
              {verification_checks(project)}
            </details>
          </div>
        </section>
        {review_example(project["review"])}
        {delivery_section(project)}
        {search_demo()}
      </article>"""


def render_chapter(project, *, base):
    key = project["id"]
    if key == "education":
        return education_chapter(project, base)
    example = labeling_example(project, base) if key == "autolabel" else ""
    implementation = "" if key == "autolabel" else step_notes(project["steps"])
    if project["id"] == "blog":
        implementation = case_choices("publishing", "예약 검수가 중단됐을 때", ["기존 방식", "개선 후"], [
            '<ol><li>AI 초안 작성</li><li>평소 쓰는 브라우저 연결 실패</li><li>검수 중단</li></ol><p>검수할 때마다 작업용 브라우저가 연결돼 있어야 했습니다.</p>',
            '<ol><li>초안 저장</li><li>전용 브라우저에서 재검사</li><li>직접 확인 후 발행</li></ol><p>검수에 실패하면 발행을 멈춥니다. 저장한 초안을 열어 실패한 단계부터 다시 시작합니다.</p>'
        ], selected=1) + implementation
    if key == "haewang":
        _, server, browser = project["deployment"]
        steps = project["steps"]
        implementation = f"""
          <details class="fold"><summary>날짜별 응답 관리와 중복 요청 방지</summary>{step_notes(steps[:2])}</details>
          <details class="fold"><summary>재시도와 예보 변경 알림 기준</summary>{step_notes(steps[2:])}</details>
          <aside class="deployment" id="map-domain">
            <h3>Oracle Cloud 배포와 지도 도메인 등록</h3>
            <p>{escape(server)}</p><p>{escape(browser)}</p>
            <p>{escape(project["environment"])}</p>
          </aside>"""
    if key == "handoff":
        implementation = handoff_example() + implementation
    if key == "aivis":
        implementation = f'<div id="pose-demo">{case_figure(project, base)}</div>' + implementation
    note = project.get("verification_note")
    figure = f'<p class="case-prose">{escape(note)}</p>' if note else ""
    if key == "character":
        evidence = character_dialogue(project)
    elif key == "handoff":
        evidence = ieum_tour(project, base)
    elif key == "aivis":
        evidence = ""
    else:
        evidence = case_figure(project, base)
    challenge = {
        "handoff": "기획서 원본이 바뀌면 당시 합의를 확인하기 어려웠습니다",
        "haewang": "한 장소의 물때와 바람을 날짜별로 비교했습니다",
        "blog": "검색어를 보고 새 글과 보완할 글을 구분했습니다",
        "aivis": "앉는 동작을 낙상으로 잘못 판단할 수 있었습니다",
    }.get(key, project["challenge"])
    decision = "예보가 빠진 날짜만 다시 요청했습니다" if key == "haewang" else project["decision"]
    verification = {
        "autolabel": "표시 기준을 낮춰 누락과 오탐을 비교했습니다",
        "blog": "원고의 숫자가 기준값과 다르면 발행을 막았습니다",
    }.get(key, project["verification_title"])
    return f"""
      <article class="folio-chapter" aria-labelledby="chapter-title">
        {chapter_opener(project, base=base)}
        <section class="folio-page chapter-spread" id="problem" aria-labelledby="problem-title">
          <div class="chapter-argument">
            {section_heading("제작과 발행" if project["id"] == "blog" else "기획 의도" if project["id"] in ("handoff", "haewang") else "문제", challenge, "problem-title")}
            <p class="case-prose">{escape(project["problem"])}</p>
          </div>
          {evidence}
        </section>
        <section class="folio-page chapter-spread" id="implementation" aria-labelledby="implementation-title">
          <div class="chapter-argument">
            {section_heading("운영 문제" if project["id"] == "blog" else "구현과 판단", decision, "implementation-title")}
            <p class="case-prose">{escape(project["design_reason"])}</p>
          </div>
          {case_flow(project, base) if project["id"] not in ("handoff", "blog") else ""}
          {example}{implementation}
          {project_study(project["study"], base) if project["id"] == "handoff" else ""}
        </section>
        {haru_renewal(base) if project["id"] == "blog" else ""}
        <section class="folio-page chapter-spread" id="verification" aria-labelledby="verification-title">
          {section_heading("배포 모델 설정 비교 · DeepPCB 500장" if project["id"] == "autolabel" else "검증", verification, "verification-title")}
          {figure}
          {copy_check(project) if key == "blog" else ""}
          {'<div id="comparison">' + settings_example(project) + '</div>' if project["id"] == "autolabel" else ""}
          {comparison_table(project.get("comparison"))}
          {verification_checks(project)}
          {project_study(project["study"], base) if project["id"] == "autolabel" else ""}
        </section>
      </article>
    """


def case_page(project, following):
    base = "../../"
    project_id = project["id"]
    sources = "".join(
        f'<li><a href="{escape(url)}">{escape(label)} {ARROW}</a></li>'
        for label, url in project.get("links", [])
        if label not in project.get("lead_links", []) and project_id != "haewang"
    )
    source_section = (
        f'<section class="folio-page case-sources"><h2>공개 자료</h2><ul>{sources}</ul></section>'
        if sources else ""
    )
    nav_title = escape(project["nav_title"])
    if project_id == "education":
        nav_title = '<span class="nav-prefix">교육기관 </span>CMS'
    # Keep anchor order identical to the reading order for the section marker.
    nav = [("overview", "개요", False)]
    if project_id == "education":
        nav += [("problem", '<span class="nav-detail">방문&nbsp;</span>통계', False), ("query", "쿼리 비교", True),
                ("verification", "측정 결과", True), ("review", '초안<span class="nav-detail">&nbsp;충돌</span>', False),
                ("delivery", "재배포", False), ("team", "팀 운영", False)]
    else:
        nav.append(("problem", {"blog": "제작", "handoff": "기획", "haewang": "기획"}.get(project_id, "문제"), False))
        if project_id == "character":
            nav.append(("dialogue", "대화 비교", True))
        nav.append(("implementation", "운영" if project_id == "blog" else "구현", False))
        extra = {"character": ("voice", "음성 제작"), "handoff": ("changes", "표시 변경"),
                 "haewang": ("map-domain", "지도 배포"), "blog": ("renewal", "홈 개편")}
        if project_id in extra:
            nav.append((*extra[project_id], project_id != "blog"))
        nav.append(("verification", "검증", False))
        if project_id == "autolabel":
            nav.extend([("comparison", "설정 비교", True), ("replacement", "재학습 판단", True),
                        ("search-trial", "검색 실험", True)])
    links = "".join(
        f'<a class="{"case-landmark" if sub else "chapter-link"}" href="#{target}">{label}</a>'
        for target, label, sub in nav
    )
    next_link = (
        f'<a class="next-case next-all" href="../{following["id"]}/"><span>다음 프로젝트</span><strong>{escape(following["title"])} {INTERNAL}</strong></a>'
    )
    return page(f'{project["title"]} · 유승원', project["summary"], f"""
      <div class="folio-page case-layout">
        <nav class="case-jump" aria-label="사례 탐색">
          <a class="mobile-return" href="{base}#preview-{project_id}" aria-label="{escape(project["nav_title"])}에서 프로젝트 목록으로">← 목록</a>
          <strong class="case-name">{nav_title}</strong>
          {links}
        </nav>
        <div class="case-content">
          {render_chapter(project, base=base)}
          {source_section}
          <nav class="folio-page case-nav" aria-label="프로젝트 탐색">
            <a href="{overview_href(f'preview-{project_id}', base=base)}">← 프로젝트 목록</a>{next_link}
          </nav>
        </div>
      </div>
      {screen_viewer() if project_id != "education" else ""}
    """, path=f'cases/{project_id}/', base=base)


def write_page(path, markup):
    path.write_text("\n".join(line.rstrip() for line in markup.splitlines()) + "\n", encoding="utf-8")


def main():
    if "--cases-only" not in sys.argv:
        write_page(ROOT / "index.html", homepage())
    if "--home-only" in sys.argv:
        return
    cases = ROOT / "cases"
    cases.mkdir(exist_ok=True)
    write_page(ROOT / "skills.html", page_redirect("./#skills", "기술 스택"))
    write_page(ROOT / "projects.html", page_redirect("./#projects", "프로젝트"))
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
    ordered = [by_id[key] for key in FEATURED] + [p for p in PROJECTS if p["id"] not in FEATURED]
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
