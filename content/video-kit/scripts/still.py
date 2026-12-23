import sys,json
from playwright.sync_api import sync_playwright
W=sys.argv.pop(1)
k=int(sys.argv[1]);only=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
D=json.load(open(W+'/timed.json'));t=0
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']);pg=b.new_page(viewport=dict(width=1920,height=1080))
    pg.on('console',lambda m:print(m.text));pg.on('pageerror',lambda m:print('ERR',m))
    pg.goto('file://'+W+'/page.html');pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))")
    for i in range(len(D)):
        if i%4!=k or (only and i+1 not in only):continue
        pg.evaluate(f"render(D[{i}].start+LEAD+D[{i}].dur+.2)");pg.wait_for_timeout(60);pg.screenshot(path=f'{W}/st{i+1:02d}.png')
