# 유승원 · 소프트웨어 개발자

[웹 포트폴리오](https://seung-won-yu.github.io/portfolio/) · [프로젝트](https://seung-won-yu.github.io/portfolio/#work) · [경력과 기술](https://seung-won-yu.github.io/portfolio/#career)

교육기관 웹사이트의 백엔드를 개발하고 팀원의 코드를 검토했습니다. 평일에 주말 낚시를 계획할 때 쓰는 **해왕**과, 기획서가 바뀌어도 개발팀이 처음 합의한 내용을 확인할 수 있는 **이음**을 만들었습니다.

## 대표 프로젝트

### [교육기관 웹사이트와 통합 CMS](https://seung-won-yu.github.io/portfolio/cases/education/)

팀원 8명에게 기능별로 티켓을 나눠도 같은 파일을 고치면서 충돌이 났습니다. [파일별 수정 담당자와 검토자](https://seung-won-yu.github.io/portfolio/cases/education/#team)를 따로 정하고, 수정 요청을 반영한 코드를 다시 확인한 뒤 병합했습니다.

- [초안 충돌 재현](https://seung-won-yu.github.io/portfolio/cases/education/#draft) · 동료의 PR에서 예전 초안을 게시하면 새 항목이 사라지는 문제를 발견했습니다. 변경 내용이 초안에 반영된 경우에만 기준 버전을 갱신하도록 고쳤습니다.
- [방문 통계 비교](https://seung-won-yu.github.io/portfolio/cases/education/#stats) · 네 기간의 종료일이 같아 기기와 방문자별로 마지막 방문일을 한 번만 구했습니다. 전체 순방문자 집계도 개선해 관리자 홈 응답 시간이 **600ms에서 217ms**로 줄었습니다. 로컬 방문 기록 45만 건으로 30회 측정한 중앙값입니다.
- [재배포 장애와 인계](https://seung-won-yu.github.io/portfolio/cases/education/#deploy) · 임시 작업 경로를 복사 대상 밖으로 옮긴 뒤 팀과 함께 신규 설치 2회와 재배포 5회를 확인했습니다.

### [해왕 · 낚시 출조 플래너](https://seung-won-yu.github.io/portfolio/cases/haewang/)

물때와 날씨를 날짜별로 비교하는 서비스를 직접 기획하고 개발해 운영합니다. 주간 예보에서 하루치 물때가 빠지면 나머지 6일의 결과는 유지하고 누락된 날짜만 다시 요청합니다.

[누락 날짜를 바꿔 보기](https://seung-won-yu.github.io/portfolio/cases/haewang/#retry-demo) · [부분 실패와 관측소 변경 검증](https://seung-won-yu.github.io/portfolio/cases/haewang/#verification) · [해왕 열기](https://haewang.141.147.162.50.sslip.io/)

### [에스파·라이즈 AI 캐릭터](https://seung-won-yu.github.io/portfolio/cases/character/)

금지한 주제도 표현을 바꾸면 답하는 문제가 있었습니다. 팬과 나눌 질문의 범위를 정하고, 그 밖의 질문에는 미리 작성한 답변을 쓰도록 프롬프트를 설계했습니다. 일반 질문과 우회 질문을 다시 넣어 두 경우를 구분하는지 확인했습니다.

[질문별 답변 비교](https://seung-won-yu.github.io/portfolio/cases/character/#question-route) · [가상 대화로 보는 말투 차이](https://seung-won-yu.github.io/portfolio/cases/character/#dialogue) · [대화와 음성 검수](https://seung-won-yu.github.io/portfolio/cases/character/#verification)

## 그 외 프로젝트

| 프로젝트 | 직접 내린 판단 |
| --- | --- |
| [에이전트 키트](https://seung-won-yu.github.io/claude-agent-kit/) | Claude Code와 Codex가 요청에 맞는 스킬과 에이전트를 고르도록 설정을 짜고, 새 모델에 맞춰 고친 뒤 같은 요청으로 다시 쟀습니다. |
| [이음](https://seung-won-yu.github.io/portfolio/cases/handoff/) | 인계 시점의 기획서 사본을 남기고, 이전 버전의 티켓을 수락할 수 없도록 서버에서 버전을 확인했습니다. |
| [AutoLabel](https://seung-won-yu.github.io/portfolio/cases/autolabel/#comparison) | DeepPCB 500장에서 표시 기준을 낮추면 누락이 523개 줄지만 오탐이 1,471개 늘어 기본값을 유지했습니다. |
| [생활연구소 · AI 블로그 자동화](https://seung-won-yu.github.io/portfolio/cases/blog/) | 검색 질문을 자동으로 모아 기존 글과 대조합니다. 이미 다룬 질문은 원문을 보완하고 새 질문은 AI와 함께 [블로그](https://won0322.tistory.com/)에 씁니다. |
| [AIVIS](https://seung-won-yu.github.io/portfolio/cases/aivis/#pose-demo) | 앉는 동작과 구분하기 위해 낙상 자세가 1초 이상 이어질 때만 낙상으로 판정했습니다. |

## 이 저장소의 구조

웹 포트폴리오의 **원본과 GitHub Pages 배포 파일**을 함께 관리합니다.

| 경로 | 역할 |
| --- | --- |
| [projects.json](projects.json) | 프로젝트별 소개, 담당 업무, 검증 내용 |
| [templates/home.html](templates/home.html) · [templates/education.html](templates/education.html) | 메인과 교육기관 상세의 원본 템플릿 |
| [build.py](build.py) | 공통 HTML 생성, 상세 구성, 이전 주소 연결 |
| [index.html](index.html) · [cases/](cases/) | 생성된 메인과 상세 페이지, 이전 주소용 리디렉션 |
| [assets/](assets/) | 화면 캡처, 시연 영상, 글꼴과 아이콘 |

### 로컬 실행

Python 3.9 이상에서 표준 라이브러리만 사용합니다. 저장소 루트에서 실행한 뒤 [로컬 사이트](http://127.0.0.1:8000/)를 엽니다.

```sh
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1
```

내용을 수정할 때는 원본을 편집하고 HTML을 다시 생성합니다. 메인만 생성할 때는 `python3 build.py --home-only`, 상세만 생성할 때는 `python3 build.py --cases-only`를 사용합니다. GitHub Pages는 `main` 브랜치의 루트에서 배포합니다.

글꼴과 아이콘 라이선스 · [Gowun Batang](assets/fonts/GowunBatang-OFL.txt) · [Wanted Sans](assets/fonts/WantedSans-OFL.txt) · [Devicon](assets/devicon/LICENSE)
