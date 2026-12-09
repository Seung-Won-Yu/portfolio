from hashlib import sha256
from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
PROJECT_BY_ID = {project["id"]: project for project in PROJECTS}
GITHUB = "https://github.com/Seung-Won-Yu"
STYLE_VERSION = sha256((ROOT / "styles.css").read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = sha256((ROOT / "portfolio.js").read_bytes()).hexdigest()[:10]
ARROW = '<span class="arrow" aria-hidden="true">↗</span>'


def page(title, description, content, *, detail=False):
    base = "../" if detail else ""
    home = f"{base}index.html"
    nav_home = home if detail else ""
    body_class = "detail-page" if detail else "home-page"
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#171229">
  <meta name="description" content="{escape(description)}">
  <title>{escape(title)}</title>
  <link rel="icon" href="{base}assets/icon.png" type="image/png">
  <link rel="preload" href="{base}assets/fonts/PretendardVariable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{base}styles.css?v={STYLE_VERSION}">
  <script src="{base}portfolio.js?v={SCRIPT_VERSION}" defer></script>
</head>
<body class="{body_class}">
  <a class="skip" href="#main">본문으로 이동</a>
  <header class="site-header">
    <div class="wrap header-row">
      <a class="brand" href="{home}"><span class="brand-mark" aria-hidden="true">SW</span>유승원</a>
      <nav aria-label="주 메뉴">
        <a href="{nav_home}#projects">프로젝트</a>
        <a href="{nav_home}#skills">기술</a>
        <a href="{nav_home}#profile">프로필</a>
        <a href="{nav_home}#contact">연락처</a>
      </nav>
      <a class="header-github" href="{GITHUB}">GitHub {ARROW}</a>
    </div>
  </header>
  <main id="main">{content}</main>
  <footer class="site-footer" id="contact">
    <div class="wrap footer-row">
      <div><h2>유승원</h2><p>AI 서비스 · 컴퓨터비전 개발</p></div>
      <div class="footer-links">
        <a href="{nav_home}#projects">프로젝트</a>
        <a href="{GITHUB}">GitHub {ARROW}</a>
      </div>
    </div>
  </footer>
</body>
</html>
"""


def tag_list(names):
    return "".join(f"<li>{escape(name)}</li>" for name in names)


def tags(names, label="사용 기술"):
    return f'<ul class="tags" aria-label="{label}">{tag_list(names)}</ul>'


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


def sample_list(project):
    samples = project.get("evaluation_samples")
    if not samples:
        return ""
    return '<dl class="samples">' + "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>'
        for label, value in samples
    ) + "</dl>"


def hero():
    project = PROJECT_BY_ID["autolabel"]
    screenshot = img("", "autolabel", "PCB 결함 후보와 검수 상태를 보여주는 AutoLabel 공개 데모", 646, 447, eager=True)
    return f"""
      <section class="hero" aria-labelledby="headline">
        <div class="wrap hero-grid">
          <div class="hero-copy">
            <p class="hero-role">AI 서비스 · 컴퓨터비전 개발자</p>
            <h1 id="headline">AI 결과를,<br>쓸 수 있게.</h1>
            <p class="hero-intro">이미지 라벨링과 CCTV 안전 관제 기능을 개발했습니다. 에스파·라이즈 캐릭터 대화에서는 프롬프트와 보이스를 설계하고 응답 품질을 검증했습니다.</p>
            <div class="hero-actions">
              <a class="button hero-primary" href="#projects">대표 프로젝트 <span aria-hidden="true">↓</span></a>
              <a class="hero-profile" href="#profile">프로필</a>
            </div>
          </div>
          <div class="hero-visual">
            <div class="inspector" data-inspector>
              <div class="inspector-bar">
                <span class="inspect-title"><i aria-hidden="true"></i>AutoLabel</span>
                <div class="inspect-tabs" role="tablist" aria-label="AutoLabel 자료" hidden>
                  <button type="button" id="inspect-screen-tab" role="tab" aria-selected="true" aria-controls="inspect-screen">작업 화면</button>
                  <button type="button" id="inspect-results-tab" role="tab" aria-selected="false" tabindex="-1" aria-controls="inspect-results">검증 결과</button>
                </div>
              </div>
              <div class="inspect-views">
                <figure class="inspect-view inspect-image" id="inspect-screen" role="tabpanel" aria-labelledby="inspect-screen-tab">
                  {screenshot}
                  <figcaption class="sr-only">객체 후보와 사람이 검수할 항목을 표시한 공개 데모</figcaption>
                </figure>
                <div class="inspect-view inspect-results" id="inspect-results" role="tabpanel" aria-labelledby="inspect-results-tab" hidden>
                  {metric_summary(project)}
                  {sample_list(project)}
                </div>
              </div>
              <noscript><div class="inspect-fallback">{metric_summary(project)}</div></noscript>
              <a class="inspect-footer" href="cases/autolabel.html"><span>PCB 결함 라벨링 · 개인 개발</span><span>사례 보기 {ARROW}</span></a>
            </div>
          </div>
        </div>
      </section>
    """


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


def autolabel_flow():
    return """
      <figure class="feature-flow">
        <figcaption>AutoLabel 구현 흐름</figcaption>
        <ol>
          <li><div class="flow-mark flow-detect" aria-hidden="true"><i></i></div><strong>결함 후보 제안</strong><span>Grounding DINO · SAM</span></li>
          <li><div class="flow-mark flow-review" aria-hidden="true"><i></i></div><strong>수정과 승인</strong><span>검수 화면</span></li>
          <li><div class="flow-mark flow-eval" aria-hidden="true"><i></i></div><strong>학습과 교체 평가</strong><span>YOLO</span></li>
        </ol>
      </figure>
    """


def featured_projects():
    rows = []
    for project_id in ("autolabel", "character", "aivis"):
        project = PROJECT_BY_ID[project_id]
        visual = autolabel_flow() if project_id == "autolabel" else evidence(project, base="")
        metric = metric_summary(project) if "metric" in project else (
            f'<p class="feature-check"><strong>검증</strong> {escape(project["highlight"])}</p>'
        )
        rows.append(f"""
          <article class="feature feature-{project_id}" aria-labelledby="featured-{project_id}">
            {visual}
            <div class="feature-copy">
              <p class="project-meta">{escape(project["type"])} <span>{escape(project["period"])}</span></p>
              <h3 id="featured-{project_id}">{escape(project["title"])}</h3>
              <p class="feature-summary">{escape(project["summary"])}</p>
              <p class="feature-role"><strong>내 역할</strong>{escape(project["role"])}</p>
              {metric}
              <a class="text-link" href="cases/{project_id}.html" aria-label="{escape(project['title'])} 상세 보기">구현과 검증 보기 {ARROW}</a>
            </div>
          </article>""")
    return f"""
      <section class="wrap featured section" id="projects" aria-labelledby="featured-title">
        <header class="section-head">
          <h2 id="featured-title">대표 프로젝트</h2>
          <a class="text-link" href="#all-projects">전체 프로젝트 <span aria-hidden="true">↓</span></a>
        </header>
        {''.join(rows)}
      </section>
    """


def archive():
    rows = []
    for project in PROJECTS:
        rows.append(f"""
          <li class="work-row" data-category="{escape(project['category'])}">
            <a href="cases/{project['id']}.html">
              <span class="work-period">{escape(project["period"])}</span>
              <div><h3>{escape(project['title'])}</h3><p>{escape(project['summary'])}</p></div>
              <span class="work-category">{escape(project['category'])}</span>
              {ARROW}
            </a>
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
        ("컴퓨터비전", "객체 후보 생성, 라벨 검수, 검출 모델 평가, CCTV 위험 탐지를 구현했습니다.",
         ("Python", "Grounding DINO", "SAM", "YOLO", "YOLO Pose", "AdaFace", "FAISS"),
         (("autolabel", "AutoLabel"), ("aivis", "AIVIS"))),
        ("웹 서비스 개발", "운영자용 검색·페이지 이동과 상태별 안내를 개발하고, 인계 전후의 변경점을 비교했습니다.",
         ("Java", "Spring", "MyBatis", "PostgreSQL", "React", "TypeScript", "Express", "SQLite"),
         (("education", "교육기관 웹사이트"), ("handoff", "기획·개발 협업 도구"))),
        ("자동화·AI 품질", "정기 수집과 원고 검수를 연결하고, 같은 질문을 재입력해 캐릭터 응답의 수정 여부를 확인했습니다.",
         ("Python", "GitHub Actions", "Playwright", "응답 회귀 검증"),
         (("blog", "블로그 초안 자동화"), ("character", "캐릭터 대화 QA"))),
    )
    rows = []
    for title, intro, tools, examples in areas:
        related = "".join(f'<a href="cases/{slug}.html">{escape(label)} {ARROW}</a>' for slug, label in examples)
        rows.append(f"""
          <article class="skill-row">
            <h3>{escape(title)}</h3>
            <div><p>{escape(intro)}</p>{tags(tools, "기술과 검증 방법")}</div>
            <div class="skill-links">{related}</div>
          </article>""")
    return f"""
      <section class="section wrap" id="skills" aria-labelledby="skills-title">
        <header class="section-head"><h2 id="skills-title">기술과 적용 사례</h2></header>
        <div class="skill-rows">{''.join(rows)}</div>
      </section>
    """


def profile():
    photo = img("", "profile", "유승원 프로필 사진", 1086, 1448)
    return f"""
      <section class="section profile-section" id="profile" aria-labelledby="profile-title">
        <div class="wrap profile-grid">
          <figure class="profile-photo">{photo}</figure>
          <div class="profile-copy">
            <p class="project-meta">프로필</p>
            <h2 id="profile-title">유승원</h2>
            <p>이스트소프트에서 AI 캐릭터의 프롬프트·보이스·응답 QA를 맡았고, 현재 교육기관 웹사이트 운영 기능을 개발하고 있습니다. 인공지능사관학교 팀 프로젝트에서는 영상 속 작업자 식별과 보호구·낙상 판단을 담당했습니다.</p>
            <dl>
              <div><dt>실무</dt><dd>이스트소프트 · AI 캐릭터 대화 및 웹 운영 기능</dd></div>
              <div><dt>교육</dt><dd>인공지능사관학교 6기 컴퓨터비전 과정</dd></div>
              <div><dt>수상</dt><dd><strong>대상(광주광역시장상)</strong><br>인공지능사관학교 6기 성과발표회 및 수료식 · 2025.12</dd></div>
            </dl>
          </div>
        </div>
      </section>
    """


def homepage():
    description = "유승원 개발 포트폴리오. AI 캐릭터 응답 QA, 컴퓨터비전, 웹 서비스와 업무 자동화 프로젝트의 구현·검증 기록."
    return page("유승원 · AI 서비스와 컴퓨터비전 개발", description,
                hero() + featured_projects() + archive() + technical_skills() + profile())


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
    sources = "".join(
        f'<li><a href="{escape(url)}">{escape(label)} {ARROW}</a></li>'
        for label, url in project.get("links", [])
    )
    source_section = f'<section class="case-sources"><h2>공개 자료</h2><ul>{sources}</ul></section>' if sources else ""
    next_link = (
        f'<a href="{following["id"]}.html"><span>다음 프로젝트</span><strong>{escape(following["title"])} {ARROW}</strong></a>'
        if following else ""
    )
    return page(f'{project["title"]} · 유승원', project["summary"], f"""
      <article class="case case-{project['id']}">
        <header class="case-head">
          <div class="wrap">
            <a class="back-link" href="../index.html#all-projects"><span aria-hidden="true">←</span> 프로젝트 목록</a>
            <div class="case-heading">
              <div><p class="project-meta">{escape(project["category"])}</p><h1>{title}</h1><p class="case-summary">{escape(project["summary"])}</p></div>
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
          <nav class="case-nav" aria-label="프로젝트 탐색"><a href="../index.html#all-projects"><span aria-hidden="true">←</span> 전체 프로젝트</a>{next_link}</nav>
        </div>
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
