from hashlib import sha256
from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
PROJECT_BY_ID = {project["id"]: project for project in PROJECTS}
GITHUB = "https://github.com/Seung-Won-Yu"
EMAIL = "a98857283@gmail.com"
STYLE_VERSION = sha256((ROOT / "styles.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((ROOT / "portfolio.js").read_bytes()).hexdigest()[:10]
PAGE_VERSION = sha256(
    Path(__file__).read_bytes()
    + (ROOT / "projects.json").read_bytes()
    + f"{STYLE_VERSION}:{SCRIPT_VERSION}".encode()
).hexdigest()[:10]
ARROW = '<span class="arrow" aria-hidden="true">↗</span>'
PUBLIC_ACTIONS = {
    "공개 데모": "공개 데모",
    "발행 준비 도구": "발행 준비 도구",
    "저장소": "GitHub 코드",
    "팀 저장소": "팀 GitHub",
    "대표 발행 사례": "발행 글",
}


def page_href(path, *, base="", fragment=""):
    anchor = f"#{fragment}" if fragment else ""
    return f"{base}{path}?v={PAGE_VERSION}{anchor}"


def page(title, description, content, *, current):
    base = "../" if current == "case" else ""
    body_class = "detail-page" if base else f"overview-page {current}-page"
    menu = []
    for section, path, label in (
        ("profile", "index.html", "프로필"),
        ("skills", "skills.html", "기술 스택"),
        ("projects", "projects.html", "프로젝트"),
    ):
        active = ' aria-current="page"' if current == section else ""
        menu.append(f'<a href="{page_href(path, base=base)}"{active}>{label}</a>')
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#faf8f5">
  <meta name="description" content="{escape(description)}">
  <title>{escape(title)}</title>
  <link rel="icon" href="{base}assets/icon.png" type="image/png">
  <link rel="preload" href="{base}assets/fonts/PretendardVariable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{base}styles.css?v={STYLE_VERSION}">
  <script src="{base}portfolio.js?v={SCRIPT_VERSION}" defer></script>
</head>
<body class="{body_class}" data-page-version="{PAGE_VERSION}">
  <a class="skip" href="#main">본문으로 이동</a>
  <header class="site-header">
    <div class="wrap header-row">
      <a class="brand" href="{page_href("index.html", base=base)}"><img class="brand-mark" src="{base}assets/icon.png" alt="" width="34" height="34">유승원</a>
      <nav aria-label="주 메뉴">
        {' '.join(menu)}
      </nav>
    </div>
  </header>
  <main id="main">{content}</main>
  <footer class="site-footer">
    <div class="wrap footer-row">
      <a class="footer-name" href="{page_href("index.html", base=base)}">유승원 프로필</a>
    </div>
  </footer>
</body>
</html>
"""


def tag_list(names):
    return "".join(f"<li>{escape(name)}</li>" for name in names)


def tags(names, label="사용 기술"):
    return f'<ul class="tags" aria-label="{label}">{tag_list(names)}</ul>'


def mark(kind):
    return f'<span class="mark mark-{kind}" aria-hidden="true"><i></i></span>'


def profile_link(label, value, href, icon):
    return f"""<a class="profile-link" href="{escape(href)}">
      {mark(icon)}
      <span class="profile-link-text"><strong>{escape(label)}</strong><span>{escape(value)}</span></span>
      {ARROW}
    </a>"""


def img(base, name, alt, width, height, *, eager=False):
    return (
        f'<img src="{base}assets/{name}.jpg" alt="{escape(alt)}" '
        f'width="{width}" height="{height}" loading="{"eager" if eager else "lazy"}" decoding="async">'
    )


def metric_summary(project):
    value, label, context = map(escape, project["metric"])
    return f"""<div class="metric-summary">
      <p class="metric-number"><strong>{value}</strong> <span>{label}</span></p>
      <p class="metric-context">{context}</p>
    </div>"""


def public_actions(project):
    links = []
    for label, url in project.get("links", []):
        if label in PUBLIC_ACTIONS:
            action = PUBLIC_ACTIONS[label]
            description = escape(f'{project["title"]} {action}')
            links.append(
                f'<a class="public-link" href="{escape(url)}" aria-label="{description}">{escape(action)} {ARROW}</a>'
            )
    return "".join(links)


def sample_list(project):
    samples = project.get("evaluation_samples")
    if not samples:
        return ""
    return '<dl class="samples">' + "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>'
        for label, value in samples
    ) + "</dl>"


def evidence(project, *, base="../", eager=False):
    name = project["id"]
    if name == "education":
        media = """<div class="concept-table">
          <div class="concept-title"><strong>게시물 목록</strong><span>예시 데이터</span></div>
          <div class="concept-condition"><strong>검색어</strong> 공지 <strong>표시</strong> 20건</div>
          <ul><li><span>20</span> 게시물 A</li><li><span>19</span> 게시물 B</li><li><span>18</span> 게시물 C</li></ul>
          <div class="concept-pagination"><span>첫 페이지</span><strong>2</strong><span>끝 페이지</span></div>
        </div>"""
    elif name == "handoff":
        media = """<div class="concept-comparison">
          <div><strong>인계 당시</strong><p>원래 연결 문서</p><p>기존 완료 조건</p></div>
          <div><strong>변경 후</strong><p>최신 연결 문서</p><p>수정된 완료 조건</p></div>
          <p>조건 변경 감지 <span aria-hidden="true">→</span> 담당자 알림 <span aria-hidden="true">→</span> 검토 완료</p>
        </div>"""
    elif name == "character":
        aespa = img(base, "aespa", "에스파 캐릭터 대화 서비스 공개 시작 화면", 301, 550, eager=eager)
        riize = img(base, "riize", "라이즈 캐릭터 대화 서비스 공개 시작 화면", 494, 712, eager=eager)
        media = f'<div class="paired">{aespa}{riize}</div>'
    else:
        images = {
            "autolabel": ("autolabel", "AutoLabel 라벨 검수 공개 데모", 646, 447),
            "blog": ("tistory", "기술 블로그 발행 글의 대표 이미지와 본문 일부", 705, 558),
            "aivis": ("aivis-dashboard", "AIVIS 발표 데모의 위험 이벤트 및 안전 점수 대시보드", 544, 481),
        }
        media = img(base, *images[name], eager=eager)
    return f'<figure class="evidence evidence-{name}"><div class="evidence-media">{media}</div><figcaption>{escape(project["caption"])}</figcaption></figure>'


def pcb_preview():
    image = img("", "autolabel", "기판의 회로 위에 검출 후보와 검수 표시가 보이는 AutoLabel 화면", 646, 447, eager=True)
    return f"""<figure class="evidence evidence-pcb">
      <div class="pcb-crop">{image}</div>
      <figcaption>AutoLabel 공개 데모의 PCB 결함 후보 확대</figcaption>
    </figure>"""


def featured_projects():
    selections = (
        ("autolabel", "AutoLabel", "PCB 결함 라벨링", "vision", ("Grounding DINO", "SAM", "YOLO")),
        ("character", "에스파·라이즈", "AI 대화 품질 검증", "voice", ("프롬프트 설계", "보이스 제작", "응답 QA")),
        ("aivis", "AIVIS", "CCTV 안전 관제", "safety", ("AdaFace", "FAISS", "YOLO", "YOLO Pose")),
    )
    tabs = []
    previews = []
    for project_id, name, description, icon, tools in selections:
        project = PROJECT_BY_ID[project_id]
        visual = pcb_preview() if project_id == "autolabel" else evidence(project, base="")
        result = escape(project["archive_evidence"])
        if "metric" in project:
            value, label, condition = map(escape, project["metric"])
            result = f'<strong>{value} {label}</strong> <span class="feature-condition">{condition}</span>'
        tools_label = "작업 방식" if project_id == "character" else "주요 기술"
        tabs.append(f"""
          <button type="button" class="project-tab tone-{project_id}" id="tab-{project_id}" aria-controls="preview-{project_id}"
                  aria-labelledby="tab-name-{project_id}" aria-describedby="tab-description-{project_id}">
            {mark(icon)}
            <span class="tab-copy"><strong id="tab-name-{project_id}">{name}</strong><span id="tab-description-{project_id}">{description}</span></span>
          </button>""")
        previews.append(f"""
          <article class="feature tone-{project_id}" id="preview-{project_id}" aria-labelledby="featured-{project_id}">
            <div class="feature-copy">
              <p class="project-meta">{escape(project["type"])} <span>{escape(project["period"])}</span></p>
              <h2 id="featured-{project_id}">{escape(project["title"])}</h2>
              <p class="feature-summary">{escape(project["summary"])}</p>
              <dl class="feature-facts">
                <div><dt>해결할 문제</dt><dd>{escape(project["challenge"])}</dd></div>
                <div><dt>내 역할</dt><dd>{escape(project["role"])}</dd></div>
                <div class="feature-result"><dt>검증 결과</dt><dd>{result}</dd></div>
                <div><dt>{tools_label}</dt><dd>{escape(" · ".join(tools))}</dd></div>
              </dl>
              <div class="feature-actions">
                <a class="feature-link" href="{page_href(f'cases/{project_id}.html')}" aria-label="{escape(project['title'])} 상세 보기">상세 보기 <span aria-hidden="true">→</span></a>
                {public_actions(project)}
              </div>
            </div>
            {visual}
          </article>""")
    return f"""
      <section class="wrap featured" id="projects" aria-labelledby="featured-title">
        <header class="feature-header">
          <h1 id="featured-title">프로젝트</h1>
          <a class="text-link" href="#all-projects">전체 {len(PROJECTS)}개 보기 <span aria-hidden="true">↓</span></a>
        </header>
        <div class="project-tabs" role="tablist" aria-label="대표 프로젝트 선택" hidden>{''.join(tabs)}</div>
        <div class="project-previews">{''.join(previews)}</div>
      </section>
    """


def archive_art(project):
    project_id = project["id"]
    photos = {
        "autolabel": ("autolabel", 646, 447, "검수 데모"),
        "aivis": ("aivis-dashboard", 544, 481, "팀 발표 화면"),
        "character": ("aespa", 301, 550, "공식 공개 화면"),
        "blog": ("tistory", 705, 558, "공개 발행 글"),
    }
    if project_id in photos:
        name, width, height, label = photos[project_id]
        art = img("", name, "", width, height)
    else:
        art = mark("flow" if project_id == "handoff" else "web")
        label = "기능 개요"
    return f'<div class="work-art">{art}<span class="work-art-label">{label}</span></div>'


def archive():
    rows = []
    for project in PROJECTS:
        links = public_actions(project)
        actions = f'<div class="archive-actions">{links}</div>' if links else ""
        rows.append(f"""
          <li class="work-row tone-{project['id']}" data-category="{escape(project['category'])}">
            <a class="work-detail" href="{page_href('cases/' + project['id'] + '.html')}">
              {archive_art(project)}
              <div class="work-copy">
                <div class="work-meta"><span>{escape(project["category"])}</span><span>{escape(project["period"])}</span></div>
                <h3>{escape(project['title'])} {ARROW}</h3>
                <p>{escape(project['summary'])}</p>
                <p class="work-proof">{escape(project['archive_evidence'])}</p>
              </div>
            </a>
            {actions}
          </li>""")
    filters = "".join(
        f'<button type="button" aria-pressed="{str(label == "전체").lower()}" data-filter="{label}">{label}</button>'
        for label in ("전체", "AI 서비스", "컴퓨터비전", "웹·자동화")
    )
    return f"""
      <section class="archive section" id="all-projects" aria-labelledby="archive-title">
        <div class="wrap">
          <header class="section-head">
            <div><h2 id="archive-title">전체 프로젝트</h2><p>시작월 최신순 · 시작월 미확인 작업은 최근 작업월 기준</p></div>
            <div class="filters" role="group" aria-label="프로젝트 분야 필터" hidden>{filters}</div>
          </header>
          <p class="sr-only" id="filter-status" aria-live="polite"></p>
          <ul class="work-list">{''.join(rows)}</ul>
        </div>
      </section>
    """


def technical_skills():
    areas = (
        ("vision", "컴퓨터비전", "이미지 라벨을 검수해 모델을 학습시키고, 영상에서 작업자와 위험 상황을 식별했습니다.",
         (("객체 검출·분할", ("Python", "Grounding DINO", "SAM", "YOLO")),
          ("작업자 식별·낙상 판단", ("YOLO Pose", "AdaFace", "FAISS"))),
         (("autolabel", "AutoLabel"), ("aivis", "AIVIS"))),
        ("flow", "AI 서비스·자동화", "캐릭터의 말투와 음성을 설계하고 응답을 재검증했습니다. 글감 수집과 발행 전 점검도 자동화했습니다.",
         (("대화 품질", ("프롬프트 설계", "보이스 제작", "응답 회귀 검증")),
          ("블로그 작업 흐름", ("Python", "GitHub Actions", "Playwright"))),
         (("character", "캐릭터 대화 QA"), ("blog", "블로그 초안 자동화"))),
        ("web", "웹 서비스 개발", "라벨 검수 화면, 관리자 검색과 계정 상태 안내, 인계 전후를 비교하는 협업 도구를 구현했습니다.",
         (("검수·협업 화면", ("React", "TypeScript", "FastAPI", "Express", "SQLite")),
          ("교육기관 운영 기능", ("Java", "Spring", "MyBatis", "PostgreSQL"))),
         (("autolabel", "AutoLabel 검수 화면"), ("education", "교육기관 웹사이트"), ("handoff", "기획·개발 협업 도구"))),
    )
    rows = []
    for kind, title, intro, groups, examples in areas:
        related = "".join(
            f'<a href="{page_href(f"cases/{slug}.html")}">{escape(label)} <span aria-hidden="true">→</span></a>'
            for slug, label in examples
        )
        tools = "".join(f'<div><h3>{escape(label)}</h3>{tags(names, escape(label))}</div>' for label, names in groups)
        rows.append(f"""
          <article class="skill-card skill-{kind}">
            {mark(kind)}
            <h2>{escape(title)}</h2>
            <p class="skill-intro">{escape(intro)}</p>
            <div class="skill-groups">{tools}</div>
            <div class="skill-cases"><h3>적용 사례</h3><div class="skill-links">{related}</div></div>
          </article>""")
    return f"""
      <section class="wrap skills-content" aria-labelledby="skills-title">
        <header class="overview-heading">
          <h1 id="skills-title">기술 스택</h1>
          <p>기술을 사용한 작업과 해당 프로젝트를 묶었습니다.</p>
        </header>
        <div class="skill-grid">{''.join(rows)}</div>
        <nav class="page-steps" aria-label="포트폴리오 페이지 이동">
          <a class="text-link" href="{page_href("index.html")}"><span aria-hidden="true">←</span> 프로필</a>
          <a class="next-page" href="{page_href("projects.html")}">프로젝트 보기 <span aria-hidden="true">→</span></a>
        </nav>
      </section>
    """


def profile():
    photo = img("", "profile", "유승원 프로필 사진", 1086, 1448, eager=True)
    return f"""
      <section class="wrap profile-cover" id="profile" aria-labelledby="profile-title">
        <div class="profile-identity">
          <h1 id="profile-title">유승원</h1>
          <p class="profile-role">AI 서비스 · 컴퓨터비전 개발자</p>
        </div>
        <figure class="profile-photo"><div>{photo}</div></figure>
        <div class="profile-intro">
          <div class="profile-story">
            <p class="profile-lead">대화형 AI의 응답을 검증하고, 이미지와 영상에서 필요한 정보를 찾는 기능을 개발했습니다.</p>
            <p>이스트소프트에서는 에스파·라이즈 캐릭터의 말투와 보이스를 설계하고 출시 전 답변을 검증했습니다. 지금은 교육기관 웹사이트에서 운영자가 쓰는 검색과 계정 관리 기능을 개발하고 있습니다.</p>
          </div>
          <div class="profile-links">
            {profile_link("이메일", EMAIL, f"mailto:{EMAIL}", "mail")}
            {profile_link("GitHub", GITHUB.removeprefix("https://"), GITHUB, "flow")}
          </div>
          <div class="profile-actions">
            <a class="next-page" href="{page_href("skills.html")}">기술 스택 보기 <span aria-hidden="true">→</span></a>
            <a class="text-link" href="{page_href("projects.html")}">프로젝트 바로 보기</a>
          </div>
        </div>
      </section>
      <section class="wrap profile-records" aria-labelledby="records-title">
        <h2 class="sr-only" id="records-title">주요 경험</h2>
        <div><p>실무</p><h3>에스파·라이즈 대화 QA</h3><p>캐릭터별 프롬프트와 보이스를 설계하고, 같은 질문으로 수정한 응답을 재검증했습니다.</p></div>
        <div><p>컴퓨터비전</p><h3>라벨 검수와 위험 탐지</h3><p>AutoLabel에서 YOLO 학습을 연결하고, AIVIS에서 작업자 식별과 보호구·낙상 판단을 맡았습니다.</p></div>
        <div><p>수상 <time datetime="2025-12">2025.12</time></p><h3>대상(광주광역시장상)</h3><p>인공지능사관학교 6기 성과발표회 및 수료식</p></div>
      </section>
    """


def homepage():
    description = "유승원 프로필. AI 서비스와 컴퓨터비전 개발 경험, 인공지능사관학교 수상 이력."
    return page("유승원 · AI 서비스와 컴퓨터비전 개발", description, profile(), current="profile")


def skills_page():
    description = "유승원이 컴퓨터비전, 웹 서비스, 자동화와 AI 품질 검증에 적용한 기술."
    return page("기술 스택 · 유승원", description, technical_skills(), current="skills")


def projects_page():
    description = "유승원의 개발 프로젝트. 서비스 화면, 담당 역할, 구현과 검증 사례."
    return page("프로젝트 · 유승원", description, featured_projects() + archive(), current="projects")


def case_facts(project):
    stack_label = "작업 방식" if project["id"] == "character" else "사용 기술"
    return f"""
      <dl class="case-facts">
        <div><dt>기간</dt><dd>{escape(project["period"])}</dd></div>
        <div><dt>구분</dt><dd>{escape(project["type"])}</dd></div>
        <div class="fact-role"><dt>담당 역할</dt><dd>{escape(project["role"])}</dd></div>
      </dl>
      <div class="case-stack"><p>{stack_label}</p>{tags(project["stack"], stack_label)}</div>
    """


def case_story(project):
    steps = "".join(
        f'<li><h3>{escape(title)}</h3><p>{escape(body)}</p></li>'
        for title, body in project["steps"]
    )
    checks = "".join(
        f'<li><h3>{escape(title)}</h3><p>{escape(body)}</p></li>'
        for title, body in project["checks"]
    )
    metric = metric_summary(project) + sample_list(project) if "metric" in project else ""
    return f"""
      <div class="case-writing">
        <section id="problem" aria-labelledby="problem-title">
          <p class="story-kicker">문제</p>
          <h2 id="problem-title">{escape(project["challenge"])}</h2>
          <p>{escape(project["problem"])}</p>
        </section>
        <section id="implementation" aria-labelledby="implementation-title">
          <p class="story-kicker">구현과 판단</p>
          <h2 id="implementation-title">{escape(project["decision"])}</h2>
          <ol class="steps">{steps}</ol>
        </section>
        <section id="verification" aria-labelledby="verification-title">
          <p class="story-kicker">검증</p>
          <h2 id="verification-title">{escape(project["verification_title"])}</h2>
          {f'<div class="case-metric">{metric}</div>' if metric else ''}
          <ul class="checks">{checks}</ul>
        </section>
      </div>
    """


def case_page(project, following):
    title = escape(project["title"])
    top_actions = public_actions(project)
    case_actions = f'<div class="case-actions">{top_actions}</div>' if top_actions else ""
    sources = "".join(
        f'<li><a href="{escape(url)}">{escape(label)} {ARROW}</a></li>'
        for label, url in project.get("links", [])
    )
    source_section = f'<section class="case-sources"><h2>공개 자료</h2><ul>{sources}</ul></section>' if sources else ""
    next_link = (
        f'<a href="{page_href(following["id"] + ".html")}"><span>다음 프로젝트</span><strong>{escape(following["title"])} {ARROW}</strong></a>'
        if following else ""
    )
    return page(f'{project["title"]} · 유승원', project["summary"], f"""
      <article class="case case-{project['id']}">
        <header class="case-head">
          <div class="wrap">
            <a class="back-link" href="{page_href("projects.html", base="../", fragment="all-projects")}"><span aria-hidden="true">←</span> 프로젝트 목록</a>
            <div class="case-heading">
              <div>
                <p class="project-meta">{escape(project["category"])}</p><h1>{title}</h1>
                <p class="case-summary">{escape(project["summary"])}</p>
                {case_actions}
              </div>
              {case_facts(project)}
            </div>
          </div>
        </header>
        <div class="wrap case-content">
          <div class="case-evidence">{evidence(project, eager=True)}</div>
          <div class="case-body">
            <nav class="case-index" aria-label="사례 목차">
              <a href="#problem">문제</a><a href="#implementation">구현과 판단</a><a href="#verification">검증</a>
            </nav>
            {case_story(project)}
          </div>
          {source_section}
          <nav class="case-nav" aria-label="프로젝트 탐색"><a href="{page_href("projects.html", base="../", fragment="all-projects")}"><span aria-hidden="true">←</span> 전체 프로젝트</a>{next_link}</nav>
        </div>
      </article>
    """, current="case")


def write_page(path, markup):
    path.write_text("\n".join(line.rstrip() for line in markup.splitlines()) + "\n", encoding="utf-8")


def main():
    cases = ROOT / "cases"
    cases.mkdir(exist_ok=True)
    write_page(ROOT / "index.html", homepage())
    write_page(ROOT / "skills.html", skills_page())
    write_page(ROOT / "projects.html", projects_page())
    for i, project in enumerate(PROJECTS):
        following = PROJECTS[i + 1] if i + 1 < len(PROJECTS) else None
        write_page(cases / f'{project["id"]}.html', case_page(project, following))


if __name__ == "__main__":
    main()
