import json, os
from playwright.sync_api import sync_playwright

URL = 'https://jinphoto20211-max.github.io/ai-tutor/'
SHOTS = '/workspace/work/ai-tutor/build/test-shots'
os.makedirs(SHOTS, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    # 완전히 새 프로필 = 나은님이 처음 링크를 여는 상황
    ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (Linux; Android 14; SM-S711N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)[:200]))
    page.on('console', lambda m: errs.append('CONSOLE-ERR ' + m.text[:200]) if m.type == 'error' else None)
    reqs = set()
    page.on('request', lambda r: reqs.add(r.url.split('?')[0]))

    page.goto(URL, wait_until='networkidle', timeout=60000)
    page.wait_for_timeout(1200)
    print('title', page.title())
    print('data', page.evaluate("() => ({qs: (window.__DATA_QS||[]).length, cards: (window.__DATA_CARDS||[]).length})"))
    print('home', page.inner_text('#main')[:220].replace('\n', ' | '))
    page.screenshot(path=f'{SHOTS}/30-live-fresh-home.png')

    # 문제 풀이 → 5문제 → 1문항 채점
    page.click('button.tab[data-v="quiz"]'); page.wait_for_timeout(500)
    page.click('button[data-act="set-count"][data-v="5"]'); page.wait_for_timeout(200)
    page.click('button[data-act="start"]'); page.wait_for_timeout(600)
    page.screenshot(path=f'{SHOTS}/31-live-fresh-question.png')
    ch = page.query_selector_all('#main button.choice')
    print('choices', len(ch))
    if ch:
        ch[0].click(); page.wait_for_timeout(700)
    print('graded', page.inner_text('#main')[:260].replace('\n', ' | '))
    page.screenshot(path=f'{SHOTS}/32-live-fresh-graded.png')

    # 서비스 워커 준비 + 캐시
    page.wait_for_timeout(2000)
    caches = page.evaluate("""async () => {
        const reg = await navigator.serviceWorker.getRegistration();
        const keys = await caches.keys();
        const out = {};
        for (const k of keys){ const c = await caches.open(k); out[k] = (await c.keys()).map(r=>new URL(r.url).pathname); }
        return {reg: !!(reg && reg.active), keys: out};
    }""")
    print('sw', json.dumps(caches, ensure_ascii=False))

    # 새로고침 후 기록 유지
    page.reload(wait_until='networkidle'); page.wait_for_timeout(900)
    print('persist', page.inner_text('#main')[:160].replace('\n', ' | '))

    # 오프라인
    ctx.set_offline(True)
    try:
        page.reload(wait_until='domcontentloaded', timeout=20000)
        page.wait_for_timeout(1500)
        print('offline', page.evaluate("() => ({title: document.title, qs:(window.__DATA_QS||[]).length, main:(document.getElementById('main')||{}).innerText?.slice(0,120)})"))
        page.screenshot(path=f'{SHOTS}/33-live-offline.png')
    except Exception as e:
        print('offline ERR', str(e)[:200])
    ctx.set_offline(False)

    print('origins requested', sorted({u.split('/')[2] for u in reqs if u.startswith('http')}))
    print('requests', len(reqs))
    print('errors', json.dumps(errs, ensure_ascii=False))
    b.close()
