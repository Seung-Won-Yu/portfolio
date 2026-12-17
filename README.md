# 유승원 · 웹 백엔드와 AI 서비스

[포트폴리오 보기](https://seung-won-yu.github.io/portfolio/) · [커리어](https://seung-won-yu.github.io/portfolio/#career) · [기술 스택](https://seung-won-yu.github.io/portfolio/#skills) · [프로젝트](https://seung-won-yu.github.io/portfolio/#projects)

교육기관 웹사이트와 CMS의 기획·개발을 총괄하고 Java와 Spring으로 백엔드를 개발했습니다. 에스파·라이즈 AI 캐릭터 프로젝트에서는 멤버별 대화와 음성을 설계했습니다.

## 실무 프로젝트

### 교육기관 웹사이트·CMS

- [팀 운영과 서버 인계](https://seung-won-yu.github.io/portfolio/cases/education/#delivery) · 팀원 8명과 지원자 중심의 사이트를 설계했습니다. PR 검수 기준을 정하고 팀과 함께 서버 설치 2회와 재배포 5회를 검증한 뒤 운영 문서 4종을 인계했습니다.
- [병목 진단](https://seung-won-yu.github.io/portfolio/cases/education/#problem) · [네 기간의 집계 결과와 SQL](https://seung-won-yu.github.io/portfolio/cases/education/#query) · 기기별 방문 통계 조회를 4회에서 1회로 줄이고 전체 순방문자 집계도 개선했습니다. 캐시는 관리자 홈에만 적용했습니다. [로컬 측정 결과](https://seung-won-yu.github.io/portfolio/cases/education/#verification)
- [코드 리뷰와 회귀 테스트](https://seung-won-yu.github.io/portfolio/cases/education/#review) · 팀원 PR에서 오래된 초안이 최신 글을 덮어쓰는 오류와 백업 목록 누락을 찾아 고쳤습니다.

### 에스파·라이즈 AI 캐릭터

- [세 상황에서 두 가상 캐릭터의 답변 비교](https://seung-won-yu.github.io/portfolio/cases/character/#dialogue) · 금지 규칙만으로 말투를 유지하기 어려워 답변 범위와 캐릭터별 말끝을 정하고 상황별 예시 문답을 만들었습니다.
- [대화와 음성 검수](https://seung-won-yu.github.io/portfolio/cases/character/#verification) · 질문 의도와 말투를 따로 평가하고, 같은 상황에서 발음과 음색이 다른 후보를 비교했습니다.

## 개인·팀 프로젝트

- [이음](https://seung-won-yu.github.io/portfolio/cases/handoff/) · 대시보드에서 먼저 확인할 일을 골라 티켓의 완료 기준과 연결 문단을 열고, [전달한 스크린샷의 변경 지점](https://seung-won-yu.github.io/portfolio/cases/handoff/#changes)을 회차별로 비교하는 협업 도구
- [해왕](https://seung-won-yu.github.io/portfolio/cases/haewang/) · 낚시를 다니며 물때표와 날씨 앱을 오가던 불편에서 출발해, 주간 물때 비교, 저장한 예보와 최신 예보의 비교, 출조 계획·조과 기록을 직접 기획하고 개발한 모바일 웹 앱 · [Oracle Cloud 운영판 열기](https://haewang.141.147.162.50.sslip.io/)
- [AI 기반 콘텐츠 운영 자동화 플랫폼](https://seung-won-yu.github.io/portfolio/cases/blog/) · [하루의 생활연구소](https://won0322.tistory.com/)의 검색어 분석, AI 원고 제작, 비교 수치 검사와 Playwright 화면 검수를 자동화했습니다. 발행 도구에서 새 원고와 기존 글 보완을 구분해 직접 발행합니다.
- [AutoLabel](https://seung-won-yu.github.io/portfolio/cases/autolabel/) · 이미지 검수와 모델 재학습을 연결한 로컬 웹 앱 · [맞춤 검색을 기본값으로 채택하지 않은 이유](https://seung-won-yu.github.io/portfolio/cases/autolabel/#search-trial)
- [AIVIS](https://seung-won-yu.github.io/portfolio/cases/aivis/) · 작업자 식별과 보호구 미착용, 낙상 탐지를 담당한 산업안전 관제 팀 프로젝트

<details>
<summary>사이트 구성과 로컬 실행</summary>

프로젝트 내용은 [projects.json](projects.json), HTML 생성 코드는 [build.py](build.py)에 있습니다. Python 3.9 이상에서 별도 패키지 없이 실행할 수 있습니다.

```sh
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1
```

브라우저에서 `http://127.0.0.1:8000/`을 엽니다. GitHub Pages는 `main`의 루트에서 정적 페이지를 제공합니다.

[Gowun Batang](assets/fonts/GowunBatang-OFL.txt) · [Wanted Sans](assets/fonts/WantedSans-OFL.txt) · [Devicon](assets/devicon/LICENSE)

</details>
