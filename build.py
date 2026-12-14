from hashlib import sha256
from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
FEATURED_IDS = ("education", "character", "autolabel")
PROJECT_BY_ID = {project["id"]: project for project in PROJECTS}
FEATURED_PROJECTS = [PROJECT_BY_ID[key] for key in FEATURED_IDS]
OTHER_PROJECTS = [PROJECT_BY_ID[key] for key in ("aivis", "handoff", "blog")]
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
    body_class = f"detail-page case-{Path(path).name}" if detail else "overview-page"
    menu = [
        f'<a href="{overview_href(section, base=base)}">{label}</a>'
        for section, label in (("profile", "프로필"), ("projects", "실무 프로젝트"), ("skills", "기술 스택"), ("personal", "개인·팀"))
    ]
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#ffffff">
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
      <nav aria-label="주 메뉴">
        {' '.join(menu)}
      </nav>
    </div>
  </header>
  <main id="main">{content}</main>
  <footer class="site-footer">
    <div class="wrap footer-row">
      <a class="footer-name" href="{base}#cover">{'포트폴리오 표지' if detail else '맨 위로 <span aria-hidden="true">↑</span>'}</a>
    </div>
  </footer>
</body>
</html>
"""


def tags(project, label):
    # Only link tools whose implementation is described in this case.
    destinations = {
        "education": {"Java": "review", "Spring": "cache", "MyBatis": "mapper", "PostgreSQL": "query"},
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
            for name, column in (("재현율", 3), ("정밀도", 2))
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


def verification_summary(project):
    if project["id"] == "education":
        initial, optimized, cached = (ms for _, ms in project["benchmark"])
        return f"""<span class="proof-label">홈 응답 · 로컬 45만 건 · 30회 중앙값</span>
                <span class="timing"><strong><span>쿼리 2개 개선</span> {initial}ms → {optimized}ms</strong>
                <span>캐시 적중 <b>{cached}ms</b></span></span>"""
    if project["id"] == "character":
        result, context = project["listing_proof"]
        return f'<span class="proof-label">{escape(context)}</span><strong>{escape(result)}</strong>'
    if "listing_proof" in project:
        result, context = project["listing_proof"]
    elif "metric" in project:
        value, metric, context = project["metric"]
        result = f"{value} {metric}"
    else:
        result, context = project["verification_title"], ""
    condition = f'<span class="proof-context">{escape(context)}</span>' if context else ""
    return f'<strong>{escape(result)}</strong> {condition}'


def sample_list(project):
    samples = project.get("evaluation_samples")
    if not samples:
        return ""
    return '<dl class="samples">' + "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>'
        for label, value in samples
    ) + "</dl>"


def education_screens(preview):
    """Anonymous illustrations. Never embed live site content or operational data."""
    visitor = """<div class="edu-screen edu-visitor" aria-hidden="true">
      <div class="edu-bar"><b>Campus</b><span>교육 소개　 수료생 이야기　 지원 안내</span></div>
      <div class="edu-banner">
        <strong>배움이 끝난 뒤,<br>어떤 길이 열렸을까?</strong>
        <svg viewBox="0 0 158 136" fill="none">
          <path d="M86 24v84M43 66h86M56 36l60 60m0-60L56 96" stroke="#d1ff54" stroke-width="20"/>
          <path d="M12 95 81 77l64 15-69 24z" fill="#fcb1de"/>
          <path d="M12 95v12l64 24v-15z" fill="#fb75c1"/>
          <path d="M76 116v15l69-26V92z" fill="#fff"/>
          <path d="m25 79 53-16 59 13-61 22z" fill="#6e94ff"/>
          <path d="M25 79v10l51 21V98z" fill="#325bfb"/>
          <path d="M76 98v12l61-22V76z" fill="#e4edff"/>
        </svg>
      </div>
      <div class="edu-menu"><span>수료 후기</span><span>인터뷰</span><span>팀 프로젝트</span></div>
    </div>"""
    admin = """<div class="edu-screen edu-admin" aria-hidden="true">
      <div class="edu-bar"><b>Campus CMS</b><span>운영 현황　　 게시물　　 계정 관리</span></div>
      <div class="edu-dash">
        <div class="edu-tasks"><b>확인할 일</b><span>임시저장</span><span>미게시 글</span><span>반영 대기</span></div>
        <div class="edu-graph"><b>방문 추이</b><small>예시 데이터</small>
          <svg viewBox="0 0 220 90" fill="none">
            <path d="M2 14h216M2 48h216M2 82h216" stroke="#dde6fa"/>
            <path d="M3 70 39 45 75 54 110 20 146 31 181 12 216 24V82H3Z" fill="#edf3ff"/>
            <path d="M3 70 39 45 75 54 110 20 146 31 181 12 216 24" stroke="#265df3" stroke-width="3"/>
            <circle cx="216" cy="24" r="4" fill="#265df3"/>
          </svg>
        </div>
      </div>
    </div>"""
    if preview:
        return f'<div class="edu-pair">{visitor}{admin}<span>화면 재구성</span></div>'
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


def evidence(project, *, base, eager=False, preview=False):
    name = project["id"]
    zoom = ""
    if name == "education":
        return education_screens(preview)
    elif name == "handoff":
        media = """<div class="concept-comparison">
          <p class="concept-label">기능 개념도 · 예시 데이터</p>
          <div><strong>인계 당시</strong><p>안내 문구 수정</p><p>PC 확인</p></div>
          <div><strong>변경 후</strong><p>안내 문구 수정</p><p>PC와 모바일 확인</p></div>
          <p>조건 변경 감지 <span aria-hidden="true">→</span> 담당자 알림 <span aria-hidden="true">→</span> 검토 완료</p>
        </div>"""
    elif name == "character":
        screens = []
        for filename, label, group in (("aespa-start.webp", "에스파", "aespa"), ("riize-start.webp", "라이즈", "RIIZE")):
            shot = img(base, filename, f"{label} 캐릭터 대화 공식 시작 화면", 780, 1424, eager=eager)
            screens.append(f'<div class="character-shot">{shot}<span>{group if preview else label}</span></div>')
        media = '<div class="paired">' + "".join(screens) + "</div>"
    else:
        images = {
            "autolabel": ("autolabel-review.webp", "AutoLabel 공개 데모의 검수 목록과 PCB 결함 후보 표시", 2120, 1382),
            "blog": ("tistory.jpg", "기술 블로그 발행 글의 대표 이미지와 본문 일부", 705, 558),
            "aivis": ("aivis-demo.webp", "AIVIS 팀 발표의 안전 점수, 주간 통계와 위험 이벤트 대시보드", 804, 486),
        }
        filename, alt, width, height = images[name]
        media = img(base, filename, alt, width, height, eager=eager)
        if not preview and name in {"autolabel", "aivis"}:
            zoom = f'<a class="evidence-zoom" href="{base}assets/{filename}">이미지 크게 보기 {ARROW}</a>'
    if preview:
        return media
    return f"""<figure class="evidence evidence-{name}">
      <div class="evidence-media">{media}</div>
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
        <div class="pcb-crop">{crop}</div>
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
      <figure class="review-before">{before}
        <figcaption>강아지는 한 마리인데 상자는 두 개입니다. Grounding DINO가 앞부분을 중복 검출했습니다.</figcaption>
      </figure>
      <figure class="review-after">{after}
        <figcaption>겹친 상자를 지우고 두 모델이 함께 찾은 강아지와 축구공만 하나씩 승인했습니다.</figcaption>
      </figure>
      <p>AI 생성 이미지에 두 모델을 적용했습니다. 빨간 ×는 검수자가 표시한 삭제 대상입니다.</p>
    </fieldset>"""


def iris():
    # A ring drawn with the same strokes at both portrait and display sizes.
    lines = "".join(
        f'<ellipse cx="50" cy="18" rx="9" ry="16" transform="rotate({angle} 50 50) rotate(38 50 18)"/>'
        for angle in range(0, 360, 10)
    )
    return f'<svg class="iris" viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="1.1" aria-hidden="true">{lines}</svg>'


def cover():
    return f"""
      <section class="folio-page folio-cover" id="cover" aria-labelledby="cover-title">
        <div class="cover-lockup">
          <h1 id="cover-title" lang="en" aria-label="Portfolio">PORTF<span class="lens" aria-hidden="true">{iris()}<svg class="cover-chart" viewBox="0 0 32 32" aria-hidden="true"><path d="M6 26V16m10 10V6m10 20V11" stroke="currentColor" stroke-width="6" stroke-linecap="round"/></svg>{tech_icon("dialog")}</span>LIO</h1>
          <p><strong>유승원</strong> {ROLE}</p>
          <nav class="cover-paths" aria-label="실무 사례 바로가기">
            <a href="cases/education/#implementation">CMS 통계 조회 4회 → 1회 {ARROW}</a>
            <a href="cases/character/#implementation">캐릭터별 말투 설계 {ARROW}</a>
          </nav>
        </div>
        <a class="cover-scroll" href="#profile" aria-label="소개로 이동"><span aria-hidden="true">↓</span></a>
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
          <figure class="about-art">{iris()}
            <img src="assets/profile-character.webp" alt="" width="768" height="768" loading="lazy" decoding="async">
          </figure>
          <div class="about-copy">
            <p>같은 일을 반복하다 보면, 어디까지 도구에 맡길 수 있을지 궁리하는 편입니다.</p>
            <p>이스트소프트에서 프리랜서로 <a href="cases/education/">교육기관 웹사이트와 CMS</a>를 만들고 있습니다. Java와 Spring으로 백엔드를 개발하고 팀원의 코드를 리뷰합니다.</p>
            <p><a href="cases/character/">에스파·라이즈 AI 캐릭터</a> 프로젝트에서는 멤버별 말투를 설계하고 목소리를 만들었습니다.</p>
            <div class="contact-links">
              {profile_link("이메일", EMAIL, f"mailto:{EMAIL}")}
              {profile_link("GitHub", GITHUB.removeprefix("https://github.com/"), GITHUB)}
            </div>
            <div class="intro-links">
              <a class="about-primary" href="#projects">실무 프로젝트 보기 <span aria-hidden="true">↓</span></a>
              <a href="#skills">기술 스택 <span aria-hidden="true">↓</span></a>
            </div>
          </div>
        </section>
      </div>
    """


def tech_icon(key):
    # Use the bundled Devicon marks for tools, line drawings for techniques.
    drawings = {
        "mapper": '<path d="m8 6-6 6 6 6m8-12 6 6-6 6m-2-15-4 18"/>',
        "voice": '<path stroke-width="4.5" stroke-linecap="butt" d="M7.5 2v20m9-20v20"/>',
        "dialog": '<path d="M5 17H3V4h18v13h-9l-6 4v-4M8 9h8m-8 4h5"/>',
        "check": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
        "wave": '<path d="M2 10v4m4-8v12m4-15v18m4-14v10m4-12v14m4-9v4"/>',
        "detect": '<path d="M3 8V3h5m8 0h5v5m0 8v5h-5m-8 0H3v-5"/><circle cx="12" cy="12" r="4"/>',
        "segment": '<path fill="currentColor" fill-opacity=".15" d="M4 14C0 9 5 3 11 4s10 0 10 6-4 11-10 10-4-4-7-6Z"/><path d="M8 8h1m3 8 4-6"/>',
    }
    if key not in drawings:
        return f'<img src="assets/devicon/{key}.svg" alt="" width="26" height="26" loading="lazy">'
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">{drawings[key]}</svg>'


# The skill list remains readable without JavaScript.
SKILL_CASES = {
    "java": ("education/#review", "오래된 초안이 최신 글을 덮어쓴 이유", "글은 예전 내용인데 기준 버전만 바뀌고 있었습니다. 게시본의 변경을 반영한 초안만 기준 버전을 갱신하도록 고쳤습니다."),
    "spring": ("education/#cache", "홈은 5분 캐시, 상세는 매번 조회", "홈에서는 할 일 목록을 빨리 보여주고, 상세에서는 운영자가 최신 통계를 확인할 수 있게 했습니다."),
    "mapper": ("education/#mapper", "시작일 네 개를 쿼리 하나에 전달", "시작일 네 개를 목록으로 넘겨 기간별 집계 열을 한 번의 조회로 받았습니다."),
    "postgresql": ("education/#query", "기기별 방문자 조회 4회 → 1회", "7일, 14일, 30일, 90일 모두 오늘이 마지막 날입니다. 기기별 마지막 방문일만 알면 네 기간을 한 번에 집계할 수 있습니다."),
    "voice": ("character/#sound-voice", "멤버의 성격을 담은 캐릭터 음색", "두 그룹의 캐릭터마다 동물 소리와 캐릭터 음색을 조합해 목소리를 만들었습니다."),
    "dialog": ("character/#dialogue", "금지어를 늘리다가 예시 문답으로 바꾼 이유", "피할 말만 정하면 캐릭터마다 어떻게 답할지 알기 어렵습니다. 같은 질문에 대한 반응과 말끝을 예시로 보여줬습니다."),
    "wave": ("character/#sound-wave", "말뜻 없이도 감정을 전하는 발음", "에스파 캐릭터는 여러 언어의 발음을 섞어 말뜻 없이 감정이 전해지도록 했습니다."),
    "check": ("character/#verification", "수정 전후 같은 질문으로 재검사", "예시 문답을 고친 뒤 문제가 있던 질문과 원래 잘 답하던 질문을 함께 다시 확인했습니다."),
    "python": ("autolabel/#implementation", "모델 예측과 수정 라벨 분리", "AutoLabel에서 모델의 원본 예측과 사람이 수정한 라벨을 분리해 저장했습니다."),
    "detect": ("autolabel/#implementation", "승인한 라벨로 모델 재학습", "승인한 라벨로 YOLO11을 다시 학습하고 같은 검증 사진에서 이전 모델과 비교했습니다."),
    "segment": ("autolabel/#implementation", "두 모델이 다르게 본 후보부터 검수", "AutoLabel에서 필요할 때 SAM 3를 함께 실행해 두 모델의 예측이 다른 후보부터 검수하도록 했습니다."),
    "fastapi": ("autolabel/#implementation", "검수 화면과 로컬 저장소 연결", "Mac에서 실행하는 라벨 검수 화면과 로컬 파일·SQLite 저장소를 API로 연결했습니다."),
    "react": ("handoff/#implementation", "인계 전후의 요구사항 비교", "협업 도구에서 업무를 넘길 때 합의한 조건과 현재 조건을 나란히 비교하는 화면을 만들었습니다."),
    "typescript": ("handoff/#implementation", "완료 조건이 달라진 티켓 선별", "협업 도구에서 인계 후 완료 조건이 달라진 티켓만 검토 목록에 표시했습니다."),
    "githubactions": ("blog/#implementation", "오래된 글감의 재사용 방지", "블로그 글감 수집과 초안 작성 과정을 자동화하고 당일 수집 결과가 없으면 이전 후보를 제외했습니다."),
    "playwright": ("blog/#verification", "발행 전 PC·모바일 화면 점검", "블로그 초안이 PC와 모바일 브라우저에서 어떻게 보이는지 발행 전에 점검했습니다."),
}


SKILL_DEFAULTS = {"backend": "postgresql", "voice": "dialog", "vision": "detect", "tools": "playwright"}


def skill_marks(key, items):
    marks = "".join(
        f'<li><label><input type="radio" name="skill-{key}" value="{icon}"{" checked" if icon == SKILL_DEFAULTS[key] else ""} hidden>'
        f'{tech_icon(icon)}<span>{escape(name)}</span></label></li>'
        for icon, name in items
    )
    return f'<ul class="stack-list" role="list">{marks}</ul>'


def skill_example(icon, name):
    path, title, description = SKILL_CASES[icon]
    return f"""<div class="demo-panel" data-selection="{icon}" hidden>
              <a href="cases/{path}"><span class="sr-only">{escape(name)} 적용 사례 · </span>
                <strong>{escape(title)}</strong>{ARROW}
              </a>
              <p>{escape(description)}</p>
            </div>"""


def skills_section():
    technologies = (
        ("backend", "웹 백엔드",
         (("java", "Java"), ("spring", "Spring"), ("mapper", "MyBatis"), ("postgresql", "PostgreSQL")),
         (("교육기관 웹사이트·CMS", "education"),)),
        ("voice", "AI 대화·음성",
         (("voice", "ElevenLabs"), ("dialog", "말투 설계"), ("wave", "발음 조합"), ("check", "응답 검수")),
         (("에스파·라이즈", "character"),)),
        ("vision", "컴퓨터비전",
         (("python", "Python"), ("detect", "YOLO11"), ("segment", "SAM 3"), ("fastapi", "FastAPI")),
         (("AutoLabel", "autolabel"), ("AIVIS", "aivis"))),
        ("tools", "웹 UI·자동화",
         (("react", "React"), ("typescript", "TypeScript"), ("githubactions", "GitHub Actions"), ("playwright", "Playwright")),
         (("협업 도구", "handoff"), ("블로그 자동화", "blog"))),
    )
    skills = []
    for key, label, tools, examples in technologies:
        links = "".join(f'<a href="cases/{case}/">{name} {ARROW}</a>' for name, case in examples)
        descriptions = "".join(skill_example(icon, name) for icon, name in tools)
        skills.append(f"""<section class="stack-group stack-{key}">
          <header><h4>{label}</h4><div class="stack-examples">{links}</div></header>
          <div class="skill-picker" role="radiogroup" aria-label="{label} 적용 사례">{skill_marks(key, tools)}</div>
          <div class="skill-uses" aria-live="polite" aria-atomic="true" hidden>{descriptions}</div>
        </section>""")
    return f"""
        <section class="folio-stack" id="skills" aria-labelledby="skills-title">
          <div class="folio-page">
            <header class="stack-heading">
              <h2 id="skills-title">기술 스택</h2>
              <p class="skill-hint" hidden>기술을 선택해 적용 사례를 비교해 보세요.</p>
            </header>
            <h3 class="stack-label">실무 프로젝트</h3>
            <div class="stack-columns stack-primary">{"".join(skills[:2])}</div>
            <h3 class="stack-label">개인·팀 프로젝트</h3>
            <div class="stack-columns stack-secondary">{"".join(skills[2:])}</div>
          </div>
        </section>
    """


def experience():
    return f"""
        <section class="folio-page folio-profile" aria-label="경험, 교육과 수상">
          <div class="profile-columns">
            <div class="profile-column">
              <h2>실무 경험</h2>
              <ul class="profile-record">
                <li>
                  <strong>이스트소프트 · 프리랜서</strong>
                  <span class="record-date">계약 기간 · 2026.03 – 현재</span>
                  <span>교육기관 웹페이지 개발</span>
                  <span>인턴 온보딩 · 개발팀 멘토링</span>
                  <a href="cases/education/">2026.10부터 웹 백엔드·통합 CMS 개발 {ARROW}</a>
                </li>
                <li>
                  <strong>이스트소프트 · 프롬프트 엔지니어</strong>
                  <span class="record-date">2026.01 – 2026.03</span>
                  <a href="cases/character/">에스파·라이즈 대화 설계·음성 제작 및 QA {ARROW}</a>
                </li>
              </ul>
            </div>
            <div class="profile-column">
              <h2>수상</h2>
              <ul class="profile-record">
                <li><strong>광주광역시장상 <em>대상</em></strong><span>인공지능사관학교 6기 수료식 · 2025.12</span></li>
                <li><strong>생성형 AI 온라인 해커톤 대상</strong><span>인공지능사관학교 · 2025</span></li>
                <li><strong>최종 프로젝트 최우수상</strong><span>스마트인재개발원 · 2024</span></li>
              </ul>
            </div>
            <div class="profile-column">
              <h2>교육</h2>
              <ul class="profile-record">
                <li><strong>인공지능사관학교 6기</strong><span>컴퓨터비전 과정</span><span class="record-date">2025.06 – 2025.12</span></li>
                <li><strong>스마트인재개발원</strong><span>데이터디자인 엔지니어 과정</span><span class="record-date">2024.07 – 2024.12</span></li>
              </ul>
            </div>
          </div>
        </section>
    """


def query_paths():
    paths = []
    for index, days in enumerate((7, 14, 30, 90)):
        y = 20 + index * 37
        # Scale the bend around each starting point. Both states share the same four paths.
        bend = 75.5 - y
        paths.append(f"""
          <g transform="translate(0 {y})">
            <text x="43" y="5" text-anchor="end">{days}일</text>
            <path d="M62 0 H94 C155 0 155 {bend} 219 {bend} H263" vector-effect="non-scaling-stroke"/>
            <circle cx="62" r="4"/>
            <circle cx="263" cy="{bend}" r="4" style="--offset: {-bend}px"/>
          </g>""")
    return f'<svg class="query-paths" viewBox="0 0 280 151" aria-hidden="true">{"".join(paths)}</svg>'


def query_sketch(combined):
    label = "마지막 방문일로 한 번에 집계" if combined else "기간마다 같은 기록을 조회"
    count = 1 if combined else 4
    return f"""<div class="query-sketch">
      <div><span>기기별 조회</span><strong>{count}<small>회</small></strong></div>
      <span class="sr-only">7일, 14일, 30일, 90일. {label}</span>
    </div>"""


def expression(calm):
    # Illustrative expressions for the two fictional voices.
    if calm:
        shape = "M14 72C-5 49 14 21 38 25C50-2 92 3 98 31C138 27 144 75 119 85C120 113 82 123 66 106C41 129 3 105 14 72Z"
        face = "M41 56q6 8 13 0m24 0q7 8 13 0M58 78q9 7 18-1"
    else:
        shape = "M66 4L79 24L103 9L101 35L132 32L115 56L137 71L109 78L117 106L88 96L79 121L60 102L36 117L34 91L6 95L20 72L1 55L28 47L16 21L47 29Z"
        face = "M43 58l6-6 6 6M78 56l6-6 6 6M53 73q16 24 31-2"
    return f"""<svg class="expression" viewBox="0 0 140 126" aria-hidden="true">
      <path d="{shape}" fill="currentColor"/>
      <path d="{face}" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""


def sample_reply(answer):
    intro, action, body, ending = map(escape, answer["reply"])
    return f'{intro}<mark>{action}</mark>{body}<mark>{ending}</mark>'


def work_visual(project, image):
    key = project["id"]
    if key == "autolabel":
        return f'<div class="work-visual work-visual-autolabel" aria-hidden="true">{image}</div>'
    if key == "education":
        labels = ["기존 조회", "통합 조회", "작업 화면"]
        views = [query_sketch(False), query_sketch(True)]
        initial = 1
        legend = "CMS 방문 통계 조회 방식과 화면"
    else:
        example = project["example"]
        scene = example["scenes"][0]
        labels = [*example["personas"], "작업 화면"]
        views = [
            f'<div class="quote-sketch"><span>가상 대화 예시</span><p>{escape(scene["question"])}</p>'
            f'<blockquote>{sample_reply(answer)}</blockquote>{expression(i)}</div>'
            for i, answer in enumerate(scene["answers"])
        ]
        legend = "가상 캐릭터별 답변 예시와 공식 화면"
        initial = 0
    views.append(f'<div class="work-visual work-visual-{key}">{image}</div>')
    panels = "".join(
        f'<div class="demo-panel" data-selection="{i}"{" hidden" if i != initial else ""}>{view}</div>'
        for i, view in enumerate(views)
    )
    return f"""<div class="demo work-study">
        {switcher("sample-" + key, legend, labels, initial)}
        <div class="work-stage" aria-live="polite" aria-atomic="true">{panels}{query_paths() if key == "education" else ""}</div>
      </div>"""


def project_card(project):
    key = project["id"]
    image = evidence(project, base="", eager=key == "character", preview=True)
    role = escape(project["listing_role"])
    if decision := project.get("listing_decision"):
        role = f'<b>{role}</b> {escape(decision)}'
    case_link = ""
    if "listing_case" in project:
        text, section = project["listing_case"]
        case_link = f'<a class="work-shortcut" href="cases/{key}/#{escape(section)}">{escape(text)} {ARROW}</a>'
    extra = ""
    if "highlight" in project:
        label, value = project["highlight"]
        extra = f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>'
    return f"""
      <li class="work-item work-item-{key}" id="preview-{key}">
        <div class="work-link">
          {work_visual(project, image)}
          <div class="work-copy">
            <div class="work-head" id="{key}-info">
              <p class="work-meta"><span>{escape(project.get("listing_position", project.get("position", project["type"])))}</span><span>{escape(project["period"])}</span></p>
              <h3 id="{key}-work-title">{escape(project["title"])}</h3>
              <p class="work-service">{escape(project["listing_service"])}</p>
            </div>
            <dl class="work-facts" id="{key}-facts">
              <div><dt>맡은 일</dt><dd>{role}</dd></div>
              {extra}
              <div><dt>검증</dt><dd>{verification_summary(project)}</dd></div>
            </dl>
            <div class="work-action">
              <a class="work-open" href="cases/{key}/" aria-labelledby="{key}-work-title {key}-open" aria-describedby="{key}-info {key}-facts">
                <span id="{key}-open">프로젝트 보기</span> <span class="arrow" aria-hidden="true">→</span>
              </a>
              {case_link}
            </div>
          </div>
        </div>
      </li>"""


def project_gallery():
    work = "".join(project_card(project) for project in FEATURED_PROJECTS if "position" in project)
    return f"""
      <section class="folio-page project-gallery" id="projects" aria-labelledby="projects-title">
        <h2 id="projects-title">실무 프로젝트 <span>이스트소프트</span></h2>
        <ul class="work-list" id="featured-title">{work}</ul>
        <a class="personal-jump" href="#personal">개인 프로젝트도 보기 <strong>AutoLabel</strong> <span aria-hidden="true">↓</span></a>
      </section>
      {experience()}
      {skills_section()}
      <section class="folio-page project-gallery" id="personal" aria-labelledby="personal-title">
        <h2 id="personal-title">대표 개인 프로젝트</h2>
        <ul class="work-list">{project_card(PROJECT_BY_ID["autolabel"])}</ul>
      </section>
    """


def archive():
    entries = "".join(
        f"""
          <li id="preview-{project['id']}">
            <a href="cases/{project['id']}/">
              <div><h3>{escape(project["title"])}</h3>
              <p>{escape(project["archive_role"])}</p></div>
              <span class="archive-meta">{escape(project["period"])}</span>
              {ARROW}
            </a>
          </li>"""
        for project in OTHER_PROJECTS
    )
    return f"""
      <section class="folio-page folio-archive" aria-labelledby="other-projects-title">
        <h2 id="other-projects-title">팀 프로젝트와 업무 도구</h2>
        <ul class="archive-list">{entries}</ul>
      </section>
    """


def homepage():
    description = f"{ROLE} 유승원의 포트폴리오. 교육기관 웹사이트와 CMS, 에스파·라이즈 AI 캐릭터, 컴퓨터비전 프로젝트를 소개합니다."
    work = f'<div id="all-projects">{project_gallery()}{archive()}</div>'
    return page(f"유승원 · {ROLE}", description, cover() + profile() + work)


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


def chapter_opener(project, *, base):
    project_id = project["id"]
    stack_label = "작업 방식" if project_id == "character" else "사용 기술"
    lead_links = set(project.get("lead_links", []))
    actions = "".join(
        f'<a href="{escape(url)}">{escape(label)} {ARROW}</a>'
        for label, url in project.get("links", [])
        if label in lead_links
    )
    if project.get("comparison"):
        actions += '<a href="#comparison">설정별 성능 비교 <span aria-hidden="true">↓</span></a>'
    source_actions = f'<nav class="case-evidence-links" aria-label="대표 공개 자료">{actions}</nav>' if actions else ""
    visual = review_workspace(project, base) if project_id == "autolabel" else evidence(project, base=base, eager=True)
    extra_facts = "".join(
        f'<div><dt>{label}</dt><dd>{escape(project[key])}</dd></div>'
        for key, label in (("environment", "실행 환경"), ("collaboration", "PR 검토"), ("fieldwork", "현장 시연"))
        if project.get(key)
    )
    jumps = [("해결 과정", "problem")]
    if project.get("review"):
        jumps = [("병목과 쿼리", "problem"), ("충돌 해결", "review")]
    elif project_id == "character":
        jumps = [("설계 과정", "implementation"), ("대화 예시", "dialogue")]
    jumps.append(("검증 근거", "verification"))
    jump_links = "".join(
        f'<a class="chapter-proof-link" href="#{target}">{label} <span aria-hidden="true">↓</span></a>'
        for label, target in jumps
    )
    period_label = "통합 CMS · " if project_id == "education" else ""
    position = f'<span class="chapter-position">{escape(project["position"])}</span>' if project_id == "education" else ""
    return f"""
      <header class="folio-page chapter-opener" id="overview">
        <a class="case-return" href="{overview_href(f'preview-{project_id}', base=base)}">← 프로젝트 목록</a>
        <h1 class="chapter-title" id="chapter-title">{escape(project["title"])}</h1>
        <p class="chapter-meta">{position}<span>{escape(project["type"])}</span><span>{period_label}{escape(project["period"])}</span></p>
        <p class="chapter-summary">{escape(project["summary"])}</p>
        <div class="chapter-preview">
          <div class="chapter-media">{visual}</div>
          <dl class="chapter-facts">
            <div><dt>{"직접 구현" if project_id == "education" else "맡은 일"}</dt><dd>{escape(project["role"] if extra_facts else project["listing_role"])}</dd></div>
            {extra_facts}
            <div>
              <dt>검증</dt>
              <dd>{verification_summary(project)}
                <span class="reader-links">{jump_links}</span></dd>
            </div>
          </dl>
        </div>
        <div class="case-stack"><h3>{stack_label}</h3>{tags(project, stack_label)}</div>
        {source_actions}
      </header>
    """


def switcher(name, legend, options, selected=0):
    controls = "".join(
        f'<label><input type="radio" name="{name}" value="{index}"{" checked" if index == selected else ""}>'
        f'<span>{escape(label)}</span></label>'
        for index, label in enumerate(options)
    )
    return f'<fieldset class="choice" hidden><legend>{escape(legend)}</legend><span class="axis-name" aria-hidden="true">{escape(legend)}</span><div class="choice-options">{controls}</div></fieldset>'


def character_design(project):
    example = project["example"]
    personas = example["personas"]
    scenes = example["scenes"]
    replies = []
    for scene_index, scene in enumerate(scenes):
        assert len(scene["answers"]) == len(personas)
        for i, answer in enumerate(scene["answers"]):
            replies.append(f"""
          <div class="demo-panel" data-selection="{scene_index}-{i}"{" hidden" if scene_index or i else ""}>
            <p class="dialogue-question">{tech_icon("dialog")}{escape(scene["question"])}</p>
            <dl class="responses">
              <div><dt>수정 전</dt><dd>{escape(scene["before"])}</dd></div>
              <div><dt>수정 후 · {escape(personas[i])}</dt>
                <dd>{expression(i)}{sample_reply(answer)}</dd></div>
            </dl>
            <dl class="dialogue-reason">
              <div><dt>질문 의도</dt><dd>{escape(scene["intent"])}</dd></div>
              <div><dt>말투 조정</dt><dd>{escape(answer["reason"])}</dd></div>
            </dl>
          </div>""")
    stages = "".join(
        f'<li><span class="stage-icon" aria-hidden="true">{tech_icon(icon)}</span>'
        f'<h4 id="sound-{icon}">{escape(title)}</h4><p>{escape(description)}</p></li>'
        for icon, (title, description) in zip(("wave", "voice"), project["voice_steps"])
    )
    return f"""
        <figure class="dialogue demo" id="dialogue">
          <figcaption id="dialogue-calm">상황이 바뀌어도 남는 말투 <span>{escape(example["note"])}</span></figcaption>
          <p class="dialogue-intro">같은 질문에 한 친구는 함께하자고 제안하고, 다른 친구는 작은 행동 하나를 짚어줍니다. 말투를 바꿔 강조한 표현을 비교해 보세요.</p>
          <div class="dialogue-controls">
            {switcher("scene", "상황", [scene["label"] for scene in scenes])}
            {switcher("persona", "말투", personas)}
          </div>
          <div aria-live="polite" aria-atomic="true">{"".join(replies)}</div>
        </figure>
        <h3 class="voice-title" id="voice">캐릭터의 목소리 만들기</h3>
        <ul class="voice-design" role="list">{stages}</ul>"""


def visit_demo():
    # Fictional records, including repeat visits and the same ID on two devices.
    visits = {"PC": {"A": [0, 3], "B": [7], "C": [30]},
              "모바일": {"A": [6], "D": [14], "E": [45]}}
    windows = (7, 14, 30, 90)
    totals = {device: [] for device in visits}
    panels = []
    for index, days in enumerate(windows):
        groups = []
        for device, people in visits.items():
            last_visit = {key: min(ages) for key, ages in people.items()}
            count = sum(age < days for age in last_visit.values())
            totals[device].append(count)
            chips = "".join(
                f'<li class="{"included" if age < days else "excluded"}">'
                f'<b>{person}</b> {f"{age}일 전" if age else "오늘"}'
                f'<span class="sr-only">{"포함" if age < days else "제외"}</span></li>'
                for person, age in last_visit.items()
            )
            groups.append(f'<div><h4>{device} <strong>{count}명</strong></h4><ul role="list">{chips}</ul></div>')
        panels.append(f"""<div class="demo-panel" data-selection="{index}"{" hidden" if days != 14 else ""}>
          <p>최근 {days}일 · 오늘부터 {days - 1}일 전까지 포함</p>
          <div class="visit-groups">{"".join(groups)}</div></div>""")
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
          <div class="visit-range" aria-hidden="true" style="--range: {14 / 90:.4f}"><span>89일 전</span><span>오늘</span></div>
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


def case_flow(project):
    if project["id"] == "character":
        return character_design(project)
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


def case_figure(project):
    """A worked example of the decision, separate from measured outcomes."""
    key = project["id"]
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
        return f"""<figure class="study edu-speed">
          <figcaption>관리자 홈 응답 시간 재측정 <span>로컬 · 방문 기록 45만 건 · 30회 중앙값</span></figcaption>
          <ul role="list">{bars}</ul>
          <p>초기 점검과 별도로 같은 PostgreSQL 테스트 데이터에서 조건별로 5회 예열했습니다. 기기별·전체 집계를 함께 개선한 결과이며, 캐시 갱신 요청은 약 220ms였습니다.</p>
        </figure>"""
    return branch_figure(project)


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


def branch_figure(project):
    lines = "".join(
        f'<div class="branch"><strong>{escape(test)}</strong><span>{escape(action)}</span><b>{escape(outcome)}</b></div>'
        for test, action, outcome in project["branches"]
    )
    return f'<figure class="study decision-tree"><figcaption>{escape(project["branch_title"])}</figcaption>{lines}</figure>'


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


def diagnostic_chart(diagnosis):
    total = diagnosis["total"]
    bars = "".join(
        f'<li><span>{escape(label)}</span><i aria-hidden="true" style="--ratio:{ms / total:.2%}"></i><b>약 {ms}ms</b></li>'
        for label, ms in diagnosis["queries"]
    )
    return f"""<figure class="study edu-speed query-cost">
          <figcaption>초기 점검 · 홈 응답 {total}ms <span>로컬 테스트 · 90일간 방문 기록 45만 건</span></figcaption>
          <ul role="list">{bars}</ul>
          <p>홈 응답 시간의 약 4분의 3을 차지한 기기별 집계부터 줄이고, 전체 순방문자 집계도 따로 살펴봤습니다.</p>
        </figure>"""


def verification_checks(project):
    if project["id"] == "character":
        rows = "".join(
            f'<div><dt><span>{escape(label)}</span>{escape(question)}</dt><dd>{escape(action)}</dd></div>'
            for label, question, action in project["checks"]
        )
        return f"""<dl class="voice-criteria">{rows}</dl>
          <div class="recheck"><h3>수정 후 재검사</h3><p>{escape(project["retest"])}</p></div>"""
    result_label = "확인 결과" if project["id"] == "education" else "확인 사항"
    checks = "".join(
        f"""<li>
          <h3>{escape(title)}</h3>
          <dl>
            <div><dt>{escape(project.get("check_labels", {}).get(title, "검증 방법"))}</dt><dd>{escape(method)}</dd></div>
            <div><dt>{escape(result_label)}</dt><dd>{escape(observation)}</dd></div>
          </dl>
        </li>"""
        for title, method, observation in project["checks"]
    )
    return f'<ul class="spread-checks" role="list">{checks}</ul>'


def render_chapter(project, *, base):
    example = labeling_example(project, base) if project["id"] == "autolabel" else ""
    implementation = "".join(
        f'<li><h3>{escape(title)}</h3><p>{escape(body)}</p></li>'
        for title, body in project["steps"]
    )
    if implementation:
        anchor = ' id="cache"' if project["id"] == "education" else ""
        implementation = f'<ol class="spread-steps" role="list"{anchor}>{implementation}</ol>'
    result = ""
    if "metric" in project or "comparison" in project:
        result += metric_summary(project)
    result += sample_list(project)
    if note := project.get("verification_note"):
        result += f'<p class="evidence-note">{escape(note)}</p>'
    figure = f'<div class="result-panel">{result}</div>' if result else ""
    evidence = "" if project["id"] == "character" else case_figure(project)
    figure_section = "verification" if project["id"] == "education" else "problem"
    scope_rows = "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(detail)}</dd></div>'
        for label, detail in project.get("scope", [])
    )
    scope = f'<dl class="case-scope">{scope_rows}</dl>' if scope_rows else ""
    return f"""
      <article class="folio-chapter" aria-labelledby="chapter-title">
        {chapter_opener(project, base=base)}
        <section class="folio-page chapter-spread" id="problem" aria-labelledby="problem-title">
          {section_heading("문제", project["challenge"], "problem-title")}
          <p class="case-prose">{escape(project["problem"])}</p>
          {diagnostic_chart(project["diagnosis"]) if "diagnosis" in project else ""}
          {evidence if figure_section == "problem" else ""}
        </section>
        <section class="folio-page chapter-spread" id="implementation" aria-labelledby="implementation-title">
          {section_heading("구현과 판단", project["decision"], "implementation-title")}
          <p class="case-prose">{escape(project["design_reason"])}</p>
          {case_flow(project) if project["id"] not in ("handoff", "blog") else ""}
          {scope}
          {example}{implementation}
          {review_example(project.get("review"))}
        </section>
        <section class="folio-page chapter-spread" id="verification" aria-labelledby="verification-title">
          {section_heading("검증", project["verification_title"], "verification-title")}
          {evidence if figure_section == "verification" else ""}{figure}
          {comparison_table(project.get("comparison"))}
          {verification_checks(project)}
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
    next_link = (
        f'<a href="../{following["id"]}/"><span>다음 프로젝트</span><strong>{escape(following["title"])} {ARROW}</strong></a>'
        if following else ""
    )
    return page(f'{project["title"]} · 유승원', project["summary"], f"""
      <div class="folio-page case-layout">
        <nav class="case-jump" aria-label="사례 탐색">
          <strong class="case-name">{escape(project["nav_title"])}</strong>
          <a href="#overview">개요</a><a href="#problem">문제</a>
          <a href="#implementation">구현과 판단</a><a href="#verification">검증</a>
        </nav>
        <div class="case-content">
          {render_chapter(project, base=base)}
          {source_section}
          <nav class="folio-page case-nav" aria-label="프로젝트 탐색">
            <a href="{overview_href(f'preview-{project_id}', base=base)}">← 프로젝트 목록</a>{next_link}
          </nav>
        </div>
      </div>
    """, path=f'cases/{project_id}/', base=base)


def write_page(path, markup):
    path.write_text("\n".join(line.rstrip() for line in markup.splitlines()) + "\n", encoding="utf-8")


def main():
    cases = ROOT / "cases"
    cases.mkdir(exist_ok=True)
    write_page(ROOT / "index.html", homepage())
    write_page(ROOT / "skills.html", page_redirect("./#skills", "기술 스택"))
    write_page(ROOT / "projects.html", page_redirect("./#projects", "프로젝트"))
    directory_order = FEATURED_PROJECTS + OTHER_PROJECTS
    for i, project in enumerate(directory_order):
        following = directory_order[i + 1] if i + 1 < len(directory_order) else None
        project_id = project["id"]
        case_dir = cases / project_id
        case_dir.mkdir(exist_ok=True)
        write_page(case_dir / "index.html", case_page(project, following))
        write_page(cases / f"{project_id}.html", page_redirect(
            f"{project_id}/", project["title"], path=f"cases/{project_id}/", base="../"
        ))


if __name__ == "__main__":
    main()
