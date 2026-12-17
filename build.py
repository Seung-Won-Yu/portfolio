from hashlib import sha256
from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
WORK_IDS = {"education", "character"}
# Use the first recorded work month. A later evaluation does not reset the date.
PROJECTS.sort(key=lambda item: item["period"][:7], reverse=True)
ROLE = "웹 백엔드 · AI 서비스 개발자"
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
    current_project = next((item for item in PROJECTS if item["id"] == Path(path).name), None)
    body_class = f"detail-page case-{Path(path).name}" if detail else "overview-page"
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
        <strong>SW</strong><span>웹 백엔드 · AI<span class="brand-long"> 서비스</span></span>
      </a>
      {f'<strong class="mobile-title">{escape(current_project["nav_title"])}</strong>' if current_project else ""}
      {f'<a class="mobile-return" href="{base}#preview-{Path(path).name}">← 프로젝트 목록</a>' if detail else ""}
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


def metric_summary(project):
    if "comparison" in project:
        rows = project["comparison"]["rows"]
        metrics = "".join(
            f'<div><dt>{name}</dt><dd>{escape(rows[0][column])} → {escape(rows[-1][column])}</dd></div>'
            for name, column in (("정밀도", 2), ("재현율", 3))
        )
        return f"""<div class="metric-summary">
          <p class="metric-label">{escape(project["metric_label"])}</p>
          <dl class="metric-pair">{metrics}</dl>
          <p class="metric-context">{escape(project["metric_detail"])}</p>
        </div>"""
    value, label, context = project["metric"]
    detail = project.get("metric_detail", context)
    metric_label = project.get("metric_label")
    heading = f'<p class="metric-label">{escape(metric_label)}</p>' if metric_label else ""
    return f"""<div class="metric-summary">
      {heading}
      <p class="metric-number"><strong>{escape(value)}</strong> <span>{escape(label)}</span></p>
      <p class="metric-context">{escape(detail)}</p>
    </div>"""


def sample_list(project):
    samples = project.get("evaluation_samples")
    if not samples:
        return ""
    return '<dl class="samples">' + "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>'
        for label, value in samples
    ) + "</dl>"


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
    title = "PORTFOLIO"
    return f"""
      <section class="folio-page folio-cover" id="cover" aria-labelledby="cover-title">
        <div class="cover-lockup">
          <h1 id="cover-title" lang="en" aria-label="{title}"><span>{title}</span></h1>
          <p><strong>유승원</strong><span>{ROLE}</span></p>
        </div>
        <a class="cover-feature" href="cases/education/#review">CMS 게시물 덮어쓰기 오류 해결 과정 {ARROW}</a>
        <a class="cover-scroll" href="#profile" aria-label="소개로 이동">
          <svg aria-hidden="true" width="24" height="36" viewBox="0 0 24 36" stroke="currentColor" stroke-width="1.6" fill="none">
            <path d="M12 3v28M4 23l8 8 8-8"/>
          </svg>
        </a>
      </section>
    """


def profile():
    return f"""
      <div id="profile">
        <section class="folio-page folio-about" aria-labelledby="about-title">
          <div class="identity">
            <h2 id="about-title">유승원</h2>
            <p class="about-role">{ROLE}</p>
          </div>
          <figure class="about-art">
            <img src="assets/profile-character.webp" alt="" width="768" height="768" loading="lazy" decoding="async">
            <figcaption lang="en" aria-hidden="true">Seung-Won Yu</figcaption>
          </figure>
          <div class="about-copy">
            <p>사용자가 겪은 문제를 직접 재현하고,<br>동료와 해결 과정을 나눕니다.</p>
            <p>이스트소프트에서 웹 백엔드를 개발합니다. 팀원의 코드를 검토하다 오래된 초안이 최신 글을 덮어쓰는 상황을 재현했습니다. 저장 로직을 고치고, 같은 문제가 다시 생기면 잡아낼 테스트를 남겼습니다.</p>
            <p>MWC26에서 AI 캐릭터를 시연할 때는 방문객의 첫 질문에 따라 설명 순서를 바꿨습니다. 반복해서 나온 질문은 팀과 공유했습니다. 지금은 새로 합류한 인턴이 개발에 적응하는 일도 돕습니다.</p>
            <div class="contact-links">
              {profile_link("이메일", EMAIL, f"mailto:{EMAIL}")}
              {profile_link("GitHub", GITHUB.removeprefix("https://github.com/"), GITHUB)}
            </div>
          </div>
        </section>
      </div>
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


# Each row explains the work up front. The disclosure links decisions to case sections.
CAPABILITIES = (
    ("웹 백엔드", (('education', '교육기관 CMS'),),
     "게시물 검색과 계정 관리 기능을 만들고, 기기별 방문 통계 조회를 4회에서 1회로 줄였습니다.",
     (
         ("Java", "java", "팀원 코드에서 오래된 초안이 최신 글을 덮어쓰는 오류를 찾아 고쳤습니다.", "education/#review"),
         ("Spring", "spring", "관리자 홈에서는 통계를 5분간 재사용하고, 상세 화면에서는 매번 새로 조회합니다.", "education/#cache"),
         ("MyBatis", None, "조회할 네 기간의 시작일을 목록으로 묶어 한 번에 전달했습니다.", "education/#mapper"),
         ("PostgreSQL", "postgresql", "네 기간의 종료일이 같아 기기별 마지막 방문일로 기간별 방문자 수를 계산했습니다.", "education/#query"),
     )),
    ("AI 대화·음성", (('character', '에스파·라이즈'),),
     "멤버별 말투와 반응을 예시 대화로 설계하고, 캐릭터마다 다른 목소리를 합성했습니다.",
     (
         ("프롬프트 설계", None, "금지 규칙을 늘려도 말투가 달라져, 캐릭터별로 쓸 표현과 말끝을 예시 문답에 담았습니다.", "character/#dialogue"),
         ("ElevenLabs", None, "동물 소리와 캐릭터 음색을 조합해 멤버별 성격에 어울리는 목소리를 만들었습니다.", "character/#sound-voice"),
         ("발음 설계", None, "에스파 캐릭터는 단어의 뜻 없이도 감정을 전하도록 여러 언어의 발음을 섞었습니다.", "character/#sound-wave"),
         ("응답 검수", None, "같은 질문을 다시 넣고, 의도에 맞게 답했는지와 캐릭터의 말투가 유지됐는지를 따로 봤습니다.", "character/#verification"),
     )),
    ("컴퓨터 비전", (('autolabel', 'AutoLabel'), ('aivis', 'AIVIS')),
     "사진에 라벨을 붙이는 도구를 만들고, 영상에서 작업자의 낙상을 감지했습니다.",
     (
         ("Python", "python", "AIVIS에서 작업자를 구분하고 보호구 미착용과 낙상을 감지하는 기능을 개발했습니다.", "aivis/#implementation"),
         ("YOLO11", None, "AutoLabel에서 승인한 라벨로 모델을 다시 학습하고 같은 사진으로 이전 모델과 비교했습니다.", "autolabel/#implementation"),
         ("SAM 3", None, "두 모델의 예측이 다른 물체부터 사람이 확인할 수 있도록 검수 순서를 정했습니다.", "autolabel/#implementation"),
         ("FastAPI", "fastapi", "검수 화면과 저장소를 연결하고 모델의 예측과 사람이 고친 결과를 따로 저장했습니다.", "autolabel/#implementation"),
     )),
    ("웹 화면·자동화", (('handoff', '이음'), ('haewang', '해왕'), ('blog', '생활연구소')),
     "인계 전후의 업무 조건을 비교하는 화면을 만들고, 블로그 글의 PC·모바일 검사를 자동화했습니다.",
     (
         ("React", "react", "인계 당시 합의한 조건과 현재 조건을 한 화면에 나란히 배치했습니다.", "handoff/#implementation"),
         ("TypeScript", "typescript", "해왕에서 일주일치 물때를 날짜별로 저장하고, 빠진 날만 다시 조회하도록 했습니다.", "haewang/#implementation"),
         ("GitHub Actions", "githubactions", "생활연구소의 글감 수집을 예약하고 검수한 원고를 GitHub Pages 발행 도구에 배포했습니다.", "blog/#implementation"),
         ("Playwright", "playwright", "블로그 초안을 PC와 모바일 너비로 열어 표와 코드가 잘리는지 확인했습니다.", "blog/#verification"),
     )),
)


def skills_section():
    rows = []
    for field, projects, summary, tools in CAPABILITIES:
        references = "".join(
            f'<a href="cases/{key}/">{escape(label)}</a>'
            for key, label in projects
        )
        names = []
        examples = []
        for name, icon, decision, path in tools:
            mark = tech_icon(icon) if icon else ""
            names.append(f'<li>{mark}{escape(name)}</li>')
            examples.append(f'<li><a href="cases/{path}"><strong>{escape(name)}</strong>'
                            f'<span>{escape(decision)}</span>{ARROW}</a></li>')
        rows.append(f"""
          <section class="capability">
            <header><h3>{escape(field)}</h3><p class="skill-index">{references}</p></header>
            <div class="capability-work">
              <p>{escape(summary)}</p>
              <ul role="list" aria-label="사용 기술과 작업 방식">{"".join(names)}</ul>
            </div>
            <details>
              <summary aria-label="{escape(field)} 적용 사례">적용 사례</summary>
              <ul role="list">{"".join(examples)}</ul>
            </details>
          </section>""")
    return f"""
        <section class="folio-page folio-stack" id="skills" aria-labelledby="skills-title">
          <h2 id="skills-title">기술 스택</h2>
          {"".join(rows)}
        </section>
    """


def experience():
    return f"""
      <div id="career" class="folio-page career-spread">
        <section aria-labelledby="career-title">
          <header>
            <h2 id="career-title">경력</h2>
            <p class="career-lead">이스트소프트</p>
          </header>
          <ol role="list">
            <li>
              <div class="career-heading">
                <h3><a href="cases/education/#delivery" aria-label="이스트랩 · 팀 운영과 서버 인계">이스트랩 {ARROW}</a></h3>
                <span class="career-date">2026.03 – 현재</span>
              </div>
              <p>교육기관 웹사이트·CMS 기획 및 개발 총괄 · 프리랜서</p>
              <p>PR 최종 승인 · 인턴 온보딩 · 개발팀 멘토링</p>
            </li>
            <li>
              <div class="career-heading">
                <h3><a href="cases/character/#dialogue" aria-label="본사 선행기술팀 · 에스파·라이즈 캐릭터별 말투 비교">본사 선행기술팀 {ARROW}</a></h3>
                <span class="career-date">2026.01 – 2026.03</span>
              </div>
              <p>에스파·라이즈 AI 캐릭터 · 프롬프트 엔지니어</p>
              <p>대화·음성 설계 및 검수 · <span>MWC26 현장 시연</span></p>
            </li>
          </ol>
        </section>
        <section aria-labelledby="training-title">
          <header>
            <h2 id="training-title">교육·수상</h2>
            <p class="career-lead awards-total"><span>대상 <b>2</b>회</span><span>최우수상 <b>1</b>회</span></p>
          </header>
          <ol role="list">
            <li>
              <div class="career-heading">
                <h3>인공지능사관학교 6기</h3>
                <span class="career-date">2025.06 – 2025.12</span>
              </div>
              <p>컴퓨터비전 과정 수료</p>
              <p class="career-awards"><span>광주광역시장상 <strong>대상</strong></span> <span>생성형 AI 온라인 해커톤 <strong>대상</strong></span></p>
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
        views = [f'<div class="ieum-shot" data-screen="인계 비교">{comparison}</div>']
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
    if "highlight" in project:
        work += f' <span>{escape(project["highlight"][1])}</span>'
    if compact:
        proof = ""
    elif key == "education":
        initial, optimized, cached = (ms for _, ms in project["benchmark"])
        proof = f"""<div class="work-proof">
            <div class="time-proof" aria-label="홈 응답 시간 비교">
              <span>기존 <b>{initial}<small>ms</small></b></span>
              <span>쿼리 2개 개선 <b>{optimized}<small>ms</small></b></span>
              <span>캐시 적중 <b>{cached}<small>ms</small></b></span>
            </div>
            <p class="work-conditions"><span>홈 응답 · 로컬 45만 건</span> <span>5회 예열 후 30회 측정한 중앙값</span></p>
          </div>"""
    else:
        result, context = project["listing_proof"]
        proof = f'<div class="work-proof"><strong>{escape(result)}</strong><p>{escape(context)}</p></div>'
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
          {switcher("work-filter", "프로젝트 유형 · 시작 월 기준 최신순", filters)}
        </header>
        <details class="project-index">
          <summary>프로젝트 바로가기</summary>
          <nav aria-label="프로젝트별 미리보기">{contents}</nav>
        </details>
        <ol class="work-list" id="featured-title">{"".join(entries)}</ol>
      </section>
    """


def homepage():
    description = f"{ROLE} 유승원의 포트폴리오. 교육기관 웹사이트와 CMS, 에스파·라이즈 AI 캐릭터, 컴퓨터비전 프로젝트를 소개합니다."
    sections = f'<div id="all-projects">{experience()}{skills_section()}{project_gallery()}</div>'
    return page(f"유승원 · {ROLE}", description, cover() + profile() + sections + screen_viewer())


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


def fishing_tour(project, base, title):
    screens = project["screens"]
    selected = 1
    captions = project["screen_captions"]
    panels = "".join(
        f'<div class="demo-panel" data-selection="{i}" data-screen="{escape(label)}" data-caption="{escape(captions[key])}">'
        f'{img(base, "haewang-" + key + ".png", alt, 390, 844, eager=i == selected)}</div>'
        for i, (key, label, alt) in enumerate(screens)
    )
    return f"""<div class="demo sea-tour chapter-media">
      <div class="sea-story">
        {title}
        <p class="case-intro">{escape(project["intro"])}</p>
        {service_link(project)}
        <p class="sea-proof">일주일치 물때 중 6일만 받아 왔다면 <a href="#implementation">빠진 하루만 다시 요청합니다.</a></p>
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
          <p class="measure-label">관리자 홈 응답 시간</p>
          <p class="measure-value">{initial}<small>ms</small> → <strong>{optimized}<small>ms</small></strong></p>
          <p class="measure-note">로컬 방문 기록 45만 건 · 5회 예열 후 30회 중앙값</p>
          <p>{escape(project["role"])} 캐시가 적중하면 {cached}ms가 걸렸습니다.</p>
          <a class="story-link" href="#query">기간별 집계와 SQL 보기</a>
          <p>{escape(project["collaboration"])}</p>
          <a class="story-link" href="#review">초안 충돌 수정 전후 비교</a>
        </div>
        {education_screens()}
      </div>"""


def chapter_opener(project, *, base):
    key = project["id"]
    position = f'<span class="chapter-position">{escape(project["position"])}</span>' if key == "education" else ""
    title = f"""<h1 class="chapter-title" id="chapter-title">{escape(project["title"])}</h1>
      <p class="chapter-meta">{position}<span>{escape(project["type"])}</span><span>{escape(project["period"])}</span></p>"""
    intro = f'<p class="case-intro">{escape(project["intro"])}</p>'
    if key == "haewang":
        opening = fishing_tour(project, base, title)
    elif key == "education":
        opening = title + intro + '<a class="story-link" href="#delivery">팀 운영과 서버 인계 과정</a>' + cms_opening(project)
    elif key == "blog":
        opening = f"""{title}
          <p class="haru-title"><strong>{escape(project["lead"])}</strong></p>
          {intro}
          <div class="chapter-media haru-cover">{evidence(project, base=base, eager=True)}</div>"""
    elif key == "character":
        opening = title + intro + character_dialogue(project)
    elif key == "handoff":
        ticket = next(screen for screen in project["screens"] if screen[0] == "ticket")
        opening = f"""{title}{intro}
          <figure class="chapter-media ticket-preview">
            {ieum_screen(ticket, base, eager=True)}
            <figcaption>인계 전후의 완료 조건 · 예시 데이터
              <button type="button" class="zoom-hint" hidden>크게 보기</button>
            </figcaption>
          </figure>
          <p class="story-note">{escape(project["role"])} <a class="story-link" href="#changes">인계 전후 비교</a></p>"""
    elif key == "autolabel":
        opening = f"""{title}{intro}
          <div class="review-opening">
            <div class="chapter-media">{review_workspace(project, base)}</div>
            <div><p>{escape(project["role"])}</p>
              <p class="measure-label">서명 이미지 20장 자동 검수</p>
              <p>맞춤 검색으로 직접 그린 박스는 2개 줄었지만 대기 시간은 16.33초 늘었습니다. 대기가 짧은 기존 검색을 기본값으로 유지했습니다.</p>
              <a class="story-link" href="#search-trial">두 검색 방식 비교</a>
            </div>
          </div>"""
    else:
        result, context = project["listing_proof"]
        opening = f"""{title}{intro}
          <div class="report-opening">
            <div class="chapter-media">{evidence(project, base=base, eager=True)}</div>
            <div>
              <p>{escape(project["role"])}</p>
              <p class="report-result">{escape(result)}</p>
              <p>{escape(context)}</p>
            </div>
          </div>"""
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
            </dl>
          </div>""")
    return f"""
        <figure class="dialogue demo" id="dialogue">
          <figcaption id="dialogue-calm">상황이 바뀌어도 남는 말투 <span>{escape(example["note"])}</span></figcaption>
          <div class="dialogue-controls">
            {switcher("scene", "상황", [scene["label"] for scene in scenes])}
            {switcher("persona", "말투", personas)}
          </div>
          <div aria-live="polite" aria-atomic="true">{"".join(replies)}</div>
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
          <p class="field-note">{escape(project["fieldwork"])}</p>
        </div>
      </div>"""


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
        <figure class="study demo visit-demo" id="query">
          <figcaption>한 번의 조회로 얻은 네 기간의 결과 <span>가상 데이터 · 기기별 순방문자</span></figcaption>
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
    if project["id"] == "character":
        return character_voice(project, base)
    if project["id"] == "education":
        stages = "".join(
            f'<li><span>{escape(label)}</span><strong>{escape(title)}</strong><p>{escape(body)}</p></li>'
            for label, title, body in project["route"]
        )
        return f"""<ol class="query-route" id="mapper" aria-label="기기별 순방문자 집계 과정">{stages}</ol>
          {visit_demo()}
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
        return """<p class="story-note">‘이 구간으로 계획’을 누르면 장소와 날짜, 시작·종료 시각이 채워집니다. 낚시를 마친 뒤에는 잡은 어종과 사진을 계획과 구분해 남길 수 있습니다.</p>"""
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
          <figcaption>낙상 후보의 지속 시간 <span>판정 예시 · 세로선은 1초 기준</span></figcaption>
          <div class="pose-row">
            <svg viewBox="0 0 72 56" aria-hidden="true">
              <path d="M7 50H65M21 47L24 30L20 18L42 20L47 34M20 18L34 31L33 47"/>
              <circle cx="51" cy="21" r="5"/></svg>
            <div><strong>잠깐 숙였다가 일어남</strong><span>1초 전에 후보 상태 해제</span>
            <div class="trace" aria-hidden="true"></div></div>
            <b>시간 초기화</b>
          </div>
          <div class="pose-row sustained">
            <svg viewBox="0 0 72 56" aria-hidden="true">
              <path d="M7 50H65M8 43L19 36L31 41L49 39L39 45M31 41L19 43L8 39"/>
              <circle cx="58" cy="40" r="5"/></svg>
            <div><strong>낙상 후보 자세 유지</strong><span>1초 이상 연속 감지</span>
            <div class="trace" aria-hidden="true"></div></div>
            <b>낙상 판정</b>
          </div>
        </figure>"""
    if key == "education":
        peak = max(ms for _, ms in project["benchmark"])
        bars = "".join(
            f'<li><span>{escape(label)}</span><i aria-hidden="true" style="--ratio:{ms / peak:.2%}"></i><b>{ms}ms</b></li>'
            for label, ms in project["benchmark"]
        )
        initial, optimized, cached = (ms for _, ms in project["benchmark"])
        return f"""<div class="speed-result">
          <p><span>{initial}<small>ms</small></span> → <b>{optimized}<small>ms</small></b></p>
          <div>기기별 집계와 전체 순방문자 집계를 함께 바꾼 결과입니다. 홈 캐시가 적중한 경우에는 {cached}ms가 걸렸습니다.</div>
        </div>
        <figure class="study edu-speed">
          <figcaption>관리자 홈 응답 시간 재측정 <span>로컬 · 방문 기록 45만 건 · 30회 중앙값</span></figcaption>
          <ul role="list">{bars}</ul>
          <p>같은 PostgreSQL 테스트 데이터에서 조건별로 5회씩 예열했습니다. 캐시를 갱신하는 요청은 약 220ms가 걸렸습니다.</p>
        </figure>"""
    if key == "blog":
        return f"""{case_flow(project, base)}
          <div class="publish-desk">
            <div>
              <h3>새 글과 보완 원고를 한 화면에서</h3>
              <p>12월 16일에는 아이클라우드 사진 삭제에 관한 새 글과 애플 로그인 이메일 오류를 다룬 보완 원고를 준비했습니다. 보완할 글에는 원문 링크를 붙여 같은 질문에 답하는 글이 두 편 생기지 않도록 했습니다.</p>
              <p>도구에서 제목과 이미지, 본문을 확인하고 제가 직접 발행합니다. 발행 후에는 검색어별 노출과 클릭을 보고 보완할 글을 고릅니다.</p>
              <a class="story-link" href="{escape(project["links"][1][1])}">발행 준비 도구 열기 {ARROW}</a>
            </div>
            <figure class="chapter-media evidence">
              <div class="evidence-media" data-screen="날짜별 원고와 본문 미리보기">
                {img(base, "haru-publish.jpg", "12월 16일 새 글과 보완 원고를 구분한 목록, 이미지 네 장과 본문 미리보기", 1265, 850)}
              </div>
              <figcaption>원고함 101건 · 12월 17일 확인 <button type="button" class="zoom-hint" hidden>크게 보기</button></figcaption>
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
    return f"""<figure class="case-comparison" id="comparison" aria-labelledby="comparison-title">
        <figcaption>
          <h3 id="comparison-title">{escape(comparison["title"])}</h3>
          <p>{escape(comparison["context"])}</p>
        </figcaption>
        <table aria-labelledby="comparison-title">
          <thead><tr><th scope="col">설정</th><th scope="col">정밀도</th><th scope="col">재현율</th><th scope="col">검수 후보</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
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
          <p class="review-result"><b>회귀 테스트</b> {escape(review["result"])}</p>
          {conflict_demo()}
          <div class="review-issues">{items}</div>
          <p class="case-prose">{escape(review["team"])}</p>
        </section>"""


def diagnostic_chart(diagnosis, benchmark):
    initial, optimized, _ = (ms for _, ms in benchmark)
    total = diagnosis["total"]
    bars = "".join(
        f'<li><span>{escape(label)}</span><i aria-hidden="true" style="--ratio:{ms / total:.2%}"></i><b>약 {ms}ms</b></li>'
        for label, ms in diagnosis["queries"]
    )
    return f"""<figure class="study edu-speed query-cost">
          <figcaption>초기 점검 · 홈 응답 {total}ms <span>로컬 테스트 · 90일간 방문 기록 45만 건</span></figcaption>
          <ul role="list">{bars}</ul>
          <p>초기 점검에서 약 4분의 3을 차지한 기기별 집계부터 살펴봤습니다. <a href="#verification">개선 전후 비교</a>는 같은 데이터로 5회씩 예열한 뒤 30회 측정했습니다. 이때 홈 응답 시간의 중앙값은 {initial}ms에서 {optimized}ms로 줄었습니다.</p>
        </figure>"""


def verification_checks(project):
    if project["id"] == "character":
        rows = "".join(
            f'<div><dt><span>{escape(label)}</span>{escape(question)}</dt><dd>{escape(action)}</dd></div>'
            for label, question, action in project["checks"]
        )
        return f"""<div class="recheck"><h3>의도는 맞았지만 멤버 특유의 말끝이 사라졌습니다.</h3>
            <div><p>{escape(project["retest"])}</p>
            <a class="chapter-proof-link" href="#dialogue">가상 예시에서 말투 비교하기 ↑</a></div>
          </div>
          <dl class="voice-criteria">{rows}</dl>"""
    result_label = "확인 결과" if project["id"] in {"education", "handoff", "haewang"} else "확인 사항"
    checks = [
        f"""<li>
          <h3>{escape(title)}</h3>
          <dl>
            <div><dt>{escape(project.get("check_labels", {}).get(title, "검증 방법"))}</dt><dd>{escape(method)}</dd></div>
            <div><dt>{escape(result_label)}</dt><dd>{escape(observation)}</dd></div>
          </dl>
        </li>"""
        for title, method, observation in project["checks"]
    ]

    def checklist(items):
        return f'<ul class="spread-checks" role="list">{"".join(items)}</ul>'

    if project["id"] == "education":
        return f"""{checklist(checks[:2])}
          <div class="pr-check"><a href="#review">PR 검토와 회귀 테스트 {ARROW}</a>
            <p>{escape(project["review"]["result"])}</p></div>
          <details class="service-checks">
            <summary>추가 검증 · 방문자 화면, 게시물 검색, 계정 제한</summary>
            {checklist(checks[2:])}
          </details>"""
    if project["id"] in ("haewang", "handoff") and len(checks) > 1:
        primary = 1
        rest = checks[:primary] + checks[primary + 1:]
        label = " · ".join(item[0] for i, item in enumerate(project["checks"]) if i != primary)
        return f"""{checklist([checks[primary]])}
          <details class="service-checks"><summary>추가 검증 · {escape(label)}</summary>
            {checklist(rest)}
          </details>"""
    return checklist(checks)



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
        evidence = f'<div class="change-pair">{screens}</div>'
    else:
        evidence = trial_table(study, show_default=True)
    followup = ""
    if trial := study.get("followup"):
        followup = f"""<details class="service-checks">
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
        {section_heading("팀 운영과 서버 인계", "지원자의 질문에서 시작해 운영자가 쓸 배포판까지", "delivery-title")}
        <p class="case-prose">9월 11일에 첫 요구사항을 정리했습니다. 10월 6일 첫 커밋부터 12월 15일 서버 인계까지 71일이 걸렸습니다. 인계 당시에는 일반 공개 전이었습니다.</p>
        <dl class="delivery-facts">
          <div><dt>팀 전체 병합 PR</dt><dd>790건</dd></div>
          <div><dt>리허설 재배포 통과</dt><dd>5회</dd></div>
          <div><dt>운영·인계 문서</dt><dd>4종</dd></div>
        </dl>
        <p class="evidence-note">10월 20일 저장소 통합부터 12월 15일 인계까지 팀이 병합한 PR입니다. 문서 변경과 AI 도구를 활용한 작업도 포함됩니다.</p>
        <ul class="spread-steps" role="list">{decisions}</ul>
        <details class="service-checks">
          <summary>개발팀 없이도 배포할 수 있도록 준비한 자료</summary>
          <p class="case-prose">공개 사이트는 Node.js로 HTML을 생성하고, CMS는 Spring Framework 기반 WAR로 패키징했습니다. 설치 전에 배포 파일의 무결성을 확인하고, DB 구조가 바뀌면 담당자의 승인을 기다리도록 했습니다. 배포판과 함께 인수인계서, 서버 인계 안내, 운영자 매뉴얼, CMS 사용 매뉴얼을 전달했습니다.</p>
        </details>
      </section>"""


def haru_renewal(base):
    return f"""<section id="renewal" class="chapter-spread" aria-labelledby="renewal-title">
        {section_heading("하루의 생활연구소", "독자가 해결하려는 일에 맞춰 첫 화면을 바꿨습니다", "renewal-title")}
        <p class="case-prose">예전에는 안내 글에 추천 링크를 모았습니다. 개편한 홈에서는 생활비 절약, 생활 정보, 디지털 생활, 똑똑한 소비, 업무 효율로 글을 나누고 첫 화면에서 관련 글을 이어 볼 수 있게 했습니다.</p>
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
            <p>공유기 위의 고양이처럼 글마다 주제를 보여주는 그림을 골랐습니다. 작은 목록에서도 그림의 중심이 남도록 표지 규격과 글자 크기, 여백을 디자인 시스템에 정리했습니다.</p>
            <h3>읽던 글을 다시 찾는 방법</h3>
            <p>제목을 기억하면 검색하고, 저장한 글은 같은 브라우저의 책갈피에서 다시 열 수 있습니다. 목차가 없는 글은 소제목이 3~16개일 때만 목차를 자동으로 붙였습니다.</p>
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
    if project["id"] == "haewang":
        implementation += f'<details class="service-checks"><summary>배포 환경과 저장소</summary><p class="case-prose">{escape(project["environment"])}</p></details>'
    result = ""
    if "metric" in project or "comparison" in project:
        result += metric_summary(project)
    result += sample_list(project)
    if project["id"] == "handoff":
        result += f'<p class="evidence-note">{escape(project["listing_proof"][1])}</p>'
    if note := project.get("verification_note"):
        result += f'<p class="evidence-note">{escape(note)}</p>'
    figure = f'<div class="result-panel">{result}</div>' if result else ""
    evidence = "" if project["id"] == "character" else (
        ieum_tour(project, base) if project["id"] == "handoff" else case_figure(project, base)
    )
    figure_section = "verification" if project["id"] == "education" else "problem"
    scope_rows = "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(detail)}</dd></div>'
        for label, detail in project.get("scope", [])
    )
    scope = f'<dl class="case-scope">{scope_rows}</dl>' if scope_rows else ""
    return f"""
      <article class="folio-chapter" aria-labelledby="chapter-title">
        {chapter_opener(project, base=base)}
        {delivery_section(project) if project["id"] == "education" else ""}
        <section class="folio-page chapter-spread" id="problem" aria-labelledby="problem-title">
          {section_heading("제작과 발행" if project["id"] == "blog" else "기획 의도" if project["id"] in ("handoff", "haewang") else "문제", project["challenge"], "problem-title")}
          <p class="case-prose">{escape(project["problem"])}</p>
          {diagnostic_chart(project["diagnosis"], project["benchmark"]) if "diagnosis" in project else ""}
          {evidence if figure_section == "problem" else ""}
        </section>
        <section class="folio-page chapter-spread" id="implementation" aria-labelledby="implementation-title">
          {section_heading("운영 문제" if project["id"] == "blog" else "구현과 판단", project["decision"], "implementation-title")}
          <p class="case-prose">{escape(project["design_reason"])}</p>
          {case_flow(project, base) if project["id"] not in ("handoff", "blog") else ""}
          {scope}
          {example}{implementation}
          {project_study(project["study"], base) if project["id"] == "handoff" else ""}
          {review_example(project.get("review"))}
        </section>
        {haru_renewal(base) if project["id"] == "blog" else ""}
        <section class="folio-page chapter-spread" id="verification" aria-labelledby="verification-title">
          {section_heading("검증", project["verification_title"], "verification-title")}
          {evidence if figure_section == "verification" else ""}{figure}
          {comparison_table(project.get("comparison"))}
          {verification_checks(project)}
          {'<a class="story-link" href="#renewal">모바일 개편 전후 비교 ↑</a>' if project["id"] == "blog" else ""}
          {project_study(project["study"], base) if project["id"] == "autolabel" else ""}
          {search_demo() if project["id"] == "education" else ""}
        </section>
      </article>
    """


def case_page(project, following):
    base = "../../"
    project_id = project["id"]
    sources = "".join(
        f'<li><a href="{escape(url)}">{escape(label)} {ARROW}</a></li>'
        for label, url in project.get("links", [])
    )
    source_section = (
        f'<section class="folio-page case-sources"><h2>공개 자료</h2><ul>{sources}</ul></section>'
        if sources else ""
    )
    problem_label = {"education": "병목", "blog": "제작", "handoff": "기획과 화면", "haewang": "기획 의도"}.get(project_id, "문제")
    implementation_label = {"blog": "운영", "education": "구현"}.get(project_id, "구현과 판단")
    # The desktop margin can point to specific comparisons within long chapters.
    landmarks = {
        "education": [("query", "통계 쿼리"), ("review", "PR 검토")],
        "character": [("voice", "음성 제작")],
        "handoff": [("changes", "인계 전후")],
        "autolabel": [("comparison", "성능 비교"), ("search-trial", "검수 실험")],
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
          <strong class="case-name">{escape(project["nav_title"])}</strong>
          <a href="#overview">개요</a>
          {'<a class="case-landmark" href="#dialogue">대화 비교</a>' if project_id == "character" else ""}
          {'<a href="#delivery">팀 운영</a>' if project_id == "education" else ""}
          <a href="#problem">{problem_label}</a>
          <a href="#implementation">{implementation_label}</a>
          {'<a href="#renewal">홈 개편</a>' if project_id == "blog" else ""}
          {sublinks if project_id != "autolabel" else ""}
          <a href="#verification">검증</a>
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
