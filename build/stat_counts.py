import subprocess, sys, time, signal, json
from playwright.sync_api import sync_playwright

srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8898', '--bind', '127.0.0.1'],
                       cwd='/workspace/work/ai-tutor', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.goto('http://127.0.0.1:8898/', wait_until='networkidle'); pg.wait_for_timeout(500)
        out = pg.evaluate("""() => {
          const QS=window.__DATA_QS, C=window.__DATA_CARDS;
          const by={}, src={}, types={}, subj={};
          QS.forEach(q=>{ by[q.c]=(by[q.c]||0)+1;
            const k=q.c+'|'+(q.src||'기타'); src[k]=(src[k]||0)+1;
            types[q.t||'4']=(types[q.t||'4']||0)+1;
            const sk=q.c+'|s'+(q.s===undefined?'?':q.s); subj[sk]=(subj[sk]||0)+1;});
          const cb={}; C.forEach(c=>{cb[c.c]=(cb[c.c]||0)+1;});
          return {total:QS.length, cards:C.length, by, src, types, cb, subj};
        }""")
        print(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True))
        b.close()
finally:
    srv.send_signal(signal.SIGINT); srv.wait()
