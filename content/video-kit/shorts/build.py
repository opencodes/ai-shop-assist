import json,re,numpy as np,soundfile as sf
from script import S
OLD=[x['text'] for x in json.load(open('/tmp/v3/script.json'))]
SHOW=[('twenty twenty-three','2023'),('about eight hundred dollars','about $800'),('one dollar','$1'),('ninety days','90 days'),('ten forty-two','1042'),('retrieval-augmented','retrieval- augmented')]
LEAD=.12;sr=24000;out={}
for sid,L in S:
    t=0;D=[];cues=[]
    au=[]
    for id,txt,pause,mood in L:
        if isinstance(txt,int):txt=OLD[txt-1]
        a,_=sf.read(f'wav/{id}.wav');dur=len(a)/sr
        # words: spoken text -> shown text, weight = spoken length
        toks=[];s=txt
        for i,(x,y) in enumerate(SHOW):s=s.replace(x,f'\x01{i}\x02')
        for w in s.split():
            m=re.search('\x01(\\d+)\x02',w)
            if m:
                x,y=SHOW[int(m[1])];tail=w[m.end():];xs=x.split();ys=y.split()
                if len(ys)==1:toks.append([y+tail,len(x)+1+1])
                else:
                    n=len(x)+1
                    for j,q in enumerate(ys):toks.append([q+(tail if j==len(ys)-1 else ''),n/len(ys)])
            else:toks.append([w,len(w)+1.5])
        # anchor phrases on real silences
        h=240;e=np.array([np.abs(a[i:i+h]).max() for i in range(0,len(a),h)]);q=e<.02
        sil=[];i=0
        while i<len(q):
            j=i
            while j<len(q) and q[j]:j+=1
            if j-i>=7 and i>3 and j<len(q)-3:sil.append((i/100,j/100))
            i=max(j,i+1)
        ends=[i for i,w in enumerate(toks[:-1]) if w[0][-1] in '.,?!:']
        tot=sum(w[1] for w in toks);cum=np.cumsum([w[1] for w in toks])/tot*dur
        best=None
        # monotone matching of punctuation to silences
        from functools import lru_cache
        @lru_cache(None)
        def f(i,j):
            if i==len(ends):return 0,()
            c,r=f(i+1,j);res=(c+.6,((None),)+r)
            for k in range(j,len(sil)):
                d=abs(cum[ends[i]]-sum(sil[k])/2)
                if d<1.6:
                    c,r=f(i+1,k+1);v=c+d*.4-min(.3,(sil[k][1]-sil[k][0]))
                    if v<res[0]:res=(v,(k,)+r)
            return res
        m=f(0,0)[1]
        seg=[];st=0;p=.02
        for e_,k in zip(ends,m):
            if k is not None:seg.append((st,e_,p,sil[k][0]));st=e_+1;p=sil[k][1]
        seg.append((st,len(toks)-1,p,dur-.06))
        W=[]
        for x,y,p,z in seg:
            n=sum(w[1] for w in toks[x:y+1]);c=p
            for w in toks[x:y+1]:
                W.append([w[0],round(c+LEAD,3)]);c+=(z-p)*w[1]/n
        # caption groups: max 4 words / 20 chars, break at punctuation
        G=[];b=[]
        for i,w in enumerate(W):
            if b and (len(' '.join(W[q][0] for q in b))+1+len(w[0])>19 or len(b)>=4):G.append(b);b=[]
            b.append(i)
            if w[0][-1] in '.?!:' or (w[0][-1]==',' and len(b)>1):G.append(b);b=[]
        if b:G.append(b)
        for g in range(1,len(G)):
            if len(G[g])==1 and len(G[g-1])>1 and W[G[g-1][-1]][0][-1] not in '.?!:,':G[g].insert(0,G[g-1].pop())
        d=round((LEAD+dur+.22+pause)*30)/30
        seg_=np.zeros(int(round(d*sr)));i=int(LEAD*sr);seg_[i:i+len(a)]=a;au.append(seg_)
        D.append(dict(id=id,mood=mood,text=txt,dur=dur,start=t,end=t+d,W=W,G=G));t+=d
        print(id,[(a_[0],a_[1]) for a_ in W if a_[0][-1] in '.,?!:'],len(sil),m)
    au=np.concatenate(au);n=int(round(t*30));h=sr//30
    env=np.array([np.sqrt((au[i*h:(i+1)*h]**2).mean()) for i in range(n)]);env=np.clip(env/np.percentile(env,95),0,1);env=np.round(np.convolve(env,[.25,.5,.25],'same'),2)
    sf.write(f'{sid}.wav',au,sr);out[sid]=dict(D=D,ENV=env.tolist(),n=n);print('==',sid,round(t,1))
open('data.js','w').write(f'const LEAD={LEAD},ALL={json.dumps(out)};');json.dump({k:v['n'] for k,v in out.items()},open('n.json','w'))
