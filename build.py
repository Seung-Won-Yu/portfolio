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



def overview_href(section, *, base=""):
    return f"{base}#{section}"


def page(title, description, content, *, path="", base=""):
    detail = bool(path)
    body_class = f"detail-page case-{Path(path).name}" if detail else "overview-page"
    menu = [
        f'<a href="{overview_href(section, base=base)}">{label}</a>'
        for section, label in (("profile", "프로필"), ("skills", "기술 스택"), ("projects", "프로젝트"))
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
      <a class="brand" href="{base or "./"}" aria-label="SW 포트폴리오 홈">SW</a>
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


def tag_list(names):
    return "".join(f"<li>{escape(name)}</li>" for name in names)


def tags(names, label="사용 기술"):
    return f'<ul class="tags" aria-label="{label}">{tag_list(names)}</ul>'


def skill_tool(name):
    filename = TECH_ICONS.get(name)
    icon = f'<img src="assets/devicon/{filename}.svg" width="18" height="18" alt="" loading="lazy">' if filename else ""
    return f'<li>{icon}<span>{escape(name)}</span></li>'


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


def evidence(project, *, base, eager=False, preview=False):
    name = project["id"]
    zoom = ""
    if name == "education":
        media = """<div class="concept-table">
          <div class="concept-title"><strong>게시물 목록</strong><span>기능 개념도 · 예시 데이터</span></div>
          <div class="concept-condition"><strong>검색어</strong> 공지 <strong>표시</strong> 20건</div>
          <ul><li><span>20</span> 게시물 A</li><li><span>19</span> 게시물 B</li><li><span>18</span> 게시물 C</li></ul>
          <div class="concept-pagination"><span>첫 페이지</span><strong>2</strong><span>끝 페이지</span></div>
        </div>"""
    elif name == "handoff":
        media = """<div class="concept-comparison">
          <p class="concept-label">기능 개념도</p>
          <div><strong>인계 당시</strong><p>원래 연결 문서</p><p>기존 완료 조건</p></div>
          <div><strong>변경 후</strong><p>최신 연결 문서</p><p>수정된 완료 조건</p></div>
          <p>조건 변경 감지 <span aria-hidden="true">→</span> 담당자 알림 <span aria-hidden="true">→</span> 검토 완료</p>
        </div>"""
    elif name == "character":
        screens = []
        for filename, label in (("aespa-start.webp", "에스파"), ("riize-start.webp", "라이즈")):
            shot = img(base, filename, f"{label} 캐릭터 대화 공식 시작 화면", 780, 1424, eager=eager)
            screens.append(f'<div class="character-shot">{shot}<span>{label}</span></div>')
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


def pcb_image(base, *, eager=False):
    return img(base, "autolabel-pcb.webp", "PCB 회로 위에 색상별 검수 상태와 이름이 표시된 결함 후보", 1266, 1058, eager=eager)


def pcb_preview(base, *, eager=False):
    image = pcb_image(base, eager=eager)
    return f"""<figure class="evidence evidence-pcb">
      <div class="pcb-crop">{image}</div>
      <figcaption>공개 데모에서 확대해 본 PCB 결함 후보와 검수 표시</figcaption>
    </figure>"""


def cover():
    return """
      <section class="folio-page folio-cover" id="cover" aria-labelledby="cover-title">
        <h1 id="cover-title" lang="en">PORTFOLIO</h1>
        <a class="cover-scroll" href="#profile" aria-label="소개로 이동"><span aria-hidden="true">↓</span></a>
      </section>
    """


def profile():
    return f"""
      <div id="profile">
        <section class="folio-page folio-about" aria-labelledby="about-title">
          <div class="about-copy">
            <h2 id="about-title">유승원</h2>
            <p class="about-role">AI 서비스·컴퓨터비전 개발자</p>
            <p>사람이 PCB 결함 후보를 검수하고 승인한 라벨로 다음 모델을 학습하는 도구를 만들었습니다. 이스트소프트에서는 캐릭터 대화의 프롬프트와 음성을 설계하고, 같은 질문으로 수정 전후를 확인했습니다.</p>
            <p>태양광 설비를 시공하고 보수하며 문제가 생긴 조건부터 살피는 습관을 익혔습니다. 개발할 때도 바뀐 결과를 같은 조건에서 비교합니다.</p>
            <div class="about-actions">
              <a class="about-primary" href="#projects">대표 프로젝트 보기 <span aria-hidden="true">↓</span></a>
              <div class="contact-links">
                {profile_link("이메일", EMAIL, f"mailto:{EMAIL}")}
                {profile_link("GitHub", GITHUB.removeprefix("https://github.com/"), GITHUB)}
              </div>
            </div>
          </div>
          <figure class="about-art">
            <img src="assets/profile-character.webp" alt=""
                 width="768" height="768" loading="lazy" decoding="async">
          </figure>
        </section>
        {profile_index()}
      </div>
    """


def profile_index():
    technologies = (
        (
            "컴퓨터비전",
            ("Python", "Grounding DINO", "SAM", "YOLO", "AdaFace", "FAISS"),
            (("AutoLabel", "autolabel"), ("AIVIS", "aivis")),
        ),
        (
            "AI 서비스·자동화",
            ("캐릭터 프롬프팅", "ElevenLabs", "GitHub Actions", "Playwright"),
            (("에스파·라이즈", "character"), ("블로그 자동화", "blog")),
        ),
        (
            "웹 개발",
            ("React", "TypeScript", "FastAPI", "Java", "Spring", "PostgreSQL"),
            (("AutoLabel", "autolabel"), ("교육기관 CMS", "education")),
        ),
    )
    skills = []
    for label, tools, examples in technologies:
        links = "".join(f'<a href="cases/{key}/">{name} {ARROW}</a>' for name, key in examples)
        skills.append(f"""<div class="stack-group">
          <h3>{label}</h3>
          <ul class="stack-list">{"".join(map(skill_tool, tools))}</ul>
          <div class="stack-examples">{links}</div>
        </div>""")
    return f"""
        <section class="folio-page folio-profile" aria-label="경험, 교육과 수상">
          <div class="profile-columns">
            <div class="profile-column">
              <h2>실무 경험</h2>
              <ul class="profile-record">
                <li>
                  <strong>이스트소프트 · 프리랜서</strong>
                  <span class="record-date">2026.03 – 현재</span>
                  <span>AI 서비스 개발·교육 멘토링</span>
                  <a href="cases/education/">교육기관 웹사이트·관리자 CMS 개발 {ARROW}</a>
                </li>
                <li>
                  <strong>이스트소프트 · 프롬프트 엔지니어</strong>
                  <span class="record-date">2026.01 – 2026.03</span>
                  <a href="cases/character/">에스파·라이즈 대화 프롬프트·음성 설계와 QA {ARROW}</a>
                </li>
              </ul>
            </div>
            <div class="profile-column">
              <h2>수상</h2>
              <ul class="profile-record">
                <li><strong>광주광역시장상 대상</strong><span>인공지능사관학교 6기 성과발표회 및 수료식 · 2025.12</span></li>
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
        <section class="folio-page folio-stack" id="skills" aria-labelledby="skills-title">
          <h2 id="skills-title">기술과 적용 사례</h2>
          <div class="stack-columns">{"".join(skills)}</div>
        </section>
    """


def project_gallery():
    entries = []
    for project in FEATURED_PROJECTS:
        project_id = project["id"]
        image = pcb_image("") if project_id == "autolabel" else evidence(project, base="", preview=True)
        entries.append(f"""
          <li class="work-item work-item-{project_id}" id="preview-{project_id}">
            <a class="work-link" href="cases/{project_id}/" aria-labelledby="{project_id}-work-title" aria-describedby="{project_id}-work-service {project_id}-work-role {project_id}-work-proof">
              <div class="work-copy">
                <p class="work-meta">{escape(project["type"])} <span>{escape(project["period"])}</span></p>
                <h3 id="{project_id}-work-title">{escape(project["title"])}</h3>
                <p class="work-service" id="{project_id}-work-service">{escape(project["listing_service"])}</p>
                <dl class="work-facts">
                  <div><dt>맡은 일</dt><dd id="{project_id}-work-role">{escape(project["listing_role"])}</dd></div>
                  <div><dt>검증</dt><dd id="{project_id}-work-proof">{verification_summary(project)}</dd></div>
                </dl>
                <span class="work-action">상세 보기 <span aria-hidden="true">→</span></span>
              </div>
              <div class="work-visual work-visual-{project_id}" aria-hidden="true">{image}</div>
            </a>
          </li>""")
    return f"""
      <section class="folio-page project-gallery" id="projects" aria-labelledby="projects-title">
        <h2 id="projects-title">대표 프로젝트</h2>
        <ul class="work-list" id="featured-title">{"".join(entries)}</ul>
      </section>
    """


def archive():
    entries = "".join(
        f"""
          <li id="preview-{project['id']}">
            <a href="cases/{project['id']}/">
              <div><p class="archive-type">{escape(project["type"])}</p>
              <h3>{escape(project["title"])}</h3>
              <p>{escape(project["listing_role"])}</p></div>
              <span class="archive-meta">{escape(project["period"])}</span>
              {ARROW}
            </a>
          </li>"""
        for project in OTHER_PROJECTS
    )
    return f"""
      <section class="folio-page folio-archive" aria-labelledby="other-projects-title">
        <h2 id="other-projects-title">다른 프로젝트</h2>
        <ul class="archive-list">{entries}</ul>
      </section>
    """


def homepage():
    description = "AI 서비스와 컴퓨터비전 개발자 유승원의 소개와 프로젝트 포트폴리오."
    work = f'<div id="all-projects">{project_gallery()}{archive()}</div>'
    return page("유승원 · AI 서비스와 컴퓨터비전 개발", description, cover() + profile() + work)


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
    lead_links = set(project.get("lead_links", []))
    actions = "".join(
        f'<a href="{escape(url)}">{escape(label)} {ARROW}</a>'
        for label, url in project.get("links", [])
        if label in lead_links
    )
    source_actions = f'<nav class="case-evidence-links" aria-label="대표 공개 자료">{actions}</nav>' if actions else ""
    visual = evidence(project, base=base, eager=True)
    media_detail = ""
    if project_id == "autolabel":
        media_detail = f"""
          <details class="case-zoom">
            <summary>PCB 결함 표시 확대 보기</summary>
            {pcb_preview(base)}
          </details>
        """
    return f"""
      <header class="folio-page chapter-opener" id="overview">
        <a class="case-return" href="{overview_href(f'preview-{project_id}', base=base)}">← 프로젝트 목록</a>
        <h1 class="chapter-title" id="chapter-title">{escape(project["title"])}</h1>
        <p class="chapter-meta"><span>{escape(project["type"])}</span><span>{escape(project["period"])}</span></p>
        <p class="chapter-summary">{escape(project["summary"])}</p>
        <div class="chapter-preview">
          <div class="chapter-media">{visual}</div>
          <dl class="chapter-facts">
            <div><dt>맡은 일</dt><dd>{escape(project["listing_role"])}</dd></div>
            <div>
              <dt>검증</dt>
              <dd>{verification_summary(project)}<a class="chapter-proof-link" href="#verification">검증 근거 보기 <span aria-hidden="true">↓</span></a></dd>
            </div>
          </dl>
        </div>
        {media_detail}
        {source_actions}
      </header>
    """


def case_flow(project):
    items = "".join(
        f'<li><strong>{escape(title)}</strong><span>{escape(description)}</span></li>'
        for title, description in project["flow"]
    )
    return f"""<figure class="case-flow">
        <figcaption>{escape(project["flow_title"])}</figcaption>
        <ol role="list">{items}</ol>
      </figure>"""


def comparison_table(comparison):
    if not comparison:
        return ""
    maximum = max(row[2] for row in comparison["rows"])
    rows = "".join(
        f"""<tr>
          <th scope="row">{escape(label)}<span>{escape(settings)}</span></th>
          <td><strong>{candidates}개</strong><span class="comparison-bar" style="--bar-width: {candidates / maximum:.1%}" aria-hidden="true"></span></td>
        </tr>"""
        for label, settings, candidates in comparison["rows"]
    )
    return f"""<figure class="case-comparison" aria-labelledby="comparison-title">
        <figcaption>
          <h3 id="comparison-title">{escape(comparison["title"])}</h3>
          <p>{escape(comparison["context"])}</p>
        </figcaption>
        <table aria-labelledby="comparison-title">
          <thead><tr><th scope="col">설정</th><th scope="col">검수 후보</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
        <p>{escape(comparison["note"])}</p>
      </figure>"""


def render_chapter(project, *, base):
    implementation = "".join(
        f'<li><h3>{escape(title)}</h3><p>{escape(body)}</p></li>'
        for title, body in project["steps"]
    )
    checks = "".join(
        f"""<li>
          <h3>{escape(title)}</h3>
          <dl>
            <div><dt>어떻게 확인했나</dt><dd>{escape(method)}</dd></div>
            <div><dt>확인한 내용</dt><dd>{escape(observation)}</dd></div>
          </dl>
        </li>"""
        for title, method, observation in project["checks"]
    )
    result = ""
    if "metric" in project:
        result += metric_summary(project)
    result += sample_list(project)
    if note := project.get("verification_note"):
        result += f'<p class="evidence-note">{escape(note)}</p>'
    figure = f'<div class="result-panel">{result}</div>' if result else ""
    stack_label = "작업 방식" if project["id"] == "character" else "사용 기술"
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
        </section>
        <section class="folio-page chapter-spread" id="implementation" aria-labelledby="implementation-title">
          {section_heading("구현과 판단", project["decision"], "implementation-title")}
          <p class="case-prose">{escape(project["design_reason"])}</p>
          {scope}
          {case_flow(project)}
          <div class="case-stack"><h3>{stack_label}</h3>{tags(project["stack"], stack_label)}</div>
          <ol class="spread-steps" role="list">{implementation}</ol>
        </section>
        <section class="folio-page chapter-spread" id="verification" aria-labelledby="verification-title">
          {section_heading("검증", project["verification_title"], "verification-title")}
          {figure}
          {comparison_table(project.get("comparison"))}
          <ul class="spread-checks" role="list">{checks}</ul>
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
          <a href="#overview">개요</a><a href="#problem">문제</a>
          <a href="#implementation">구현과 판단</a><a href="#verification">검증</a>
        </nav>
        <div class="case-content">
          {render_chapter(project, base=base)}
          {source_section}
          <nav class="folio-page case-nav" aria-label="프로젝트 탐색">
            <a href="{overview_href("projects", base=base)}">← 프로젝트 목록</a>{next_link}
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
