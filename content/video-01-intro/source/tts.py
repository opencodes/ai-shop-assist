import re,sys,json,os,time
sys.path.insert(0,'/tmp/s')
import numpy as np, soundfile as sf
src=open('/tmp/s/gen.py').read().split('WPM=')[0]
os.makedirs('/tmp/v/wav',exist_ok=True)
ns={};exec(src,ns)
import onnxruntime as rt
from kokoro_onnx import Kokoro
o=rt.SessionOptions();o.intra_op_num_threads=2
k=Kokoro.from_session(rt.InferenceSession('/tmp/k/kokoro-v1.0.onnx',o),'/tmp/k/voices-v1.0.bin')
fix=[('Pune','Poonay'),('RAG','rag'),('MCP','M C P'),('Chevy Tahoe','Chevy Tahoe'),('arrive... tomorrow','arrive, tomorrow')]
i=0;out=[]
for sec,sub,items in ns['S']:
    for sp,vis,on,s,pa in items:
        i+=1;t=sp
        if i!=27:continue
        for a,b in fix:t=t.replace(a,b)
        a,sr=k.create(t,voice=sys.argv[1],speed=0.92,lang='en-us')
        nz=np.where(np.abs(a)>.01)[0];a=a[max(0,nz[0]-600):nz[-1]+1800]
        sf.write(f'/tmp/v/wav/{i:02d}.wav',a,sr)
        out.append(dict(n=i,sec=sec,text=sp,on=on,src=s,pause=pa,dur=len(a)/sr))
json.dump(out,open('/tmp/v/x%s.json'%sys.argv[2]+'','w'),indent=1)
print(sum(o['dur'] for o in out),len(out))
