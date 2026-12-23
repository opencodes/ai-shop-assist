"""python3 render.py still 0.2,1.0 OUTDIR   |   python3 render.py video OUT.mp4 (silent)"""
import sys,os,io,base64,subprocess,numpy as np
from multiprocessing import Pool
from PIL import Image
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__));FPS=30;DUR=4.0;SUB=12;SHUT=.6
def page(p):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    g=b.new_page(viewport=dict(width=1920,height=1080));g.on('pageerror',lambda e:print('ERR',e));g.goto(f'file://{H}/opener.html');g.wait_for_timeout(300);return g
def part(a):
    k,n,fs,tmp=a
    with sync_playwright() as p:
        g=page(p);c=g.context.new_cdp_session(g)
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','ffv1',f'{tmp}/{k}.mkv'],stdin=subprocess.PIPE)
        for f in fs:
            acc=np.zeros((1080,1920,3),np.uint16)
            for j in range(SUB):
                g.evaluate(f'render({(f+j/SUB*SHUT)/FPS})')
                acc+=np.asarray(Image.open(io.BytesIO(base64.b64decode(c.send('Page.captureScreenshot',dict(format='jpeg',quality=97))['data']))).convert('RGB'))
            ff.stdin.write(((acc+SUB//2)//SUB).astype(np.uint8).tobytes())
        ff.stdin.close();ff.wait()
if sys.argv[1]=='still':
    with sync_playwright() as p:
        g=page(p)
        for t in sys.argv[2].split(','):g.evaluate(f'render({t})');g.screenshot(path=f'{sys.argv[3]}/t{t}.png')
else:
    import tempfile
    tmp=tempfile.mkdtemp();n=int(DUR*FPS);w=4;cut=[n*i//w for i in range(w+1)]
    with Pool(w) as P:P.map(part,[(i,w,range(cut[i],cut[i+1]),tmp) for i in range(w)])
    open(tmp+'/l','w').write(''.join(f"file '{tmp}/{i}.mkv'\n" for i in range(w)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',tmp+'/l','-vf','noise=c0s=3:c0f=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','15','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[2]],check=True)
