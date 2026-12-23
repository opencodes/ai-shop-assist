from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    for v in 'ab':
        pg=b.new_page(viewport=dict(width=1280,height=720));pg.on('pageerror',lambda e:print(e));pg.goto('file:///tmp/th/t.html#'+v);pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))");pg.wait_for_timeout(200);pg.screenshot(path=f'/tmp/th/{v}.png')
