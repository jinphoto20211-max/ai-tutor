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
                            is_mobile=True, has_touch=True)
        page = ctx.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)[:300]))
        page.on('console', lambda m: errors.append('CONSOLE ' + m.type + ': ' + m.text[:200]) if m.type == 'error' else None)

        page.goto(f'http://127.0.0.1:{PORT}/', wait_until='networkidle')
        page.wait_for_timeout(600)

        # 문제 풀이 → 5문제 시작
        page.click('button.tab[data-v="quiz"]'); page.wait_for_timeout(300)
        page.click('button[data-act="set-count"][data-v="5"]'); page.wait_for_timeout(150)
        page.click('button[data-act="start"]'); page.wait_for_timeout(400)

        # 1번 문제: 오답을 고르기 위해 정답이 아닌 보기 선택
        info = page.evaluate("""() => {
            const btns = [...document.querySelectorAll('#main button.choice')];
            return btns.map(b => ({i: b.dataset.i, t: b.innerText.slice(0,40), cls: b.className, id: b.dataset.id}));
        }""")
        print('CHOICES', json.dumps(info, ensure_ascii=False))
        page.screenshot(path=f'{SHOTS}/10-question-390.png')

        # 정답 정보를 데이터에서 (채점 후 화면으로 확인)
        first_id = info[0]['id']
        ans = page.evaluate("id => (window.__DATA_QS.find(q=>q.id===id)||{}).a", first_id)
        wrong_i = '0' if str(ans) != '0' else '1'
        page.click(f'#main button.choice[data-i="{wrong_i}"]')
        page.wait_for_timeout(600)
        page.screenshot(path=f'{SHOTS}/11-graded-390.png', full_page=False)
        graded = page.evaluate("""() => ({
            verdict: (document.querySelector('.verdict')||{}).innerText,
            correctBtns: document.querySelectorAll('#main button.choice.correct').length,
            wrongBtns: document.querySelectorAll('#main button.choice.wrong').length,
            expLen: (document.querySelector('#main .exp, #main [data-act="layer"]')||{}).innerText?.length,
            text: document.querySelector('#main').innerText.slice(0,700)
        })""")
        print('GRADED', json.dumps(graded, ensure_ascii=False))

        # 해설 레이어 버튼들
        layerbtns = page.eval_on_selector_all('#main [data-act="layer"]', 'els => els.map(e=>e.innerText.trim())')
        print('LAYERS', json.dumps(layerbtns, ensure_ascii=False))

        # 다음 문제로 → 5문제 모두 풀기
        for k in range(4):
            nxt = page.query_selector('#main button[data-act="next"]')
            if nxt:
                nxt.click(); page.wait_for_timeout(350)
                ch = page.query_selector_all('#main button.choice')
                if ch:
                    ch[0].click(); page.wait_for_timeout(300)
        last = page.evaluate("() => document.querySelector('#main').innerText.slice(0,300)")
        print('LAST', last.replace('\n',' | '))

        # 홈/오답노트/분석 반영 확인
        page.click('button.tab[data-v="wrong"]'); page.wait_for_timeout(500)
        page.screenshot(path=f'{SHOTS}/12-wrong-390.png')
        print('WRONG', page.inner_text('#main')[:400].replace('\n',' | '))
        page.click('button.tab[data-v="stats"]'); page.wait_for_timeout(500)
        page.screenshot(path=f'{SHOTS}/13-stats-390.png')
        print('STATS', page.inner_text('#main')[:400].replace('\n',' | '))
        page.click('button.tab[data-v="home"]'); page.wait_for_timeout(400)
        print('HOME', page.inner_text('#main')[:500].replace('\n',' | '))
        page.screenshot(path=f'{SHOTS}/14-home-after-390.png')

        # 백업 다운로드
        with page.expect_download() as dl:
            page.click('button[data-act="backup"]')
        d = dl.value
        path = f'{SHOTS}/backup.json'
        d.save_as(path)
        print('BACKUP', d.suggested_filename, os.path.getsize(path))
        bt = json.load(open(path, encoding='utf-8'))
        print('BACKUP keys', list(bt.keys())[:8], 'exam keys', list((bt.get('exams') or {}).keys())[:5] if isinstance(bt.get('exams'), dict) else type(bt.get('exams')))

        # 시험 상세 화면
        page.click('.examcard'); page.wait_for_timeout(400)
        page.screenshot(path=f'{SHOTS}/15-examdetail-390.png')
        print('DETAIL', page.inner_text('#main')[:300].replace('\n',' | '))

        # 새로고침 후 유지
        page.reload(wait_until='networkidle'); page.wait_for_timeout(800)
        home = page.inner_text('#main')
        print('AFTER RELOAD HOME', home[:300].replace('\n',' | '))

        print('ERRORS', json.dumps(errors, ensure_ascii=False))
        b.close()
finally:
    srv.send_signal(signal.SIGINT)
    srv.wait()
