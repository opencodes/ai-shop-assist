import sys,json,subprocess,base64
from playwright.sync_api import sync_playwright
s=sys.argv[1];n=json.load(open('n.json'))[s]
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-i',s+'.wav','-c:v','libx264','-threads','1','-preset','fast','-tune','animation','-crf','20','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart',f'short-{s}.mp4'],stdin=subprocess.PIPE)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']);pg=b.new_page(viewport=dict(width=1080,height=1920))
    pg.goto('file:///tmp/sh/page.html#'+s);pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))");pg.evaluate("render(0)");pg.wait_for_timeout(400);pg.evaluate("cur=-1");c=pg.context.new_cdp_session(pg)
    for i in range(n):
        pg.evaluate(f"render({(i+.01)/30})");ff.stdin.write(base64.b64decode(c.send('Page.captureScreenshot',dict(format='jpeg',quality=93))['data']))
ff.stdin.close();ff.wait()
