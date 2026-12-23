"""Line up voice, timings (data.js, timed.json), voice.wav and captions.srt. usage: time.py <workdir>"""
import sys,json,numpy as np,soundfile as sf
W=sys.argv[1]
L=json.load(open(W+'/script.json'))
for i,l in enumerate(L,1):l['n']=i
LEAD=.15;t=0;out=[];sec=None;parts=[];sr=24000
for l in L:
    a,_=sf.read(f"{W}/wav/{l['n']:02d}.wav");l['dur']=len(a)/sr
    l['start']=t;d=round((LEAD+l['dur']+.3+l['pause'])*30)/30
    nxt=L[l['n']]['sec'] if l['n']<len(L) else None
    if nxt!=l['sec']: d+=.4
    if l['n']==len(L):d+=2
    t=round((t+d)*30)/30;l['end']=t;out.append(l)
au=np.zeros(int(t*sr))
for l in L:
    a,_=sf.read(f"{W}/wav/{l['n']:02d}.wav");i=int((l['start']+LEAD)*sr);au[i:i+len(a)]+=a
sf.write(W+'/voice.wav',au,sr);n=int(t*30);h=sr//30
env=np.array([np.sqrt((au[i*h:(i+1)*h]**2).mean()) for i in range(n)]);env=np.clip(env/np.percentile(env,95),0,1)
env=np.round(np.convolve(env,[.25,.5,.25],'same'),2)
open(W+'/data.js','w').write(f"const LEAD={LEAD},D={json.dumps(L)},ENV={env.tolist()};")
def f(x):return f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x%60):02d},{int(x%1*1000):03d}"
import re;c=[];k=0
for l in L:
    w=l['text'].split();ch=[];b=[]
    for x in w:
        b.append(x)
        if len(' '.join(b))>58 or (x[-1] in '.?!:' and len(' '.join(b))>24 ): ch.append(' '.join(b));b=[]
    if b:
        if ch and len(' '.join(b))<14: ch[-1]+=' '+' '.join(b)
        else: ch.append(' '.join(b))
    tot=sum(map(len,ch));p=l['start']+LEAD
    for x in ch:
        q=p+l['dur']*len(x)/tot;k+=1;c.append(f"{k}\n{f(p)} --> {f(q)}\n{x}\n");p=q
open(W+'/captions.srt','w').write('\n'.join(c));print(t,n)
json.dump(L,open(W+'/timed.json','w'))
