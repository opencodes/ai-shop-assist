import json,re,sys
from playwright.sync_api import sync_playwright
A=json.loads(open('data.js').read().split('ALL=')[1][:-1]);only=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    for s in A:
        pg=b.new_page(viewport=dict(width=1080,height=1920));pg.on('console',lambda m:print(m.text));pg.on('pageerror',lambda m:print('ERR',m))
        pg.goto('file:///tmp/sh/page.html#'+s);pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))")
        for i,d in enumerate(A[s]['D']):
            if only and d['id'] not in only:continue
            t=d['start']+.12+d['dur']-.35+(1.5 if d['id']=='d3' else 0)
            pg.evaluate(f"render({t})");pg.wait_for_timeout(60);pg.screenshot(path=f"st_{d['id']}.png")
