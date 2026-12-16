# AI 과외쌤 (독립 PWA)

피클 미니앱 `AI 과외쌤`의 **원본 화면·문항을 그대로** GitHub Pages + PWA로 옮긴 것입니다.
주소: **https://jinphoto20211-max.github.io/ai-tutor/**

## 들어 있는 것

| 과목 | 문항 | 구성 (패스코드) | 암기 카드 |
| --- | --- | --- | --- |
| 파생 (D-2026.12.20) | 931 | 모의고사 200 · 특별부록 O/X 599 · 응용 4지선다 100 · 기본 32 | 83장 |
| 펀드 | 506 | 모의고사 331 · 특별부록 O/X 169 · 기본 6 | 6장 |
| 증권 | 565 | 모의고사 354 · 특별부록 O/X 205 · 기본 6 | 6장 |
| **합계** | **2,002** | 4지선다 1,024 · O/X 978 | **95장** |

## 파일

| 파일 | 역할 |
| --- | --- |
| `index.html` | 앱 전체 (화면·문항·해설이 한 파일에 들어 있음, 외부 요청 0) |
| `manifest.webmanifest` | PWA 설정 (홈 화면 추가·독립 실행) |
| `sw.js` | 서비스 워커 (오프라인 캐시, `ai-tutor-v2`) |
| `icon.svg` · `icon-192.png` · `icon-512.png` · `icon-maskable-512.png` · `apple-touch-icon.png` | 앱 아이콘 (파란 바탕 + 학사모) |
| `build/wrap_pwa.py` | 원본 HTML → `index.html` 로 감싸는 스크립트 (PWA 메타·서비스 워커 등록 삽입) |
| `build/test_local.py` · `build/test_quiz.py` · `build/stat_counts.py` | 로컬 검증 스크립트 (Playwright) |

## 홈 화면에 추가 (설치)

- **안드로이드 크롬**: 주소를 열면 아래에 **앱 설치** 안내가 뜹니다. 안 뜨면 오른쪽 위 ⋮ → **홈 화면에 추가**.
- 한 번 열어 두면 비행기모드에서도 열립니다(서비스 워커가 `index.html`을 캐시).

## 고치는 방법

1. **원본 피클 미니앱에서 고치기 (권장)**
   - 피클 앱의 `AI 과외쌤` 미니앱(`992e0fed-7154-4bfc-806a-efe42adf33d2`)을 수정합니다. 그 미니앱은 지금도 12/20 시험 공부용으로 그대로 살아 있습니다.
   - 수정된 HTML을 파일로 받아 아래처럼 다시 감쌉니다.
     ```bash
     git clone https://github.com/jinphoto20211-max/ai-tutor.git && cd ai-tutor
     python3 build/wrap_pwa.py <받은-HTML> index.html
     git commit -am "update: 원본 반영" && git push
     ```
2. **`index.html` 직접 고치기** — 문구·색·버튼처럼 작은 수정은 `index.html`만 고쳐 push하면 1분 뒤 반영됩니다.
3. **문항(OCR) 추가** — 문항은 `index.html`의 `window.__DATA_QS.push([...])` 블록(대략 640~2,850행)에 들어 있습니다. 한 문항 형식:
   ```json
   {"id":"d-pc-ox-600","c":"deriv","s":3,"t":"OX","src":"passcode-ox","d":2,"calc":false,
    "k":"주제","q":"문제","ch":["O","X"],"a":0,"e":"해설","pt":"한 줄 요약","easy":true}
   ```
   `c`는 시험(`deriv`·`fund`·`sec`), `s`는 과목 번호, `t`는 `"OX"` 또는 `"4"`, `a`는 0부터 세는 정답 번호입니다.
4. **저장 데이터** — 오답·풀이 기록·테마·글자 크기는 브라우저 `localStorage`(`at_*` 키)에만 저장됩니다. 기기를 바꾸면 자동으로 넘어가지 않으니, 앱의 **기록 백업** 버튼으로 JSON을 받아 옮기세요.

## 개인정보

문항·해설만 들어 있습니다. 이름·전화·이메일·가족 이름 등 개인 식별 정보는 없습니다(원본 인사말의 이름 한 곳만 중립 문구로 바꿈).
