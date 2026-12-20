from hashlib import sha256
from html import escape
import json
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
STYLE_VERSION = sha256((ROOT / "styles.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((ROOT / "portfolio.js").read_bytes()).hexdigest()[:10]
PCB_RESULTS = (ROOT / "assets/deeppcb-results.json").read_bytes()
PAGE_VERSION = sha256(
    Path(__file__).read_bytes()
    + (ROOT / "projects.json").read_bytes()
    + PCB_RESULTS
    + f"{STYLE_VERSION}:{SCRIPT_VERSION}".encode()
).hexdigest()[:10]
ARROW = '<span class="arrow" aria-hidden="true">↗</span>'


def overview_href(section, *, base=""):
    return f"{base}#{section}"


def page(title, description, content, *, path="", base=""):
    detail = bool(path)
    body_class = f"detail-page case-{Path(path).name}" if detail else "overview-page"
    brand_caption = (f'<span>유승원<span class="brand-long"> · {ROLE}</span></span>'
                     if detail else '<span lang="en">Portfolio</span>')
    menu = [
        f'<a href="{overview_href(section, base=base)}">{label}</a>'
        for section, label in (("profile", "프로필"), ("career", "커리어"), ("skills", "기술 스택"), ("projects", "프로젝트"))
    ]
    contacts = "" if detail else f'''<div class="footer-imprint" aria-hidden="true">SW</div>
      <div class="footer-contact">
        <a href="mailto:{EMAIL}">{EMAIL} {ARROW}</a>
        <a href="{GITHUB}">GitHub {ARROW}</a>
      </div>'''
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
  <script src="{base}portfolio.js?v={SCRIPT_VERSION}" defer></script>
</head>
<body class="{body_class}" data-page-version="{PAGE_VERSION}">
  <a class="skip" href="#main">본문으로 이동</a>
  <header class="site-header">
    <div class="wrap header-row">
      <a class="brand" href="{base or "./"}" aria-label="유승원 포트폴리오 홈">
        <strong>SW</strong>{brand_caption}
      </a>
      <nav aria-label="주 메뉴">
        {' '.join(menu)}
      </nav>
    </div>
  </header>
  <main id="main">{content}</main>
  <footer class="site-footer">
    <div class="wrap footer-row">{contacts}
      <a class="footer-name" href="{base}#cover">{'포트폴리오 표지' if detail else '맨 위로 <span aria-hidden="true">↑</span>'}</a>
    </div>
  </footer>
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


def profile_link(label, value, href):
    return f"""<a class="profile-link" href="{escape(href)}">
      <strong>{escape(label)}</strong><span>{escape(value)}</span>
      {ARROW}
    </a>"""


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
        <div class="edu-graph"><b>방문 추이</b><small>최근 7일</small>
          <div class="edu-legend"><span>PC</span><span>모바일</span><small>예시 데이터</small></div>
          <svg viewBox="0 0 220 90" fill="none">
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
    return f"""<fieldset class="review-switch" aria-label="중복 검출 검수 예시">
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


def cover():
    return f"""
      <section class="folio-page folio-cover" id="cover" aria-labelledby="cover-title">
        <div class="cover-lockup">
          <p class="cover-role">{ROLE}<span lang="en">Portfolio</span></p>
          <h1 id="cover-title">유승원</h1>
          <p class="cover-intro">직접 겪은 불편에서 시작해<br>서비스를 기획하고, 만들고, 운영합니다.</p>
        </div>
        <div class="workbench">
          <img src="assets/workbench.webp" alt="" width="1536" height="1024" fetchpriority="high">
        </div>
        <nav class="cover-contents" aria-label="대표 작업 바로가기">
          <a href="cases/education/"><span>실무<span> · 백엔드 개발</span></span><strong>교육기관 웹사이트·CMS</strong>{ARROW}</a>
          <a href="cases/character/"><span>실무<span> · 대화 및 음성 설계</span></span><strong>에스파·라이즈 AI 캐릭터</strong>{ARROW}</a>
          <a href="?list=other#projects"><span>개인·팀<span> 프로젝트</span></span><strong>이음과 해왕 외 {len(PROJECTS) - len(WORK_IDS) - 2}개</strong>{ARROW}</a>
        </nav>
      </section>
    """


def profile():
    return f"""
      <section id="profile" class="folio-page folio-about" aria-labelledby="about-title">
        <div class="identity">
          {img("", "profile-ink.webp", "", 384, 384)}
          <div><strong>유승원</strong><p>{ROLE}</p></div>
        </div>
        <div class="about-copy">
          <h2 id="about-title">제가 만든 도구의 <span>첫 사용자는 저입니다.</span></h2>
          <p>이스트랩에서 <a href="cases/education/">교육기관 웹사이트와 CMS</a>의 백엔드를 개발하고 동료의 코드를 검토합니다. 이전에는 이스트소프트 본사 선행기술팀에서 <a href="cases/character/">AI 캐릭터</a>의 말투와 목소리를 설계했습니다.</p>
          <p>기획서와 개발 티켓을 한눈에 보려고 <a href="cases/handoff/">이음</a>을 만들었습니다. 직접 써 보니 문서가 바뀌면 처음 합의한 내용을 알기 어려워, 인계 당시의 화면과 문서도 티켓에 남기도록 바꿨습니다.</p>
          <p>주말에 낚시를 갈 때마다 물때표와 날씨 앱을 번갈아 보곤 했습니다. 낚시할 곳의 물때와 기온, 풍향, 풍속을 한눈에 보려고 <a href="cases/haewang/">해왕</a>을 직접 기획하고 개발해 운영하고 있습니다.</p>
        </div>
        <div class="contact-links">
          {profile_link("이메일", EMAIL, f"mailto:{EMAIL}")}
          {profile_link("GitHub", GITHUB.removeprefix("https://github.com/"), GITHUB)}
        </div>
      </section>
    """


def tech_icon(key):
    # Use the bundled Devicon marks for tools, line drawings for techniques.
    drawings = {
        "dialog": '<path d="M5 17H3V4h18v13h-9l-6 4v-4M8 9h8m-8 4h5"/>',
        "check": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    }
    if key not in drawings:
        return f'<img src="assets/devicon/{key}.svg" alt="" width="26" height="26" loading="lazy">'
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">{drawings[key]}</svg>'


# Each skill has a decision and a link to the relevant part of the project.
CAPABILITIES = (
    ("웹 백엔드", "servers",
     "통계 쿼리와 API 요청을 최적화합니다.",
     (
         ("Java", "최신 글을 반영한 초안만 버전을 갱신해 덮어쓰기를 막았습니다.", "education/#review"),
         ("Spring", "관리자 홈만 5분간 캐시하고 상세 통계는 매번 새로 조회합니다.", "education/#cache"),
         ("MyBatis", "쿼리를 네 번 호출하던 코드에서 시작일 네 개를 한 번에 넘기도록 바꿨습니다.", "education/#mapper"),
         ("PostgreSQL", "방문자별 마지막 방문일을 기준으로 네 기간의 순방문자 수를 한 번에 구했습니다.", "education/#query"),
         ("Node.js", "같은 항구의 물때를 동시에 조회해도 날짜별로 한 번만 요청합니다.", "haewang/#implementation"),
     )),
    ("AI 대화·음성", "audio",
     "캐릭터의 말투와 목소리를 설계합니다.",
     (
         ("프롬프트 설계", "말투가 섞이지 않도록 캐릭터별로 첫 반응과 말끝을 달리한 예시를 썼습니다.", "character/#dialogue"),
         ("ElevenLabs", "동물 소리와 캐릭터 음색을 섞어 두 그룹의 목소리를 합성했습니다.", "character/#sound-voice"),
         ("발음 설계", "뜻 없이도 감정이 전해지도록 여러 언어의 발음을 조합했습니다.", "character/#sound-wave"),
         ("응답 검수", "예시를 고친 뒤 기존 질문에서도 첫 반응과 말끝이 유지되는지 확인했습니다.", "character/#verification"),
     )),
    ("컴퓨터 비전", "vision",
     "이미지 검수와 자세 분석을 자동화합니다.",
     (
         ("Python", "잠깐 숙인 동작을 거르려고 낙상 자세가 1초 이상 이어질 때만 경보를 보냈습니다.", "aivis/#problem"),
         ("YOLO11", "같은 검증 사진으로 새 모델과 기존 모델의 예측을 비교했습니다.", "autolabel/#replacement"),
         ("SAM 3", "Grounding DINO와 예측이 다른 부분부터 검수하도록 정렬했습니다.", "autolabel/#implementation"),
         ("FastAPI", "모델의 원본 예측과 사람이 수정한 라벨을 따로 저장했습니다.", "autolabel/#implementation"),
     )),
    ("웹 화면·자동화", "web",
     "웹 화면을 만들고 검수를 자동화합니다.",
     (
         ("React", "변경 목록에서 항목을 누르면 화면 속 해당 위치로 이동하게 했습니다.", "handoff/#changes"),
         ("TypeScript", "일주일 중 하루치 예보가 빠지면 나머지 6일은 남기고 그날만 다시 불러옵니다.", "haewang/#implementation"),
         ("GitHub Actions", "발행 도구를 배포한 뒤 공개된 파일을 검수본과 대조합니다.", "blog/#implementation"),
         ("Playwright", "작업용 브라우저를 닫아도 예약 검사가 실행되도록 검수 환경을 분리했습니다.", "blog/#implementation"),
     )),
)


def skills_section():
    rows = []
    labels = {p["id"]: p["nav_title"] for p in PROJECTS}
    for field, plate, summary, tools in CAPABILITIES:
        examples = []
        for index, (name, decision, path) in enumerate(tools):
            project = path.split("/")[0]
            category = "실무" if project in WORK_IDS else "팀" if project == "aivis" else "개인"
            source = escape(labels[project])
            examples.append(f'<li class="demo-panel" data-selection="{index}">'
                            f'<a href="cases/{path}"><strong>{source} {ARROW}<small>{category}</small></strong>'
                            f'<span class="example-tool">{escape(name)}</span>'
                            f'<span>{escape(decision)}</span></a></li>')
        options = [tool[0] for tool in tools]
        controls = switcher(f"skill-{plate}", f"{field} 적용 사례", options,
                            options.index("PostgreSQL") if plate == "servers" else 0)
        rows.append(f"""
          <section class="demo capability" aria-labelledby="field-{plate}">
            <span class="plate plate-{plate}" aria-hidden="true"></span>
            <div class="capability-work">
              <div class="capability-summary">
                <h3 id="field-{plate}">{escape(field)}</h3>
                <p>{escape(summary)}</p>
              </div>
              {controls}
            </div>
            <ul role="list" aria-live="polite" aria-atomic="true">{"".join(examples)}</ul>
          </section>""")
    return f"""
        <section class="folio-page folio-stack" id="skills" aria-labelledby="skills-title">
          <header class="section-title">
            <h2 id="skills-title">기술 스택</h2>
            <p>기술을 선택하면 적용 사례가 바뀝니다.</p>
          </header>
          {"".join(rows)}
        </section>
    """


def experience():
    return f"""
      <div id="career">
        <div class="folio-page career-spread">
          <section aria-labelledby="career-title">
            <header>
              <h2 id="career-title">경력</h2>
              <p class="career-lead">이스트소프트</p>
            </header>
            <ol role="list">
              <li>
                <div class="career-heading">
                  <h3>이스트랩 · 프리랜서</h3>
                  <span class="career-date">2026.03 – 현재</span>
                </div>
                <p><a href="cases/education/">교육기관 웹사이트·CMS 백엔드 {ARROW}</a> <span class="assignment-date">2026.09 – 2026.12</span></p>
                <p>티켓 배분과 PR 검토 · 인턴 온보딩 · 개발팀 멘토링</p>
              </li>
              <li>
                <div class="career-heading">
                  <h3>본사 선행기술팀</h3>
                  <span class="career-date">2026.01 – 2026.03</span>
                </div>
                <p><a href="cases/character/">에스파·라이즈 AI 캐릭터 {ARROW}</a> · 프롬프트 엔지니어</p>
                <p>대화·음성 설계 및 검수 · <span>MWC26 현장 시연</span></p>
              </li>
            </ol>
          </section>
          <section aria-labelledby="training-title">
            <header>
              <h2 id="training-title">교육·수상</h2>
              <p class="career-lead awards-total"><span>대상 2회</span><span>최우수상 1회</span></p>
            </header>
            <ol role="list">
              <li>
                <div class="career-heading">
                  <h3>인공지능사관학교 6기</h3>
                  <span class="career-date">2025.06 – 2025.12</span>
                </div>
                <p>컴퓨터비전 과정 수료</p>
                <p class="career-awards"><span>성과발표회 <strong>대상</strong> (광주광역시장상)</span> <span>생성형 AI 온라인 해커톤 <strong>대상</strong></span></p>
              </li>
              <li>
                <div class="career-heading">
                  <h3>스마트인재개발원</h3>
                  <span class="career-date">2024.07 – 2024.12</span>
                </div>
                <p>데이터디자인 엔지니어 과정 수료</p>
                <p class="career-awards"><span>최종 프로젝트 <strong>최우수상</strong></span></p>
              </li>
            </ol>
          </section>
        </div>
      </div>
    """


def query_sketch(project, combined):
    if combined:
        heading = "마지막 방문일로 네 기간을 한 번에 집계"
        note = "기간별 집계와 SQL 보기"
        target = "query"
    else:
        heading = "같은 방문 기록을 기간마다 다시 조회"
        note = "기기별 조회 병목을 찾은 과정"
        target = "problem"
    return f"""<div class="query-sketch">
      <strong>{heading}</strong>
      {query_result(combined)}
      <a href="cases/education/#{target}">{note} {ARROW}</a>
    </div>"""


# Use the same fictional visits in the preview and detailed SQL walkthrough.
VISITS = {"PC": {"A": [0, 3], "B": [7], "C": [30]},
          "모바일": {"A": [6], "D": [14], "E": [45]}}
WINDOWS = (7, 14, 30, 90)


def visit_counts():
    return {device: [sum(min(ages) < days for ages in people.values()) for days in WINDOWS]
            for device, people in VISITS.items()}


def query_result(combined):
    periods = "".join(f'<th scope="col">{days}일</th>' for days in WINDOWS)
    rows = "".join(
        f'<tr><th scope="row">{device}</th>' + "".join(f'<td>{n}명</td>' for n in counts) + '</tr>'
        for device, counts in visit_counts().items()
    )
    calls = '<td colspan="4">한 번에 조회</td>' if combined else '<td>1회</td>' * len(WINDOWS)
    return f"""<table class="query-result">
        <caption class="sr-only">기기별 순방문자 예시와 조회 횟수</caption>
        <thead><tr><th scope="col">예시</th>{periods}</tr></thead>
        <tbody>{rows}</tbody>
        <tfoot><tr><th scope="row">총 {1 if combined else 4}회</th>{calls}</tr></tfoot>
      </table>"""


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
          {ieum_screen(screen, base)}
        </figure>"""
        for index, screen in enumerate(screens)
    )
    return f"""<div class="demo ieum-tour">
        {switcher("ieum-view", "기능별 실제 화면", [screen[1] for screen in screens])}
        <div class="work-stage" aria-live="polite" aria-atomic="true">{panels}</div>
        <p class="ieum-note">예시 데이터로 촬영한 이음 실행 화면<span hidden>화면을 눌러 PC·모바일 비교</span></p>
      </div>"""


def work_visual(project):
    key = project["id"]
    if key in ("blog", "aivis"):
        image = evidence(project, base="", preview=True)
        return f"""<figure class="work-study single-study">
          <div class="work-still" data-screen="{escape(project['nav_title'])}">{image}</div>
          <figcaption class="study-caption">{escape(project['nav_title'])} · 작업 화면<button type="button" class="zoom-hint" aria-haspopup="dialog" hidden>크게 보기</button></figcaption>
        </figure>"""
    if key == "haewang":
        legend = "해왕 로컬 검수 화면 · 2026년 12월 15일"
        labels = ["장소와 물때", "비교와 계획"]
        views = [sea_screens(project["screens"][i:i + 2], "") for i in (0, 2)]
    elif key == "handoff":
        legend = "이음 실제 화면 · 예시 데이터"
        screens = project["screens"][:2]
        labels = ["인계 비교", *(screen[1] for screen in screens)]
        comparison = img("", "ieum-arrow.png", "인계 비교 · 도움말 버튼을 가리킨 화살표 삭제", 1280, 800)
        views = [f'<div class="ieum-shot" data-screen="인계 비교" data-focus="0.235 0.73">{comparison}</div>']
        views.extend(ieum_screen(screen, "", preview=True) for screen in screens)
    elif key == "education":
        labels = ["운영자 CMS", "웹사이트", "기존 조회", "통합 조회"]
        views = [
            f'<div class="work-visual work-visual-education">{screen}<span>{label} · 재구성</span></div>'
            for label, screen in zip(labels, education_screens(preview=True))
        ]
        views.extend(query_sketch(project, state) for state in (False, True))
        legend = "교육기관 화면과 방문 통계 조회 방식"
    else:
        image = evidence(project, base="", preview=True)
        views = [f'<div class="work-visual work-visual-{key}">{image}</div>']
    if key == "character":
        example = project["example"]
        scene = example["scenes"][0]
        labels = ["시작 화면", *example["personas"]]
        views.extend(
            f'<div class="quote-sketch"><span>{escape(example["note"])}</span><p>{escape(scene["question"])}</p>'
            f'<div class="quote-answer"><blockquote>{sample_reply(answer)}</blockquote>'
            f'<small>{escape(answer["reason"])}</small></div></div>'
            for answer in scene["answers"]
        )
        legend = "공식 시작 화면과 가상 캐릭터별 답변 예시"
    elif key == "autolabel":
        labels = ["검수 화면", "결함 후보 확대"]
        crop = img("", "autolabel-pcb.webp", "PCB 결함 후보와 승인 및 거절 표시", 1266, 1058)
        views.append(f'<div class="work-visual work-crop" data-screen="결함 후보">{crop}</div>')
        legend = "AutoLabel 검수 화면과 PCB 상세"
    initial = 0
    panels = "".join(
        f'<div class="demo-panel" data-selection="{i}"{" hidden" if i != initial else ""}>{view}</div>'
        for i, view in enumerate(views)
    )
    return f"""<div class="demo work-study">
        {switcher("sample-" + key, legend, labels, initial)}
        <div class="study-caption" hidden><span class="study-count"></span><span class="swipe-hint">좌우로 넘기기</span><button type="button" class="zoom-hint" aria-haspopup="dialog" hidden>크게 보기</button></div>
        <div class="work-stage" aria-live="polite" aria-atomic="true">{panels}</div>
      </div>"""


def service_link(project):
    label, url = project["links"][0]
    return f'<a class="service-link" href="{escape(url)}">{escape(label)} {ARROW}</a>'


def project_card(project):
    key = project["id"]
    position = project.get("listing_position", project.get("position", project["type"]))
    period = project["period"].split(" · ")[0]
    compact = key in ("blog", "aivis", "handoff", "haewang")
    work = escape(project["listing_role"])
    proof = ""
    if key == "education":
        initial, optimized, cached = (ms for _, ms in project["benchmark"])
        proof = f"""<div class="work-proof">
            <div class="time-proof" aria-label="홈 응답 시간 비교">
              <span>기존 <b>{initial}<small>ms</small></b></span>
              <span>쿼리 2개 개선 <b>{optimized}<small>ms</small></b></span>
              <span>캐시 적중 <b>{cached}<small>ms</small></b></span>
            </div>
            <p class="work-conditions"><span>홈 응답 · 로컬 45만 건</span> <span>5회 예열 후 30회 측정한 중앙값</span></p>
          </div>"""
    shortcut = ""
    if key == "haewang":
        shortcut = service_link(project)
    elif "listing_case" in project:
        text, anchor = project["listing_case"]
        shortcut = f'<a class="work-shortcut" href="cases/{key}/#{anchor}">{escape(text)} {ARROW}</a>'
    # Keep links to the former personal-project section pointing to AutoLabel.
    legacy_anchor = ' id="personal"' if key == "autolabel" else ""
    group = "work" if key in WORK_IDS else "other"

    return f"""
      <li class="work-item work-item-{key}{" work-brief" if compact else ""}" id="preview-{key}" data-group="{group}">
        <div class="work-head"{legacy_anchor}>
          <p class="work-meta"><span>{escape(period)}</span>{escape(position)}</p>
          <h3 id="{key}-work-title"><a href="cases/{key}/"><span>{escape(project["title"])}</span>{ARROW}</a></h3>
          <p class="work-lead">{escape(project["lead"])}</p>
        </div>
        {work_visual(project)}
        <div class="work-body">
          <p class="work-account">{work}</p>
          {proof}
        </div>
        <div class="work-action">
          <a class="work-open" href="cases/{key}/" aria-labelledby="{key}-work-title {key}-open">
            <span id="{key}-open">프로젝트 보기</span> <span aria-hidden="true">→</span>
          </a>
          {shortcut}
        </div>
      </li>"""


def project_gallery():
    entries = [project_card(project) for project in PROJECTS]
    contents = "".join(
        f'<a href="#preview-{item["id"]}" data-group="{"work" if item["id"] in WORK_IDS else "other"}">'
        f'{escape(item["nav_title"])}<span>{escape(item["index_role"])}</span></a>'
        for item in PROJECTS
    )
    total = len(entries)
    filters = ["전체 " + str(total), f"실무 {len(WORK_IDS)}", f"개인·팀 {total - len(WORK_IDS)}"]
    return f"""
      <section class="folio-page project-gallery" id="projects" aria-labelledby="projects-title">
        <header class="section-title">
          <h2 id="projects-title">프로젝트</h2>

          <nav class="work-direct" data-group="work" aria-label="실무 프로젝트 바로가기">
            <strong>대표 실무</strong>
            <a href="cases/education/#query">CMS 집계 4회 → 1회 {ARROW}</a>
            <a href="cases/character/#dialogue">에스파·라이즈 말투 비교 {ARROW}</a>
          </nav>
        </header>
        <div class="project-tools">
          {switcher("work-filter", "프로젝트 유형 · 시작 월 기준 최신순", filters)}
          <details class="project-index">
            <summary><span class="sr-only">프로젝트 바로가기 </span><span class="current-project">목록</span></summary>
            <nav aria-label="프로젝트별 미리보기">{contents}</nav>
          </details>
        </div>
        <ol class="work-list" id="featured-title">{"".join(entries)}</ol>
      </section>
    """


def homepage():
    description = f"{ROLE} 유승원의 포트폴리오. 교육기관 CMS와 에스파·라이즈 AI 캐릭터 실무부터 직접 기획하고 운영하는 서비스까지 소개합니다."
    sections = f'<div id="all-projects">{experience()}{skills_section()}{project_gallery()}</div>'
    return page(f"유승원 · {ROLE} 포트폴리오", description, cover() + profile() + sections + screen_viewer())


def screen_viewer():
    return """<dialog class="screen-viewer" aria-labelledby="screen-name">
      <div>
        <header><strong id="screen-name" aria-live="polite"></strong><button type="button" autofocus>닫기</button></header>
        <div class="photo-window"><img alt=""></div>
        <footer><button type="button" class="photo-scale" aria-pressed="false">확대</button>
          <div class="photo-pager" hidden>
            <button type="button" aria-label="이전 화면">←</button>
            <span></span>
            <button type="button" class="swap-screen" aria-label="다음 화면">→</button>
          </div>
          <button class="screen-size" type="button" hidden>모바일 화면</button><a>원본 보기 ↗</a></footer>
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
        days = "".join(
            f'<li>{n}일차<b>{"재조회" if i == 2 else "누락"}</b></li>' if n == 4 else
            f'<li>{n}일차<b>{"수신" if i == 0 else "보관"}</b></li>'
            for n in range(1, 8)
        )
        panels.append(f'<ol role="list">{days}</ol><strong>누적 요청 {7 + (i == 2)}회</strong><p>{escape(note)}</p>')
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


def settings_example(project):
    rows = project["comparison"]["rows"]
    panels = []
    runs = {(r["conf"], r["tta"]): r for r in json.loads(PCB_RESULTS)["runs"]}
    baseline = runs[0.30, False]
    for _, setting, precision, recall, count in rows:
        run = runs[float(setting.split()[0]), "TTA" in setting]
        assert (precision, recall, count) == (f"{run['precision']:.1%}", f"{run['recall']:.1%}", run["detections"])
        missed = baseline["missing"] - run["missing"]
        extra = run["extra"] - baseline["extra"]
        delta = (f'누락 {missed:,}개 감소 · 오탐 {extra:,}개 증가' if run is not baseline
                 else '기본 설정 · 비교 기준')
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
              <p class="pcb-delta">{delta}</p>""")
    return case_choices("detector-settings", "기본값 0.30과 비교 · 같은 사진 500장",
                        [row[1] for row in rows], panels)


def fishing_tour(project, base, title):
    screens = project["screens"]
    selected = 1
    captions = project["screen_captions"]
    panels = "".join(
        f'<div class="demo-panel" data-selection="{i}" data-screen="{escape(label)}" data-caption="{escape(captions[key])}">'
        f'{img(base, "haewang-" + key + ".png", alt, 390, 844, eager=i == selected)}</div>'
        for i, (key, label, alt) in enumerate(screens)
    )
    return f"""{title}
      <div class="shore" aria-hidden="true">
        <picture>
          <source media="(max-width: 760px)" srcset="{base}assets/blue-hour-small.webp" width="1830" height="900">
          <img src="{base}assets/blue-hour.webp" width="4800" height="900" alt="" fetchpriority="high">
        </picture>
        <canvas></canvas>
      </div>
      <div class="demo sea-tour chapter-media">
      <div class="sea-story">
        <p class="case-intro">{escape(project["intro"])}</p>
        <p class="sea-proof">일주일치 예보를 받다가 하루가 빠져도 다른 날은 그대로 비교할 수 있게 <a href="#implementation">빠진 하루만 다시 요청합니다.</a></p>
        {service_link(project)}
        {switcher("outing", "출조 준비 화면", [screen[1] for screen in screens], selected)}
        <p class="sea-caption" aria-live="polite">{escape(captions[screens[selected][0]])}</p>
      </div>
      <div class="work-stage" aria-live="off">{panels}</div>
      <div class="sea-credit"><span>{escape(project["caption"])}</span>
        <button type="button" class="zoom-hint" hidden>크게 보기</button>
      </div>
    </div>"""


def cms_opening(project):
    initial, optimized, cached = (ms for _, ms in project["benchmark"])
    return f"""<div class="cms-opening">
        <div>
          <p class="measure-label">관리자 홈 응답 시간 · 로컬 비교</p>
          <p class="measure-value">{initial}<small>ms</small> → <strong>{optimized}<small>ms</small></strong></p>
          <p class="measure-note">방문 기록 45만 건 · 5회 예열 후 30회 중앙값</p>
          <p>쿼리 두 개를 바꾼 효과입니다. 결과를 재사용한 캐시 적중 요청은 별도로 {cached}ms였습니다.</p>
          <nav class="evidence-paths" aria-label="CMS 기술 사례">
          <a class="story-link" href="#problem">병목 분석</a>
          <a class="story-link" href="#query">조회 방식과 SQL</a>
          <a class="story-link" href="#review">초안 충돌 해결</a>
          </nav>
        </div>
        {education_screens()}
      </div>"""


def chapter_opener(project, *, base):
    key = project["id"]
    position = f'<span class="chapter-position">{escape(project["position"])}</span>' if key == "education" else ""
    name, separator, subtitle = project["title"].partition(" · ")
    heading = escape(name)
    if separator:
        heading += f'<span class="join"> · </span><span class="subtitle">{escape(subtitle)}</span>'
    title = f"""<h1 class="chapter-title" id="chapter-title">{heading}</h1>
      <p class="chapter-meta"><a class="mobile-author" href="{base}#profile" aria-label="유승원 프로필">유승원</a>{position}<span>{escape(project["type"])}</span><span>{escape(project["period"])}</span></p>"""
    intro = f'<p class="case-intro">{escape(project["intro"])}</p>'
    if key == "haewang":
        opening = fishing_tour(project, base, title)
    elif key == "education":
        opening = f"""{title}{intro}{cms_opening(project)}
          <dl class="case-ownership">
            <div><dt>직접 개발</dt><dd>{escape(project["role"])}</dd></div>
            <div><dt>팀 운영</dt><dd>{escape(project["collaboration"])} <a href="#delivery">재배포 장애 해결 ↓</a></dd></div>
          </dl>"""
    elif key == "blog":
        opening = f"""{title}
          {intro}
          <div class="haru-cover">
            <div class="chapter-media">{evidence(project, base=base, eager=True)}</div>
            {copy_check(project)}
          </div>"""
    elif key == "character":
        opening = f"""{title}{intro}
          <p class="fieldwork-line"><strong>MWC26 현장 시연</strong> {escape(project["fieldwork"])}</p>
          {character_dialogue(project)}"""
    elif key == "handoff":
        ticket = next(screen for screen in project["screens"] if screen[0] == "ticket")
        opening = f"""{title}{intro}
          <div class="handoff-opening">
          {handoff_example()}
          <figure class="chapter-media ticket-preview">
            {ieum_screen(ticket, base, eager=True)}
            <figcaption>이음 실행 화면 · 예시 데이터
              <button type="button" class="zoom-hint" hidden>크게 보기</button>
            </figcaption>
          </figure>
          </div>
          <p class="story-note">{escape(project["role"])} <a class="story-link" href="#changes">인계 전후 비교</a></p>"""
    elif key == "autolabel":
        opening = f"""{title}{intro}
          <div class="review-opening">
            <div class="chapter-media">{review_workspace(project, base)}</div>
            <div class="review-decision">
              <p>{escape(project["role"])}</p>
              {search_cost(project["study"])}
              <nav class="evidence-paths" aria-label="모델 평가 사례">
              <a class="story-link" href="#verification">누락과 오탐</a>
              <a class="story-link" href="#replacement">모델 교체 판단</a>
              <a class="story-link" href="#search-trial">검색 실험</a>
              </nav>
            </div>
          </div>"""
    else:
        opening = f"""{title}{intro}
          <div class="report-opening">
            <div class="chapter-media">{evidence(project, base=base, eager=True)}</div>
            <div>{case_figure(project, base)}
              <a class="story-link" href="#problem">낙상 판단 기준</a>
            </div>
          </div><p class="story-note">{escape(project["role"])}</p>"""
    stack_label = "작업 방식" if key == "character" else "사용 기술"
    actions = "".join(
        f'<a href="{escape(url)}">{escape(label)} {ARROW}</a>'
        for label, url in project.get("links", []) if label in project.get("lead_links", [])
    )
    sources = f'<nav class="case-evidence-links" aria-label="대표 공개 자료">{actions}</nav>' if actions else ""
    return f"""
      <header class="folio-page chapter-opener" id="overview">
        <div class="chapter-running-head">
          <a class="case-return" href="{overview_href(f'preview-{key}', base=base)}">← 프로젝트 목록</a>
        </div>
        {opening}
        <div class="case-stack"><h2>{stack_label}</h2>{tags(project, stack_label)}</div>
        {sources}
      </header>
    """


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
        <div class="chapter-media">{evidence(project, base=base)}</div>
        <div>
          <h3 class="voice-title" id="voice">캐릭터의 목소리 만들기</h3>
          <ul class="voice-design" role="list">{stages}</ul>
        </div>
      </div>"""


def query_comparison():
    windows = "".join(f"<span>{days}일</span>" for days in WINDOWS)
    panels = []
    for calls, detail in [(4, "시작일만 바꿔 기간마다 같은 방문 기록을 읽었습니다."),
                          (1, "기기와 방문자별로 마지막 방문일을 구하고 네 시작일과 비교했습니다.")]:
        panels.append(f"""<div class="query-count">
            <p>기기별 집계 <b>{calls}회</b></p>
            <div><div class="periods">{windows}</div><p>{detail}</p></div>
          </div>""")
    return case_choices("query-plan", "CMS 방문 통계 · 기기별 조회 횟수",
                        ["기존 조회", "통합 조회"], panels, selected=1)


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
        return f"""<ol class="query-route" id="mapper" aria-label="기기별 순방문자 집계 과정">{stages}</ol>
          <div id="query">
            {query_comparison()}
            {visit_demo()}
          </div>
          <aside class="overall-count"><h3>전체 순방문자 집계도 바꾼 이유</h3>
            <p class="case-prose">{escape(project["overall_query"])}</p>
          </aside>"""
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
          <p>같은 PostgreSQL 테스트 데이터에서 조건별로 5회씩 예열했습니다. 캐시를 갱신하는 요청은 약 220ms가 걸렸습니다.</p>
        </figure>"""
    if key == "blog":
        return f"""{case_flow(project, base)}
          <div class="publish-desk">
            <div>
              <h3>새 글과 보완 원고를 한 화면에서</h3>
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
    run = next(r for r in json.loads(PCB_RESULTS)["runs"] if r["tta"] and r["conf"] == 0.10)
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
          <h3 id="comparison-title">{escape(comparison["title"])}</h3>
          <p>{escape(comparison["context"])}</p>
        </figcaption>
        <details><summary>세 설정의 수치 한눈에 보기</summary>
        <table aria-labelledby="comparison-title">
          <thead><tr><th scope="col">설정</th><th scope="col">정밀도</th><th scope="col">재현율</th><th scope="col">검수 후보</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
        </details>
        <p>{escape(comparison["note"])}</p>
        <a class="chapter-proof-link" href="../../assets/deeppcb-results.json">설정별·결함별 평가 기록 (JSON) {ARROW}</a>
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
    return f"""<section id="review" class="review-example" aria-labelledby="review-title">
          <header class="case-section-heading">
            <p>팀원 PR 검토</p>
            <h3 id="review-title">{escape(review["title"])}</h3>
          </header>
          <p class="case-prose">{escape(review["intro"])}</p>
          {conflict_demo()}
          <div class="review-issues">{items}</div>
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
        return f"""<div class="recheck"><h3>말투를 고친 뒤 다른 답변도 달라졌을까?</h3>
            <div><p>{escape(project["retest"])}</p>
            <a class="chapter-proof-link" href="#dialogue">가상 예시에서 말투 비교하기 ↑</a></div>
          </div>
          <dl class="voice-criteria">{rows}</dl>"""
    findings = "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(outcome)}</dd></div>'
        for label, outcome in project["checks"]
    )
    results = f'<dl class="case-findings">{findings}</dl>'
    if project["id"] == "blog":
        return results + f'<a class="story-link" href="#copy-check">수치 검증 예시와 테스트 코드 ↑</a><br><a class="story-link" href="{escape(project["qa_source"])}">11월 23일자 원고 검수 기록 {ARROW}</a>'
    if project["id"] == "autolabel":
        return f"""<section id="replacement" class="case-study" aria-labelledby="replace-title">
          <header class="case-section-heading">
            <p>재학습 모델 비교와 검증 기준</p>
            <h3 id="replace-title">새 모델로 교체하기 전에 무엇을 확인했나?</h3>
          </header>
          {results}
        </section>"""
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


def change_focus():
    return case_choices("pin-diff", "개선 후 화면에서 변경 위치 찾기",
        ["화살표 삭제", "네모 범위 확대"], [
            "<p>도움말 버튼을 가리키던 화살표가 사라졌습니다. 버튼 자체를 삭제할지는 티켓의 완료 조건에서 확인합니다.</p>",
            "<p>이메일 입력란을 감싼 네모의 범위가 넓어졌습니다. 수정할 영역을 다시 찾지 않도록 해당 표시로 연결했습니다.</p>",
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
        evidence = f'<div class="change-pair">{screens}</div>{change_focus()}'
    else:
        evidence = trial_table(study, show_default=True)
    followup = ""
    if trial := study.get("followup"):
        followup = f"""<details class="service-checks" id="search-history" open>
            <summary>{escape(trial["title"])}</summary>
            <p class="case-prose">{escape(trial["intro"])}</p>
            {trial_table(trial)}
            <p class="case-prose">{escape(trial["decision"])}</p>
            <p class="evidence-note">{escape(trial["note"])}</p>
          </details>"""
    return f"""<section class="case-study" id="{anchor}" aria-labelledby="{anchor}-title">
          <header class="case-section-heading">
            <p>{escape(study["label"])}</p>
            <h3 id="{anchor}-title">{escape(study["title"])}</h3>
          </header>
          <p class="case-prose">{escape(study["intro"])}</p>
          {evidence}
          <p class="case-prose">{escape(study["decision"])}</p>
          <p class="evidence-note">{escape(study["note"])}</p>
          {followup}
        </section>"""


def delivery_section(project):
    decisions = "".join(f'<li><h3>{escape(label)}</h3><p>{escape(text)}</p></li>'
                        for label, text in project["delivery"])
    return f"""<section id="delivery" class="chapter-spread" aria-labelledby="delivery-title">
        {section_heading("재배포 장애와 팀 운영", "CMS 재배포는 왜 중간에 멈췄을까?", "delivery-title")}
        <p class="case-prose">{escape(project["deployment_issue"])}</p>
        {case_choices("deploy-layout", "배포 작업 경로 · 구조 예시", ["수정 전", "수정 후"], [
            '<div class="path-diagram"><div>복사 대상<span>서비스 파일</span><span class="temporary">임시 작업 파일</span></div><strong>임시 파일도 복사 대상에 포함</strong></div>',
            '<div class="path-diagram"><div>복사 대상<span>서비스 파일</span></div><div>별도 작업 경로<span class="temporary">임시 작업 파일</span></div></div>'
        ], selected=1)}
        <ul class="spread-steps" role="list">{decisions}</ul>
      </section>"""


def haru_renewal(base):
    return f"""<section id="renewal" class="chapter-spread" aria-labelledby="renewal-title">
        {section_heading("하루의 생활연구소", "추천 링크를 모은 글에서 주제별 홈으로", "renewal-title")}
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
            <h3>읽던 글을 다시 찾는 방법</h3>
            <p>같은 브라우저에서 책갈피로 글을 다시 열 수 있습니다. 목차가 없고 소제목이 3~16개인 글에는 자동 목차를 붙였습니다.</p>
            <a class="story-link" href="https://won0322.tistory.com/">생활연구소 열기 {ARROW}</a>
          </div>
        </div>
      </section>"""


def render_chapter(project, *, base):
    example = labeling_example(project, base) if project["id"] == "autolabel" else ""
    implementation = "".join(
        f'<li><h3>{escape(title)}</h3><p>{escape(body)}</p></li>'
        for title, body in project["steps"]
    )
    if implementation:
        anchor = ' id="cache"' if project["id"] == "education" else ""
        implementation = f'<ul class="spread-steps" role="list"{anchor}>{implementation}</ul>'
    if project["id"] == "blog":
        implementation = case_choices("publishing", "예약 검수가 중단됐을 때", ["기존 방식", "개선 후"], [
            '<ol><li>AI 초안 작성</li><li>평소 쓰는 브라우저 연결 실패</li><li>검수 중단</li></ol><p>검수할 때마다 작업용 브라우저가 연결돼 있어야 했습니다.</p>',
            '<ol><li>초안 저장</li><li>전용 브라우저에서 재검사</li><li>직접 확인 후 발행</li></ol><p>검수에 실패하면 발행을 멈춥니다. 저장한 초안을 열어 실패한 단계부터 다시 시작합니다.</p>'
        ], selected=1) + implementation
    if project["id"] == "haewang":
        title, server, browser = project["deployment"]
        implementation += f"""<aside class="deployment" id="map-domain">
            <h3>{escape(title)}</h3><p>{escape(server)}</p><p>{escape(browser)}</p>
          </aside>"""
        implementation += f'<details class="service-checks"><summary>배포 환경과 저장소</summary><p class="case-prose">{escape(project["environment"])}</p></details>'
    result = ""
    if note := project.get("verification_note"):
        result += f'<p class="case-prose">{escape(note)}</p>'
    figure = result
    evidence = "" if project["id"] in ("character", "aivis") else (
        ieum_tour(project, base) if project["id"] == "handoff" else case_figure(project, base)
    )
    figure_section = "verification" if project["id"] == "education" else "problem"
    return f"""
      <article class="folio-chapter" aria-labelledby="chapter-title">
        {chapter_opener(project, base=base)}
        <section class="folio-page chapter-spread" id="problem" aria-labelledby="problem-title">
          <div class="chapter-argument">
            {section_heading("제작과 발행" if project["id"] == "blog" else "기획 의도" if project["id"] in ("handoff", "haewang") else "문제", project["challenge"], "problem-title")}
            <p class="case-prose">{escape(project["problem"])}</p>
          </div>
          {diagnostic_chart(project["diagnosis"]) if "diagnosis" in project else ""}
          {evidence if figure_section == "problem" else ""}
        </section>
        <section class="folio-page chapter-spread" id="implementation" aria-labelledby="implementation-title">
          <div class="chapter-argument">
            {section_heading("운영 문제" if project["id"] == "blog" else "구현과 판단", project["decision"], "implementation-title")}
            <p class="case-prose">{escape(project["design_reason"])}</p>
          </div>
          {case_flow(project, base) if project["id"] not in ("handoff", "blog") else ""}
          {example}{implementation}
          {project_study(project["study"], base) if project["id"] == "handoff" else ""}
          {review_example(project.get("review"))}
        </section>
        {haru_renewal(base) if project["id"] == "blog" else ""}
        <section class="folio-page chapter-spread" id="verification" aria-labelledby="verification-title">
          {section_heading("배포 모델 설정 비교 · DeepPCB 500장" if project["id"] == "autolabel" else "검증", project["verification_title"], "verification-title")}
          {evidence if figure_section == "verification" else ""}{figure}
          {'<div id="comparison">' + settings_example(project) + '</div>' if project["id"] == "autolabel" else ""}
          {comparison_table(project.get("comparison"))}
          {verification_checks(project)}
          {project_study(project["study"], base) if project["id"] == "autolabel" else ""}
          {search_demo() if project["id"] == "education" else ""}
        </section>
        {delivery_section(project) if project["id"] == "education" else ""}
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
    problem_label = {"education": "병목", "blog": "제작", "handoff": "기획", "haewang": "기획 의도"}.get(project_id, "문제")
    implementation_label = {"blog": "운영", "education": "구현"}.get(project_id, "구현")
    # The desktop margin can point to specific comparisons within long chapters.
    landmarks = {
        "education": [("query", "통계 쿼리"), ("review", "PR 검토")],
        "character": [("voice", "음성 제작")],
        "handoff": [("changes", "인계 전후")],
        "haewang": [("map-domain", "지도 배포")],
        "autolabel": [("comparison", "설정 비교"), ("replacement", "재학습 판단"), ("search-trial", "검색 실험")],
    }
    sublinks = "".join(
        f'<a class="case-landmark" href="#{target}">{label}</a>'
        for target, label in landmarks.get(project_id, [])
    )
    group = "work" if project_id in WORK_IDS else "other"
    # A reader who chose a subset should be able to stay in it.
    peers = [item for item in PROJECTS if (item["id"] in WORK_IDS) == (group == "work")]
    sibling = peers[(peers.index(project) + 1) % len(peers)]
    next_link = (
        f'<a class="next-case next-all" href="../{following["id"]}/"><span>다음 프로젝트</span><strong>{escape(following["title"])} {ARROW}</strong></a>'
        if following else ""
    )
    next_link += f'<a class="next-case" data-next="{group}" hidden href="../{sibling["id"]}/"><span>다음 {"실무" if group == "work" else "개인·팀"} 프로젝트</span><strong>{escape(sibling["title"])} {ARROW}</strong></a>'
    return page(f'{project["title"]} · 유승원', project["summary"], f"""
      <div class="folio-page case-layout">
        <nav class="case-jump" aria-label="사례 탐색">
          <a class="mobile-return" href="{base}#preview-{project_id}" aria-label="{escape(project["nav_title"])}에서 프로젝트 목록으로">← 목록</a>
          <strong class="case-name">{nav_title}</strong>
          <a href="#overview">개요</a>
          {'<a class="case-landmark" href="#dialogue">대화 비교</a>' if project_id == "character" else ""}
          <a href="#problem">{problem_label}</a>
          <a href="#implementation">{implementation_label}</a>
          {'<a href="#renewal"><span class="nav-prefix">홈&nbsp;</span>개편</a>' if project_id == "blog" else ""}
          {sublinks if project_id != "autolabel" else ""}
          <a href="#verification">검증</a>
          {'<a href="#delivery">배포</a>' if project_id == "education" else ""}
          {sublinks if project_id == "autolabel" else ""}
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
    cases = ROOT / "cases"
    cases.mkdir(exist_ok=True)
    write_page(ROOT / "index.html", homepage())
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
    for i, project in enumerate(PROJECTS):
        following = PROJECTS[i + 1] if i + 1 < len(PROJECTS) else None
        project_id = project["id"]
        case_dir = cases / project_id
        case_dir.mkdir(exist_ok=True)
        write_page(case_dir / "index.html", case_page(project, following))
        write_page(cases / f"{project_id}.html", page_redirect(
            f"{project_id}/", project["title"], path=f"cases/{project_id}/", base="../"
        ))


if __name__ == "__main__":
    main()
