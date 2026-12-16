import subprocess, sys, time, signal, json
from playwright.sync_api import sync_playwright

srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8892', '--bind', '127.0.0.1'],
                       cwd='/workspace/work/ai-tutor/build/preview', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:8892/', wait_until='networkidle'); pg.wait_for_timeout(500)
        pg.click('button.tab[data:v="quiz"]' if False else 'button.tab[data-v="quiz"]'); pg.wait_for_timeout(300)
        pg.click('button[data-act="set-count"][data-v="5"]'); pg.wait_for_timeout(150)
        pg.click('button[data-act="start"]'); pg.wait_for_timeout(500)
        ch = pg.query_selector_all('#main button.choice')
        ch[0].click(); pg.wait_for_timeout(500)
        before = pg.evaluate("() => ({ls: Object.keys(localStorage).filter(k=>k.startsWith('at_sess')), ss: Object.keys(sessionStorage).filter(k=>k.startsWith('at_sess')), view: document.querySelector('#main').innerText.slice(0,40)})")
        print('BEFORE RELOAD', json.dumps(before, ensure_ascii=False))
        pg.reload(wait_until='networkidle'); pg.wait_for_timeout(700)
        after = pg.evaluate("() => ({ls: Object.keys(localStorage).filter(k=>k.startsWith('at_sess')), ss: Object.keys(sessionStorage).filter(k=>k.startsWith('at_sess')), tab: location.hash, view: document.querySelector('#main').innerText.slice(0,60).replace(/\\n/g,' | '), home: (document.querySelector('[data-act=resume]')?'이어서 풀기 있음':'이어서 풀기 없음')})")
        print('AFTER RELOAD', json.dumps(after, ensure_ascii=False))
        # 같은 탭에서 홈으로 갔다가 다시 quiz 탭으로 (메모리 세션 유지 확인)
        pg.click('button.tab[data-v="home"]'); pg.wait_for_timeout(400)
        home = pg.evaluate("() => (document.querySelector('[data-act=resume]') ? '이어서 풀기 있음' : '이어서 풀기 없음')")
        print('HOME resume button', home)
        b.close()
finally:
    srv.send_signal(signal.SIGINT); srv.wait()
