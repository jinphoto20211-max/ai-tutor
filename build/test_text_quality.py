import subprocess, sys, time, signal, json
from playwright.sync_api import sync_playwright

srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8894', '--bind', '127.0.0.1'],
                       cwd='/workspace/work/ai-tutor', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.goto('http://127.0.0.1:8894/', wait_until='networkidle'); pg.wait_for_timeout(400)
        out = pg.evaluate("""() => {
          const QS = window.__DATA_QS;
          let eCont = 0, eArtifact = 0, qUnclosed = 0, chDup = 0, qIdx = 0, eIdx = 0;
          const ex = [];
          QS.forEach(q => {
            const e = String(q.e || '');
            if (/^(을|를|이|가|은|는|의|에|로|와|과|도)\\s/.test(e)) { eCont++; if (ex.length < 3) ex.push({id: q.id, e: e.slice(0, 50)}); }
            if (/\\sI\\s|I 예시 I|I 해설 I/.test(e) || /\\sI\\s/.test(q.q)) { eArtifact++; if (ex.length < 6) ex.push({id: q.id, e: e.slice(0, 60)}); }
            if (/\\(\\s*\\)|\\(\\s*$/.test(q.q) && !/\\(\\s*\\)/.test(q.q)) qUnclosed++;
            const ch = q.ch || [];
            if (new Set(ch.map(x => String(x).trim())).size < ch.length) chDup++;
            if (e.length > 0) eIdx++;
          });
          return {withE: eIdx, eContinuation: eCont, ocrSeparators: eArtifact, qOpenParen: qUnclosed, choiceDup: chDup, samples: ex};
        }""")
        print(json.dumps(out, ensure_ascii=False, indent=1))
        b.close()
finally:
    srv.send_signal(signal.SIGINT); srv.wait()
