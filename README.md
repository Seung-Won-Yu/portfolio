# 유승원 개발 포트폴리오

AI 서비스, 컴퓨터비전, 웹·자동화 작업을 정리한 정적 웹사이트입니다.

## 로컬 미리보기

```sh
python3 -m http.server 8000
```

브라우저에서 `http://localhost:8000`을 엽니다. 프로젝트 문구와 증빙 링크는 `projects.json`에서 관리합니다. 수정 후 `python3 build.py`를 실행하면 첫 화면과 상세 페이지가 다시 생성됩니다.

GitHub Pages는 `main` 브랜치의 루트를 게시합니다.

한글 서체에는 SIL Open Font License의 [Pretendard](assets/fonts/OFL.txt)를 사용했습니다.

## 화면 구성

홈은 개발 분야, 대표 작업, 전체 프로젝트, 기술과 적용 사례 순으로 읽힙니다. 대표 작업은 역할과 검증 근거를 먼저 보여주고, 상세 사례에서 구현 과정과 공개 자료를 확인할 수 있습니다.

글자 크기와 간격은 [Carbon의 타이포그래피](https://www.carbondesignsystem.com/building-blocks/foundations/typography/overview) 및 [간격 기준](https://www.carbondesignsystem.com/building-blocks/foundations/spacing/overview)을 참고했습니다. 사이트에 맞춘 토큰은 `styles.css`에 있습니다. 대표 작업은 방향키로 바꿀 수 있고, 시스템에서 움직임 줄이기를 켠 경우 바로 전환됩니다.
