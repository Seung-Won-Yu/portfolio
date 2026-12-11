from hashlib import sha256
from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
FEATURED_IDS = ("autolabel", "character", "aivis")
PROJECT_BY_ID = {project["id"]: project for project in PROJECTS}
FEATURED_PROJECTS = [PROJECT_BY_ID[key] for key in FEATURED_IDS]
OTHER_PROJECTS = [project for project in PROJECTS if project["id"] not in FEATURED_IDS]
GITHUB = "https://github.com/Seung-Won-Yu"
SITE_URL = "https://seung-won-yu.github.io/portfolio/"
EMAIL = "a98857283@gmail.com"
STYLE_VERSION = sha256((ROOT / "styles.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((ROOT / "portfolio.js").read_bytes()).hexdigest()[:10]
PAGE_VERSION = sha256(
    Path(__file__).read_bytes()
    + (ROOT / "projects.json").read_bytes()
    + f"{STYLE_VERSION}:{SCRIPT_VERSION}".encode()
).hexdigest()[:10]
ARROW = '<span class="arrow" aria-hidden="true">↗</span>'
TECH_ICONS = {
    "Python": "python",
    "React": "react",
    "TypeScript": "typescript",
    "FastAPI": "fastapi",
    "Java": "java",
    "Spring": "spring",
    "PostgreSQL": "postgresql",
    "GitHub Actions": "githubactions",
    "Playwright": "playwright",
    "SQLite": "sqlite",
}
SKILL_SYMBOLS = {
    "vision": '<path d="M8 4H4v4m12-4h4v4M4 16v4h4m12-4v4h-4"/><circle cx="12" cy="12" r="3"/>',
    "flow": '<rect x="3" y="3" width="6" height="6" rx="1"/><rect x="15" y="15" width="6" height="6" rx="1"/><path d="M6 9v6a3 3 0 0 0 3 3h6"/>',
    "web": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18m-12 3-2 2 2 2m6-4 2 2-2 2"/>',
}
PUBLIC_ACTIONS = {
    "공개 데모": "공개 데모",
    "에스파 공개 화면": "에스파 공개 화면",
    "라이즈 공개 화면": "라이즈 공개 화면",
    "발행 준비 도구": "발행 준비 도구",
    "저장소": "GitHub 코드",
    "팀 저장소": "팀 GitHub",
    "대표 발행 사례": "발행 글",
}


def overview_href(section, *, base=""):
    return f"{base}#{section}"


def page(title, description, content, *, path="", base=""):
    detail = bool(path)
    body_class = "detail-page" if detail else "overview-page"
    menu = [
        f'<a href="{overview_href(section, base=base)}">{label}</a>'
        for section, label in (("profile", "프로필"), ("skills", "기술 스택"), ("projects", "프로젝트"))
    ]
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#fbfaf8">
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
      <a class="brand" href="{base or "./"}">유승원</a>
      <nav aria-label="주 메뉴">
        {' '.join(menu)}
      </nav>
    </div>
  </header>
  <main id="main">{content}</main>
  <footer class="site-footer">
    <div class="wrap footer-row">
      <a class="footer-name" href="{overview_href("profile", base=base)}">{'유승원 프로필' if detail else '맨 위로 <span aria-hidden="true">↑</span>'}</a>
    </div>
  </footer>
</body>
</html>
"""


def tag_list(names):
    return "".join(f"<li>{escape(name)}</li>" for name in names)


def tags(names, label="사용 기술"):
    return f'<ul class="tags" aria-label="{label}">{tag_list(names)}</ul>'


def skill_symbol(kind):
    return f"""<span class="skill-symbol" aria-hidden="true">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" focusable="false">{SKILL_SYMBOLS[kind]}</svg>
    </span>"""


def skill_tool(name):
    filename = TECH_ICONS.get(name)
    icon = f'<img src="assets/devicon/{filename}.svg" width="18" height="18" alt="" loading="lazy">' if filename else ""
    return f'<li>{icon}<span>{escape(name)}</span></li>'


def profile_link(label, value, href):
    return f"""<a class="profile-link" href="{escape(href)}">
      <strong>{escape(label)}</strong><span>{escape(value)}</span>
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


def verification_summary(project):
    if "listing_proof" in project:
        result, context = project["listing_proof"]
    else:
        value, metric, context = project["metric"]
        result = f"{metric} {value}"
    condition = f'<span class="proof-context">{escape(context)}</span>' if context else ""
    return f'<strong>{escape(result)}</strong> {condition}'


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


def evidence(project, *, base, eager=False):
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


def pcb_preview(base):
    image = img(base, "autolabel", "기판 회로 위의 결함 후보와 검수 표시", 646, 447, eager=True)
    return f"""<figure class="evidence evidence-pcb">
      <div class="pcb-crop">{image}</div>
      <figcaption>AutoLabel 공개 데모의 PCB 결함 후보 확대</figcaption>
    </figure>"""


def project_art(project_id):
    if project_id == "character":
        art = img("", "aespa", "", 301, 550) + img("", "riize", "", 494, 712)
    elif project_id == "autolabel":
        art = img("", "autolabel", "", 646, 447)
    else:
        art = img("", "aivis-dashboard", "", 544, 481)
    return f'<span class="project-art" aria-hidden="true">{art}</span>'


def project_rows(projects):
    rows = []
    for project in projects:
        project_id = project["id"]
        is_featured = project_id in FEATURED_IDS
        heading = "h3" if is_featured else "h4"
        role_id = f"project-role-{project_id}"
        descriptions = role_id
        role_text = escape(project["listing_role"])
        copy = f'<p class="project-row-copy" id="{role_id}">{role_text}</p>'
        art = ""
        service = ""
        if is_featured:
            art = project_art(project_id)
            service_id = f"project-service-{project_id}"
            service = f'<p class="project-service" id="{service_id}">{escape(project["listing_service"])}</p>'
            proof_id = f"project-proof-{project_id}"
            descriptions = f"{service_id} {role_id} {proof_id}"
            copy = f"""
              <dl class="project-row-copy project-facts">
                <div id="{role_id}">
                  <dt>맡은 일</dt><dd>{role_text}</dd>
                </div>
                <div class="project-proof" id="{proof_id}">
                  <dt>검증</dt><dd>{verification_summary(project)}</dd>
                </div>
              </dl>"""
        rows.append(f"""
          <li class="project-row tone-{project_id}" id="preview-{project_id}">
            <a href="cases/{project_id}/"
               aria-labelledby="project-name-{project_id}" aria-describedby="{descriptions}">
              {art}
              <div class="project-overview">
                <{heading} class="project-title" id="project-name-{project_id}">{escape(project["title"])}</{heading}>
                <div class="project-row-meta">
                  <span>{escape(project.get("listing_type", project["type"]))}</span>
                  <span>{escape(project["period"])}</span>
                </div>
                {service}
              </div>
              {copy}
              <span class="project-row-arrow" aria-hidden="true">→</span>
            </a>
          </li>""")
    return "".join(rows)


def project_directory():
    return f"""
      <section class="portfolio-section" id="projects" aria-labelledby="projects-title" tabindex="-1">
        <div class="wrap project-directory" id="all-projects">
          <header class="overview-heading"><h2 id="projects-title">대표 프로젝트</h2></header>
          <ul class="project-list featured-list" id="featured-title">{project_rows(FEATURED_PROJECTS)}</ul>
          <section class="project-group" aria-labelledby="other-projects-title">
            <h3 id="other-projects-title">다른 프로젝트</h3>
            <ul class="project-list">{project_rows(OTHER_PROJECTS)}</ul>
          </section>
        </div>
      </section>
    """


def technical_skills():
    areas = (
        ("vision", "컴퓨터비전",
         (("autolabel", "PCB 결함 찾기와 모델 학습", "AutoLabel", ("Python", "Grounding DINO", "SAM", "YOLO")),
          ("aivis", "영상 속 작업자와 위험 감지", "AIVIS", ("YOLO Pose", "AdaFace", "FAISS")))),
        ("flow", "AI·자동화",
         (("character", "캐릭터 말투·음성 설계", "에스파·라이즈", PROJECT_BY_ID["character"]["stack"]),
          ("blog", "글감 모으기와 발행 전 점검", "블로그 초안 자동화", PROJECT_BY_ID["blog"]["stack"]))),
        ("web", "웹 개발",
         (("autolabel", "라벨 검수 화면과 API", "AutoLabel", ("React", "FastAPI")),
          ("handoff", "기획·개발 인계 화면", "협업 작업공간", PROJECT_BY_ID["handoff"]["stack"]),
          ("education", "검색과 계정 관리", "교육기관 웹사이트", PROJECT_BY_ID["education"]["stack"]))),
    )
    rows = []
    for kind, title, examples in areas:
        applications = []
        for slug, task, label, names in examples:
            applications.append(f"""
              <div class="skill-example">
                <a class="skill-case-link" href="cases/{slug}/">
                  <span class="skill-project-name">{escape(label)} <span aria-hidden="true">→</span></span>
                  <span class="skill-task">{escape(task)}</span>
                </a>
                <ul class="skill-tools" aria-label="사용 기술 및 작업 방식">{''.join(map(skill_tool, names))}</ul>
              </div>""")
        rows.append(f"""
          <section class="skill-area skill-{kind}">
            <header>{skill_symbol(kind)}<h3>{escape(title)}</h3></header>
            <div class="skill-examples">{''.join(applications)}</div>
          </section>""")
    return f"""
      <section class="portfolio-section" id="skills" aria-labelledby="skills-title" tabindex="-1">
        <div class="wrap skills-content">
          <header class="overview-heading"><h2 id="skills-title">기술 스택</h2></header>
          <div class="skill-index">
            <div class="skill-columns" aria-hidden="true"><span>분야</span><span>적용한 프로젝트</span><span>사용 기술과 작업 방식</span></div>
            {''.join(rows)}
          </div>
        </div>
      </section>
    """


def profile():
    return f"""
      <section id="profile" aria-labelledby="profile-title" tabindex="-1">
        <div class="wrap profile-content">
          <div class="profile-cover">
            <div class="profile-identity">
              <h1 id="profile-title">유승원</h1>
              <p class="profile-role">AI 서비스·컴퓨터비전 개발자</p>
            </div>
            <figure class="profile-character">
              <img src="assets/profile-character.webp" alt="검은 뿔테 안경을 쓴 유승원 프로필 캐릭터" width="768" height="768" loading="eager" decoding="async">
            </figure>
            <div class="profile-intro">
              <div class="profile-story">
                <p class="profile-lead">직접 써보고, 불편한 곳을 고칩니다.</p>
                <p>기판의 결함을 검수하는 도구를 만들고, 캐릭터 챗봇의 답변을 다듬었습니다. 지금은 교육기관 웹사이트와 관리자 CMS를 개발하고 있습니다.</p>
              </div>
              <div class="profile-actions">
                <a class="next-page" href="#projects">대표 프로젝트 보기 <span aria-hidden="true">↓</span></a>
                <div class="profile-links">
                  {profile_link("이메일", EMAIL, f"mailto:{EMAIL}")}
                  {profile_link("GitHub", GITHUB.removeprefix("https://github.com/"), GITHUB)}
                </div>
              </div>
            </div>
          </div>
          <section class="profile-records" aria-labelledby="records-title">
            <h2 class="sr-only" id="records-title">주요 경험</h2>
            <div><p>실무</p><h3><a href="cases/character/">에스파·라이즈 캐릭터 대화 <span class="arrow" aria-hidden="true">→</span></a></h3><p>캐릭터별 말투와 음성 설계, 수정 전후 응답 검증</p></div>
            <div><p>개인 개발</p><h3><a href="cases/autolabel/">AutoLabel PCB 결함 검수 <span class="arrow" aria-hidden="true">→</span></a></h3><p>기판 결함 후보를 찾고, 검수한 라벨로 모델 학습</p></div>
            <div><p>수상 <time datetime="2025-12">2025.12</time></p><h3>광주광역시장상 대상</h3><p>인공지능사관학교 6기 성과발표회 및 수료식</p></div>
          </section>
        </div>
      </section>
    """


def homepage():
    description = "AI 서비스와 컴퓨터비전 개발자 유승원의 프로필, 기술 스택과 프로젝트."
    return page("유승원 · AI 서비스와 컴퓨터비전 개발", description, profile() + technical_skills() + project_directory())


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


def case_facts(project):
    stack_label = "작업 방식" if project["id"] == "character" else "사용 기술"
    proof = verification_summary(project) if project["id"] in FEATURED_IDS else escape(project["verification_title"])
    return f"""
      <dl class="case-facts">
        <div class="fact-role"><dt>맡은 일</dt><dd>{escape(project["role"])}</dd></div>
        <div class="case-proof"><dt>검증</dt><dd>{proof}</dd></div>
      </dl>
      <div class="case-stack"><p>{stack_label}</p>{tags(project["stack"], stack_label)}</div>
    """


def case_story(project, source_section):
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
        {source_section}
      </div>
    """


def case_page(project, following):
    base = "../../"
    title = escape(project["title"])
    top_actions = public_actions(project)
    visual = evidence(project, base=base, eager=True)
    if project["id"] == "autolabel":
        visual = f"""
          {pcb_preview(base)}
          <details class="case-zoom">
            <summary>전체 검수 화면 보기</summary>
            {visual}
          </details>
        """
    case_actions = f'<div class="case-actions">{top_actions}</div>' if top_actions else ""
    sources = "".join(
        f'<li><a href="{escape(url)}">{escape(label)} {ARROW}</a></li>'
        for label, url in project.get("links", [])
    )
    source_section = f'<section class="case-sources"><h2>공개 자료</h2><ul>{sources}</ul></section>' if sources else ""
    next_link = (
        f'<a href="../{following["id"]}/"><span>다음 프로젝트</span><strong>{escape(following["title"])} {ARROW}</strong></a>'
        if following else ""
    )
    return page(f'{project["title"]} · 유승원', project["summary"], f"""
      <article class="case case-{project['id']} tone-{project['id']}">
        <header class="case-head">
          <div class="wrap">
            <a class="back-link" href="{overview_href(f'preview-{project["id"]}', base=base)}"><span aria-hidden="true">←</span> 프로젝트 목록</a>
            <div class="case-heading">
              <div class="case-intro">
                <div class="case-meta">
                  <span>{escape(project["type"])}</span><span>{escape(project["period"])}</span>
                </div>
                <h1>{title}</h1>
                <p class="case-summary">{escape(project["summary"])}</p>
              </div>
              <div class="case-evidence">{visual}</div>
              <div class="case-at-a-glance">
                {case_facts(project)}
                {case_actions}
              </div>
            </div>
          </div>
        </header>
        <div class="wrap case-content">
          <div class="case-body">
            <nav class="case-index" aria-label="사례 목차">
              <a href="#problem">문제</a><a href="#implementation">구현과 판단</a><a href="#verification">검증</a>
            </nav>
            {case_story(project, source_section)}
          </div>
          <nav class="case-nav" aria-label="프로젝트 탐색"><a href="{overview_href("projects", base=base)}"><span aria-hidden="true">←</span> 전체 프로젝트</a>{next_link}</nav>
        </div>
      </article>
    """, path=f'cases/{project["id"]}/', base=base)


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
