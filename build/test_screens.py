import subprocess, sys, time, signal, json, os
from playwright.sync_api import sync_playwright

PORT = 8896
ROOT = '/workspace/work/ai-tutor'
SHOTS = '/workspace/work/ai-tutor/build/test-shots'
os.makedirs(SHOTS, exist_ok=True)

STEPS = [
    ('가져오기 시트', 'button[data-act="import-open"]', '21-import'),
    ('출제 우선순위', 'button[data-act="prios-open"]', '27-prios'),
    ('시험 상세', '.examcard', '15b-examdetail'),
]

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), ('--bind'), '127.0.0.1'],
                       cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        for label, sel, shot in STEPS:
            page = ctx.new_page()
            errs = []
            page.on('pageerror', lambda e: errs.append(str(e)[:200]))
            page.goto(f'http://127.0.0.1:{PORT}/', wait_until='networkidle')
            page.wait_for_timeout(500)
            try:
                page.click(sel, timeout=4000)
                page.wait_for_timeout(500)
                visible = page.evaluate("""() => {
                    const host = document.getElementById('sheetHost');
                    return {sheetHTML: host ? host.innerHTML.length : 0, sheetText: (host && host.innerText || '').slice(0, 120), cram: !!document.querySelector('#cramHost.on')};
                }""")
                page.screenshot(path=f'{SHOTS}/{shot}-390.png')
                print(f'OK  {label}:', json.dumps(visible, ensure_ascii=False)[:220], 'errors:', errs)
            except Exception as e:
                print(f'ERR {label}:', str(e)[:150], 'errors:', errs)
            page.close()

        # 시험 상세 → 시험 편집
        page = ctx.new_page(); errs = []
        page.on('pageerror', lambda e: errs.append(str(e)[:200]))
        page.goto(f'http://127.0.0.1:{PORT}/', wait_until='networkidle'); page.wait_for_timeout(500)
        page.click('.examcard'); page.wait_for_timeout(500)
        page.click('button[data-act="exam-edit"]'); page.wait_for_timeout(500)
        print('exam edit sheet:', page.evaluate("() => (document.getElementById('sheetHost')||{}).innerText?.slice(0,150)"), 'errors:', errs)
        page.screenshot(path=f'{SHOTS}/24-examedit-390.png'); page.close()

        # 글자 크기 팝오버 + 크게
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)[:200]))
        page.goto(f'http://127.0.0.1:{PORT}/', wait_until='networkidle'); page.wait_for_timeout(500)
        page.click('#fsBtn'); page.wait_for_timeout(300)
        print('fspop open:', page.eval_on_selector('#fspop', 'el => !el.hidden'))
        page.screenshot(path=f'{SHOTS}/22-fspop-390.png')
        page.click('button[data-fs="2"]'); page.wait_for_timeout(400)
        print('font size x2:', page.evaluate("() => document.documentElement.getAttribute('data-fs') + ' / ' + getComputedStyle(document.documentElement).fontSize"))
        page.screenshot(path=f'{SHOTS}/23-fs-large-390.png')
        page.click('#thBtn'); page.wait_for_timeout(500)
        page.screenshot(path=f'{SHOTS}/28-dark-large-390.png')
        print('theme:', page.evaluate("() => document.documentElement.getAttribute('data-theme')"), 'errors:', errs)
        page.close()

        # 별표 + 메모 (문제 화면)
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)[:200]))
        page.goto(f'http://127.0.0.1:{PORT}/', wait_until='networkidle'); page.wait_for_timeout(500)
        page.click('button.tab[data-v="quiz"]'); page.wait_for_timeout(300)
        page.click('button[data-act="set-count"][data-v="5"]'); page.wait_for_timeout(150)
        page.click('button[data-act="start"]'); page.wait_for_timeout(400)
        star = page.query_selector('#main button[data-act="star"]')
        if star:
            star.click(); page.wait_for_timeout(400)
        print('star keys:', page.evaluate("() => Object.keys(localStorage).filter(k => k.startsWith('at_s_'))"))
        page.screenshot(path=f'{SHOTS}/25-star-390.png')
        # 메모 칸
        ta = page.query_selector('#main textarea')
        if ta:
            ta.click(); ta.type('룩백옵션 가치 비교 포인트', slowly=False); page.wait_for_timeout(600)
            print('memo keys:', page.evaluate("() => Object.keys(localStorage).filter(k => k.startsWith('at_q_') || k.includes('memo'))"))
        page.screenshot(path=f'{SHOTS}/26-memo-390.png')
        # 세트 종료
        end = page.query_selector('#main button[data-act="end"]')
        if end:
            end.click(); page.wait_for_timeout(500)
            print('after end:', page.inner_text('#main')[:200].replace('\n', ' | '))
        page.screenshot(path=f'{SHOTS}/29-end-390.png')
        print('errors:', errs)
        page.close()
        b.close()
finally:
    srv.send_signal(signal.SIGINT); srv.wait()
