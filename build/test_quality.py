import subprocess, sys, time, signal, json
from playwright.sync_api import sync_playwright

srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8895', '--bind', '127.0.0.1'],
                       cwd='/workspace/work/ai-tutor', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.goto('http://127.0.0.1:8895/', wait_until='networkidle'); pg.wait_for_timeout(400)
        out = pg.evaluate("""() => {
          const QS = window.__DATA_QS;
          const issues = {noQ:0, noCh:0, badA:0, noE:0, dupId:0, shortQ:0};
          const seen = new Set(); const samples = [];
          QS.forEach(q => {
            if (!q.q || !q.q.trim()) issues.noQ++;
            else if (q.q.trim().length < 8) issues.shortQ++;
            if (!Array.isArray(q.ch) || q.ch.length < 2) issues.noCh++;
            if (typeof q.a !== 'number' || q.a < 0 || q.a >= (q.ch||[]).length) issues.badA++;
            if (!q.e || !String(q.e).trim()) issues.noE++;
            if (seen.has(q.id)) issues.dupId++; seen.add(q.id);
          });
          // 무작위 표본 3개
          for (let i = 0; i < 3; i++) { const q = QS[Math.floor(Math.random()*QS.length)];
            samples.push({id:q.id, c:q.c, src:q.src, t:q.t, q:q.q.slice(0,60), ch:q.ch, a:q.a, e:(q.e||'').slice(0,60)}); }
          const ids = [...new Set(QS.map(q => q.id))];
          return {total: QS.length, uniqueIds: ids.length, issues, samples};
        }""")
        print(json.dumps(out, ensure_ascii=False, indent=1))
        b.close()
finally:
    srv.send_signal(signal.SIGINT); srv.wait()
