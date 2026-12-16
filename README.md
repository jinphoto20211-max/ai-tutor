# AI 과외쌤 (독립 PWA)

투자권유자문인력(파생·증권·펀드) **패스코드 스캔본 → OCR 정제 문항**을 피클 앱 밖에서도 풀 수 있게 만든 정적 웹앱입니다.
GitHub Pages에 올라가 있고, 홈 화면에 추가하면 **오프라인에서도** 열립니다.

## 지금 들어 있는 문항

| 과목 | 문항 | 구성 |
| --- | --- | --- |
| 파생 (D-2026.12.20) | 898 | 모의고사 3회 200 · 응용 4지선다 99 · 특별부록 O/X 599 |
| 증권 | 559 | 모의고사 4회 354 · 특별부록 O/X 205 |
| 펀드 | 500 | 모의고사 4회 331 · 특별부록 O/X 169 |
| **합계** | **1,957** | |

## 폴더 구조

```
index.html            앱 화면 (한 파일, 외부 리소스 없음)
manifest.webmanifest  PWA 설정 (홈 화면 추가용)
sw.js                 서비스 워커 (오프라인 캐시)
icon*.png / icon.svg  앱 아이콘
data/index.json       과목·세트 목록
data/deriv.json       파생 문항 (질문·보기·정답·해설·주제)
data/sec.json         증권 문항
data/fund.json        펀드 문항
build/build_data.py   OCR 정제본 JSON → data/*.json 생성기
```

## 수정·추가하는 방법

### 1) 화면·기능 고치기
`index.html` 한 파일만 고치고 `git push` 하면 1분 뒤 사이트에 반영됩니다.

```bash
git clone https://github.com/jinphoto20211-max/ai-tutor.git
cd ai-tutor
# index.html 수정 후
git commit -am "fix: 오답노트 정렬" && git push
```

### 2) 새 문제(OCR) 추가하기
정제된 문항 JSON을 `build/build_data.py`의 `SPEC`에 파일로 추가하고:

```bash
python3 build/build_data.py      # data/*.json 재생성
git commit -am "feat: 증권 모의고사 5회 추가" && git push
```

문항 JSON 형식(한 문항):

```json
{"id":"s-pc-m5-001","c":"sec","s":0,"t":"4","k":"주제","q":"문제","ch":["①","②","③","④"],"a":2,"e":"해설","pt":"한 줄 요약"}
```

`a`는 0부터 세는 정답 번호입니다. `t:"OX"`이고 `ch`가 `["O","X"]`이면 O/X 문항으로 표시됩니다.

### 3) 저장 데이터
오답·진도는 브라우저 `localStorage`(이 도메인)에만 저장됩니다. 기기를 바꾸면 자동으로 넘어가지 않습니다.

## 개인정보
문항·해설만 들어 있습니다. 이름·계정·연락처 등 개인 식별 정보는 없습니다.
