# 유승원 개발 포트폴리오

AI 서비스, 컴퓨터비전, 웹·자동화 프로젝트의 구현과 검증 기록을 정리한 정적 웹사이트입니다.

[공개 포트폴리오](https://seung-won-yu.github.io/portfolio/)

## 로컬 미리보기

```sh
python3 build.py
python3 -m http.server 8000
```

브라우저에서 `http://localhost:8000`을 엽니다. 프로젝트 내용과 공개 자료는 `projects.json`에서 관리합니다. `build.py`에 공통 레이아웃과 시각자료 구조가 있고, 색상·타이포그래피·간격·모션은 `styles.css`에서 관리합니다.

메인 페이지는 프로필, 기술 스택, 프로젝트 순으로 이어집니다. 상단 메뉴로 각 구역에 바로 이동할 수 있고, 기존 `skills.html`과 `projects.html` 주소는 같은 구역으로 연결됩니다. 프로젝트는 대표 사례 세 개와 다른 작업 세 개로 나뉘며, 각 항목에서 상세 사례로 이동합니다. 다른 작업은 시작월 최신순으로 정리하고 시작월 미확인 작업에는 최근 작업월을 표기합니다. AutoLabel 상세에서는 PCB 결함 후보 확대와 전체 검수 화면을 볼 수 있습니다. 사례의 내부 목차를 통해 문제, 구현과 판단, 검증으로 이동할 수 있습니다.

GitHub Pages는 `main` 브랜치의 루트를 게시합니다. 한글 서체는 [Wanted Sans Variable 1.0.3](https://github.com/wanteddev/wanted-sans/releases/tag/v1.0.3)이며 [SIL Open Font License](assets/fonts/WantedSans-OFL.txt)를 따릅니다. 기술 로고는 [Devicon 2.17.0](https://github.com/devicons/devicon) 배포본의 SVG와 [MIT 라이선스](assets/devicon/LICENSE)를 포함합니다.

프로젝트 상세 주소는 `cases/autolabel/`처럼 폴더 단위로 제공하고, 이전 `cases/autolabel.html` 주소도 해당 상세 페이지로 연결합니다. 캐시 갱신용 버전은 CSS와 JavaScript를 불러올 때 사용합니다.
