from playwright.sync_api import sync_playwright
import json

URL = 'https://jinphoto20211-max.github.io/ai-tutor/'
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context()
    page = ctx.new_page()
    page.goto(URL, wait_until='networkidle')
    page.wait_for_timeout(2500)
    cdp = ctx.new_cdp_session(page)
    # installability (Chrome 121+ 경로)
    try:
        res = cdp.send('Page.getInstallabilityErrors')
        print('installabilityErrors:', json.dumps(res, ensure_ascii=False))
    except Exception as e:
        print('installability check unavailable:', str(e)[:200])
    try:
        mf = cdp.send('Page.getAppManifest')
        print('manifest url:', mf.get('url'))
        print('manifest errors:', json.dumps(mf.get('errors'), ensure_ascii=False))
        print('parsed keys:', list((mf.get('parsed') or {}).keys())[:12])
        print('display:', (mf.get('parsed') or {}).get('display'), 'start:', (mf.get('parsed') or {}).get('start_url'))
    except Exception as e:
        print('manifest check unavailable:', str(e)[:200])
    b.close()
