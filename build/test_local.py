import json, subprocess, sys, time, os, signal
from playwright.sync_api import sync_playwright

PORT = 8899
ROOT = '/workspace/work/ai-tutor'
SHOTS = '/workspace/work/ai-tutor/build/test-shots'
os.makedirs(SHOTS, exist_ok=True)

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                       cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True,
                            user_agent='Mozilla/5.0 (Linux; Android 14; SM-S711N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
        page = ctx.new_page()
        logs, errors = [], []
        page.on('console', lambda m: logs.append(f'{m.type}: {m.text[:300]}'))
        page.on('pageerror', lambda e: errors.append(str(e)[:400]))
        page.on('requestfailed', lambda r: errors.append('REQFAIL ' + r.url + ' ' + str(r.failure)))

        page.goto(f'http://127.0.0.1:{PORT}/', wait_until='networkidle')
        page.wait_for_timeout(800)

        info = page.evaluate("""() => {
            const by = {};
            (window.__DATA_QS||[]).forEach(q => { const k = q.examId || q.c || '?'; by[k]=(by[k]||0)+1; });
            return {
              title: document.title,
              qs: (window.__DATA_QS||[]).length,
              cards: (window.__DATA_CARDS||[]).length,
              by,
              h1text: (document.querySelector('.bn')||{}).textContent,
              manifest: document.querySelector('link[rel=manifest]') ? document.querySelector('link[rel=manifest]').href : null,
              themeColor: document.querySelector('meta[name=theme-color]') ? document.querySelector('meta[name=theme-color]').content : null,
              mainStart: (document.getElementById('main')||{}).innerText?.slice(0,300)
            };
        }""")
        print('INFO', json.dumps(info, ensure_ascii=False))
        page.screenshot(path=f'{SHOTS}/01-home-390.png')

        # 홈 카드: 파생 시험 카드 숫자
        card_texts = page.eval_on_selector_all('.examcard', 'els => els.map(e => e.innerText.replace(/\\n/g, " | "))')
        print('EXAMCARDS', json.dumps(card_texts, ensure_ascii=False))

        # 문제 풀이 탭
        page.click('button.tab[data-v="quiz"]')
        page.wait_for_timeout(400)
        page.screenshot(path=f'{SHOTS}/02-setup-390.png')
        print('SETUP', page.inner_text('#main')[:400].replace('\n', ' | '))

        # 5문제로 시작
        page.click('button[data-act="set-count"][data-v="5"]')
        page.wait_for_timeout(200)
        page.click('button[data-act="start"]')
        page.wait_for_timeout(500)
        page.screenshot(path=f'{SHOTS}/03-question-390.png')
        print('Q', page.inner_text('#main')[:500].replace('\n', ' | '))

        # 첫 선택지 클릭
        opts = page.query_selector_all('#main .opt, #main button.opt, #main [data-act="pick"]')
        print('opt count', len(opts))
        if opts:
            opts[0].click()
        page.wait_for_timeout(600)
        page.screenshot(path=f'{SHOTS}/04-graded-390.png')
        print('GRADED', page.inner_text('#main')[:600].replace('\n', ' | '))

        st = page.evaluate("""() => {
            const keys = Object.keys(localStorage);
            return {keys: keys.length, sample: keys.slice(0,8), sess: (localStorage.getItem('at_sess_deriv')||'').slice(0,120), n: localStorage.getItem('at_n_'+'')};
        }""")
        print('LS', json.dumps(st, ensure_ascii=False))

        # 오답노트 / 학습 분석
        page.click('button.tab[data-v="wrong"]'); page.wait_for_timeout(400)
        page.screenshot(path=f'{SHOTS}/05-wrong-390.png')
        print('WRONG', page.inner_text('#main')[:300].replace('\n', ' | '))
        page.click('button.tab[data-v="stats"]'); page.wait_for_timeout(400)
        page.screenshot(path=f'{SHOTS}/06-stats-390.png')
        print('STATS', page.inner_text('#main')[:300].replace('\n', ' | '))

        # 다크모드
        page.click('button.tab[data-v="home"]'); page.wait_for_timeout(300)
        page.click('#thBtn'); page.wait_for_timeout(500)
        page.screenshot(path=f'{SHOTS}/07-dark-390.png')
        theme = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
        print('THEME', theme)
        page.click('#thBtn'); page.wait_for_timeout(300)

        # 새로고침 후 기록 유지
        page.reload(wait_until='networkidle'); page.wait_for_timeout(800)
        keep = page.evaluate("() => ({session: (localStorage.getItem('at_sess_deriv')||'').length, theme: localStorage.getItem('at_theme')})")
        print('AFTER RELOAD', json.dumps(keep, ensure_ascii=False), page.inner_text('#main')[:200].replace('\n',' | '))

        # 서비스 워커 + 캐시
        page.wait_for_timeout(1500)
        sw = page.evaluate("""async () => {
            if (!('serviceWorker' in navigator)) return {sw: 'unsupported'};
            const reg = await navigator.serviceWorker.getRegistration();
            const keys = await caches.keys();
            let cached = [];
            for (const k of keys) { const c = await caches.open(k); cached = cached.concat((await c.keys()).map(r => new URL(r.url).pathname)); }
            return {scope: reg && reg.scope, active: !!(reg && reg.active), state: reg && reg.active && reg.active.state, keys, cached};
        }""")
        print('SW', json.dumps(sw, ensure_ascii=False))

        # 오프라인 재접속
        ctx.set_offline(True)
        page.reload(wait_until='domcontentloaded')
        page.wait_for_timeout(1200)
        off = page.evaluate("() => ({title: document.title, main: (document.getElementById('main')||{}).innerText?.slice(0,150), qs: (window.__DATA_QS||[]).length})")
        print('OFFLINE', json.dumps(off, ensure_ascii=False))
        page.screenshot(path=f'{SHOTS}/08-offline-390.png')
        ctx.set_offline(False)

        # 좁은 화면 360
        page2 = ctx.new_page()
        page2.set_viewport_size({'width': 360, 'height': 780})
        page2.goto(f'http://127.0.0.1:{PORT}/', wait_until='networkidle'); page2.wait_for_timeout(600)
        page2.screenshot(path=f'{SHOTS}/09-home-360.png')
        hscroll = page2.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
        print('WIDTH360', json.dumps(hscroll))

        print('CONSOLE', json.dumps(logs[-15:], ensure_ascii=False))
        print('ERRORS', json.dumps(errors, ensure_ascii=False))
        b.close()
finally:
    srv.send_signal(signal.SIGINT)
    srv.wait()
