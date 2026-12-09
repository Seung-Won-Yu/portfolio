from hashlib import sha256
from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
GITHUB = "https://github.com/Seung-Won-Yu"
STYLE_VERSION = sha256((ROOT / "styles.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((ROOT / "portfolio.js").read_bytes()).hexdigest()[:10]


def page(title, content, *, detail=False):
    base = "../" if detail else ""
    home = f"{base}index.html"
    nav_home = home if detail else ""
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f7f8fc">
  <meta name="description" content="유승원 개발 포트폴리오. AI 서비스, 컴퓨터비전, 웹 운영과 자동화의 구현·검증 사례.">
  <title>{escape(title)}</title>
  <link rel="icon" href="{base}assets/icon.png" type="image/png">
  <link rel="preload" href="{base}assets/fonts/PretendardVariable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{base}styles.css?v={STYLE_VERSION}">
  <script src="{base}portfolio.js?v={SCRIPT_VERSION}" defer></script>
</head>
<body>
  <a class="skip" href="#main">본문으로 이동</a>
  <header class="site-header">
    <div class="wrap header-row">
      <a class="brand" href="{home}"><span>SW</span>유승원</a>
      <nav aria-label="주 메뉴">
        <a href="{nav_home}#projects">프로젝트</a>
        <a href="{nav_home}#skills">기술</a>
        <a href="{nav_home}#profile">프로필</a>
        <a href="{nav_home}#contact">연락처</a>
      </nav>
    </div>
  </header>
  <main id="main">{content}</main>
  <footer class="site-footer" id="contact">
    <div class="wrap footer-row">
      <div><h2>연락처</h2><p>유승원 · AI 서비스와 컴퓨터비전 개발</p></div>
      <div class="contact-links"><a href="{GITHUB}">GitHub 프로필</a></div>
    </div>
  </footer>
</body>
</html>
"""


def tag_list(names):
    return "".join(f"<li>{escape(name)}</li>" for name in names)


def img(base, name, alt, width, height, *, eager=False):
    return (
        f'<img src="{base}assets/{name}.jpg" alt="{escape(alt)}" '
        f'width="{width}" height="{height}" loading="{"eager" if eager else "lazy"}" decoding="async">'
    )


def project_card(project):
    return f"""
      <li class="work-card" data-category="{escape(project['category'])}">
        <a href="cases/{project['id']}.html">
          <span class="work-type">{escape(project['category'])}</span>
          <div class="work-identity"><h3>{escape(project['title'])}</h3><p class="work-date">{escape(project['period'])}</p></div>
          <p class="work-summary">{escape(project['summary'])}</p>
          <span class="work-link">사례 보기</span>
        </a>
      </li>
    """


def showcase():
    selected = {project["id"]: project for project in PROJECTS}
    titles = (("autolabel", "AutoLabel"), ("aivis", "AIVIS"), ("character", "캐릭터 대화"))
    controls = []
    panels = []
    for index, (project_id, short_title) in enumerate(titles):
        project = selected[project_id]
        stack_label = "작업 방식" if project_id == "character" else "사용 기술"
        controls.append(
            f'<button type="button" role="tab" id="tab-{project_id}" aria-selected="{str(index == 0).lower()}" '
            f'tabindex="{0 if index == 0 else -1}" aria-controls="work-{project_id}">{escape(short_title)}</button>'
        )
        proof = ""
        if "metric" in project:
            value, label, context = map(escape, project["metric"])
            proof = f'<p class="stage-proof"><strong>{value}</strong> <span>{label}</span><small>{context}</small></p>'
        panels.append(f"""
          <article class="showcase-panel" id="work-{project_id}" role="tabpanel" aria-labelledby="tab-{project_id}" {"hidden" if index else ""}>
            {evidence(project, base="", eager=index == 0)}
            <div class="stage-copy">
              <p class="stage-type">{escape(project["category"])} · {escape(project["type"])}</p>
              <h3>{escape(project["title"])}</h3>
              <p class="stage-role"><strong>담당 역할</strong>{escape(project["role"])}</p>
              {proof}
              <div class="stage-tools">
                <p>{stack_label}</p>
                <ul class="tags stage-tags" aria-label="{stack_label}">{tag_list(project["stack"])}</ul>
              </div>
              <a href="cases/{project_id}.html" class="stage-link">구현과 검증 보기</a>
            </div>
          </article>
        """)
    return f"""
      <section class="showcase wrap" aria-labelledby="showcase-title">
        <div class="showcase-bar">
          <h2 id="showcase-title">대표 작업</h2>
          <div class="showcase-controls" role="tablist" aria-label="대표 작업 선택" hidden>{''.join(controls)}</div>
        </div>
        <div class="showcase-stage">{''.join(panels)}</div>
      </section>
    """


def technical_skills():
    areas = (
        (
            "컴퓨터비전",
            "이미지 라벨 검수와 모델 학습을 연결하고, 실시간 영상의 작업자 식별·보호구·낙상 판단을 구현했습니다.",
            ("Python", "Grounding DINO", "SAM", "YOLO", "YOLO Pose", "AdaFace", "FAISS"),
            (("autolabel", "AutoLabel"), ("aivis", "AIVIS")),
        ),
        (
            "웹 서비스 개발",
            "관리자 목록과 계정 상태를 다루고, 인계 전후의 요구사항을 비교하는 도구를 개발했습니다.",
            ("Java", "Spring", "MyBatis", "PostgreSQL", "React", "TypeScript", "Express", "SQLite"),
            (("education", "교육기관 웹사이트"), ("handoff", "기획·개발 협업")),
        ),
        (
            "업무 자동화와 검증",
            "글감 수집부터 초안 검수까지 연결하고, 대화형 AI에서는 동일 입력으로 응답을 재검증했습니다.",
            ("Python", "GitHub Actions", "Playwright", "응답 회귀 검증"),
            (("blog", "블로그 초안 자동화"), ("character", "캐릭터 대화 QA")),
        ),
    )
    cards = []
    for title, intro, tools, examples in areas:
        related = "".join(f'<a href="cases/{slug}.html">{escape(label)}</a>' for slug, label in examples)
        cards.append(f"""
          <article class="skill-card">
            <h3>{escape(title)}</h3>
            <p>{escape(intro)}</p>
            <ul class="tags" aria-label="기술 및 검증 방법">{tag_list(tools)}</ul>
            <div class="skill-links">{related}</div>
          </article>
        """)
    return f"""
      <section class="section skill-section" id="skills" aria-labelledby="skills-title">
        <div class="wrap">
          <div class="section-head"><div><h2 id="skills-title">기술과 적용 사례</h2><p>프로젝트에서 사용한 기술을 맡은 일과 연결했습니다.</p></div></div>
          <div class="skill-grid">{''.join(cards)}</div>
        </div>
      </section>
    """


def homepage():
    photo = img("", "profile", "유승원 프로필 사진", 1086, 1448)
    cases = "".join(project_card(project) for project in PROJECTS)
    filters = "".join(
        f'<button type="button" aria-pressed="{str(label == "전체").lower()}" data-filter="{label}">{label}</button>'
        for label in ("전체", "AI 서비스", "컴퓨터비전", "웹·자동화")
    )
    return page("유승원 · 개발 포트폴리오", f"""
      <section class="hero wrap" aria-labelledby="headline">
        <div>
          <p class="eyebrow">AI 서비스와 컴퓨터비전 개발</p>
          <h1 id="headline">AI 기능을 만들고,<br><span>결과를 검증합니다.</span></h1>
        </div>
        <div class="hero-copy">
          <p class="hero-intro">에스파·라이즈 캐릭터의 응답을 검증했습니다. 이미지 라벨 검수와 작업자 안전 관제 기능도 개발했습니다.</p>
          <div class="actions">
            <a class="button primary" href="#projects">프로젝트 보기</a>
            <a class="button secondary" href="#profile">프로필</a>
          </div>
        </div>
      </section>
      {showcase()}
      <section class="section wrap" id="projects" aria-labelledby="projects-title">
        <div class="section-head">
          <div><h2 id="projects-title">프로젝트</h2><p>시작월 최신순 · 시작월이 확인되지 않은 경우 최근 작업월 기준</p></div>
          <div class="filters" role="group" aria-label="프로젝트 분야 필터" hidden>{filters}</div>
        </div>
        <p class="sr-only" id="filter-status" aria-live="polite"></p>
        <ul class="work-list">{cases}</ul>
      </section>
      {technical_skills()}
      <section class="section profile-section" id="profile" aria-labelledby="profile-title">
        <div class="wrap profile-grid">
          <figure class="profile-photo">{photo}</figure>
          <div class="profile-copy">
            <h2 id="profile-title">프로필</h2>
            <h3>유승원</h3>
            <p>이스트소프트에서 AI 캐릭터의 프롬프트·보이스·응답 QA를 맡았습니다. 교육기관 웹사이트의 운영 기능을 개발하며, 개인 프로젝트 AutoLabel에서 이미지 라벨 검수와 모델 학습을 연결했습니다.</p>
            <dl>
              <div><dt>실무</dt><dd>AI 캐릭터 대화 · 교육기관 웹사이트 운영 기능</dd></div>
              <div><dt>교육</dt><dd>인공지능사관학교 6기 컴퓨터비전 과정</dd></div>
              <div><dt>수상</dt><dd>2025.12 대상(광주광역시장상) · 인공지능사관학교 6기 성과발표회 및 수료식</dd></div>
            </dl>
          </div>
        </div>
      </section>
    """)


def evidence(project, *, base="../", eager=False):
    build = project["visual"]
    if build == "education":
        content = """<div class="diagram app-table">
          <div><strong>게시물 목록</strong><span>검색어 · 공지</span></div>
          <ul><li><span>20</span> 게시물 A</li><li><span>19</span> 게시물 B</li><li><span>18</span> 게시물 C</li></ul>
          <p>첫 페이지 · 끝 페이지 · 표시 건수 변경 시 검색 조건 유지</p>
        </div>"""
    elif build == "handoff":
        content = """<div class="diagram comparison">
          <div><strong>인계 당시</strong><p>문서와 화면 위치<br>완료 조건</p></div>
          <div><strong>변경 후</strong><p>최신 연결 자료<br>수정된 완료 조건</p></div>
          <p>조건 변경 감지 · 담당자 알림 · 해소 시 검토 목록에서 제외</p>
        </div>"""
    elif build == "character":
        a = img(base, "aespa", "에스파 캐릭터 대화 서비스 공개 시작 화면", 301, 550, eager=eager)
        r = img(base, "riize", "라이즈 캐릭터 대화 서비스 공개 시작 화면", 494, 712, eager=eager)
        content = f'<div class="paired">{a}{r}</div>'
    else:
        images = {
            "autolabel": ("autolabel", "AutoLabel 라벨 검수 공개 데모", 646, 447),
            "blog": ("tistory", "기술 블로그 발행 글의 대표 이미지와 본문 일부", 705, 558),
            "aivis": ("aivis-dashboard", "AIVIS 시연의 위험 이벤트와 안전 점수 대시보드", 544, 481),
        }
        content = img(base, *images[build], eager=eager)
    return f'<figure class="evidence {build}"><div class="media">{content}</div><figcaption>{escape(project["caption"])}</figcaption></figure>'


def case_facts(project):
    technology_label = "작업 방식" if project["id"] == "character" else "사용 기술"
    return f"""
        <dl class="facts">
          <div><dt>기간</dt><dd>{escape(project["period"])}</dd></div>
          <div><dt>담당 역할</dt><dd>{escape(project["role"])}</dd></div>
          <div><dt>{technology_label}</dt><dd><ul class="tags">{tag_list(project["stack"])}</ul></dd></div>
        </dl>
    """


def case_page(project, following):
    links = "".join(f'<a class="button secondary" href="{escape(url, quote=True)}">{escape(label)}</a>'
                    for label, url in project.get("links", []))
    blocks = "".join(
        f'<section><h2>{title}</h2><p>{escape(project[key])}</p></section>'
        for key, title in (("problem", "해결할 문제"), ("solution", "직접 구현"), ("verification", "검증"))
    )
    metric = ""
    samples = project.get("evaluation_samples")
    if "metric" in project:
        value, label, condition = map(escape, project["metric"])
        sample_list = ""
        if samples:
            sample_list = "<dl>" + "".join(
                f'<div><dt>{escape(name)}</dt><dd>{escape(amount)}</dd></div>' for name, amount in samples
            ) + "</dl>"
        metric = f'<div class="metric"><strong>{value}</strong><span>{label}</span><small>{condition}</small>{sample_list}</div>'
    next_link = ""
    if following:
        next_link = f'<a href="{following["id"]}.html"><span>다음 프로젝트</span><strong>{escape(following["title"])}</strong></a>'
    actions = f'<div class="actions case-links">{links}</div>' if links else ""
    if samples:
        layout = f"""
          <div class="case-spotlight">
            {evidence(project)}
            <aside class="result" aria-label="평가 결과와 담당 범위">{metric}{case_facts(project)}{actions}</aside>
          </div>
          <div class="case-story case-story-columns">{blocks}</div>
        """
    else:
        layout = f"""
          {case_facts(project)}
          <div class="case-grid">
            <div class="evidence-column">{evidence(project)}{metric}</div>
            <div class="case-story">{blocks}{actions}</div>
          </div>
        """
    return page(f'{project["title"]} · 유승원', f"""
      <article class="case wrap{" evaluation-case" if samples else ""}">
        <header class="case-head">
          <a class="back-link" href="../index.html#projects">프로젝트 목록</a>
          <p class="eyebrow">{escape(project["category"])} · {escape(project["type"])}</p>
          <h1>{escape(project["title"])}</h1>
          <p class="case-summary">{escape(project["summary"])}</p>
        </header>
        {layout}
        <nav class="case-nav" aria-label="프로젝트 탐색"><a href="../index.html#projects">전체 프로젝트</a>{next_link}</nav>
      </article>
    """, detail=True)


def write_page(path, markup):
    path.write_text("\n".join(line.rstrip() for line in markup.splitlines()) + "\n", encoding="utf-8")


def main():
    cases = ROOT / "cases"
    cases.mkdir(exist_ok=True)
    write_page(ROOT / "index.html", homepage())
    for i, project in enumerate(PROJECTS):
        following = PROJECTS[i + 1] if i + 1 < len(PROJECTS) else None
        write_page(cases / f'{project["id"]}.html', case_page(project, following))


if __name__ == "__main__":
    main()
