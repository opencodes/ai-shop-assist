import sys,json,subprocess,time
from playwright.sync_api import sync_playwright
W=sys.argv.pop(1)
k=int(sys.argv[1]);D=json.load(open(W+'/timed.json'));a=round(D[k-1]['start']*30);z=round(D[k-1]['end']*30)
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60',f'{W}/fix{k}.mp4'],stdin=subprocess.PIPE)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']);pg=b.new_page(viewport=dict(width=1920,height=1080))
    pg.goto('file://'+W+'/page.html');pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))");c=pg.context.new_cdp_session(pg);import base64
    pg.evaluate(f"render({a/30})");pg.wait_for_timeout(300)
    t=time.time()
    for i in range(a,z):
        pg.evaluate(f"render({(i+.01)/30})")
        ff.stdin.write(base64.b64decode(c.send('Page.captureScreenshot',dict(format='jpeg',quality=93))['data']))
        if (i-a)%100==0:open(f'{W}/prog{k}','w').write(f"{i-a}/{z-a} {(i-a)/(time.time()-t):.1f}fps")
ff.stdin.close();ff.wait();open(f'{W}/prog{k}','w').write('done')
