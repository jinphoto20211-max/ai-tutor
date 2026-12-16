#!/usr/bin/env python3
"""AI 과외쌤 원본 HTML(한 파일) → GitHub Pages용 PWA index.html 로 감싸는 스크립트.

원본은 피클 미니앱 `992e0fed-...` 의 HTML(문항 데이터가 인라인)이며, 여기서는
- PWA 메타태그(manifest·아이콘·홈 화면) 삽입
- 서비스 워커 등록 코드 삽입
- 공개 배포용 개인 식별 문구 정리 (안녕하세요, 나은님. → 안녕하세요.)
만 하고, 화면·문항·스크립트는 그대로 둡니다.

사용법:
    python3 build/wrap_pwa.py <원본.html> [출력경로=index.html]
"""
import sys, pathlib

HEAD_BLOCK = """<title>AI 과외쌤</title>
<meta name="description" content="파생·증권·펀드 투자권유자문인력 문제 풀이 — 패스코드 모의고사·O/X">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icon-192.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="AI 과외쌤">
"""

SW_BLOCK = """<script>
/* PWA: 서비스 워커 등록 (오프라인에서도 열리게) */
if ('serviceWorker' in navigator) {
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('sw.js', { scope: './' }).catch(function () {});
  });
}
</script>
</body>"""

# 공개(공짜 링크) 배포이므로 이름이 들어간 인사말만 중립적으로 바꿉니다.
PRIVACY_REPLACEMENTS = [
    ('안녕하세요, 나은님. ', '안녕하세요. '),
]


def wrap(src: pathlib.Path, out: pathlib.Path):
    html = src.read_text(encoding='utf-8')

    assert html.count('<title>AI 과외쌤</title>') == 1, 'title anchor not unique'
    assert html.count('</head>') == 1, 'head anchor not unique'
    assert html.count('</body>') == 1, 'body anchor not unique'

    html = html.replace('<title>AI 과외쌤</title>', HEAD_BLOCK, 1)
    html = html.replace('</body>', SW_BLOCK, 1)

    for old, new in PRIVACY_REPLACEMENTS:
        if old in html:
            html = html.replace(old, new)

    # 개인정보 재점검: 이름·연락처가 남아 있으면 멈춥니다.
    for bad in ['진나은', '나은님', '우하진', '성정숙', 'stieg92', 'jenny4073', '@gmail.com']:
        if bad in html:
            raise SystemExit(f'개인 식별 문자열이 남아 있습니다: {bad}')

    out.write_text(html, encoding='utf-8')
    print(f'wrote {out} ({len(html):,} chars, {out.stat().st_size:,} bytes)')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    src = pathlib.Path(sys.argv[1])
    out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path('index.html')
    wrap(src, out)
