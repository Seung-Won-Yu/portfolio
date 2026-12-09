# 유승원 개발 포트폴리오

AI 서비스, 컴퓨터비전, 웹·자동화 프로젝트의 구현과 검증 기록을 정리한 정적 웹사이트입니다.

## 로컬 미리보기

```sh
python3 build.py
python3 -m http.server 8000
```

브라우저에서 `http://localhost:8000`을 엽니다. 프로젝트 내용과 공개 자료는 `projects.json`에서 관리합니다. `build.py`에 공통 레이아웃과 시각자료 구조가 있고, 색상·타이포그래피·간격·모션은 `styles.css`에서 관리합니다.

첫 화면은 프로필입니다. `skills.html`에서 기술과 적용 사례를 보고, `projects.html`에서 프로젝트를 살펴볼 수 있습니다. 대표 프로젝트 탭에서는 AutoLabel, 에스파·라이즈, AIVIS를 한 번에 하나씩 열 수 있습니다. AutoLabel 탭은 PCB 결함 후보가 표시된 공개 데모 화면을 확대해 보여줍니다. 전체 프로젝트는 시작월 최신순으로 정리하고 시작월 미확인 작업에는 최근 작업월을 표기합니다. 사례의 내부 목차를 통해 문제, 구현과 판단, 검증으로 이동할 수 있습니다.

GitHub Pages는 `main` 브랜치의 루트를 게시합니다. 한글 서체로는 SIL Open Font License의 [Pretendard](assets/fonts/OFL.txt)를 사용했습니다.
