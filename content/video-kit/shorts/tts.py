import sys,json,shutil,numpy as np,soundfile as sf,onnxruntime as rt
from script import S
from kokoro_onnx import Kokoro
o=rt.SessionOptions();o.intra_op_num_threads=4
k=Kokoro.from_session(rt.InferenceSession('/tmp/k/kokoro-v1.0.onnx',o),'/tmp/k/voices-v1.0.bin')
for _,L in S:
    for id,t,*_ in L:
        if sys.argv[1:] and id not in sys.argv[1:]:continue
        if isinstance(t,int):shutil.copy(f'/tmp/v3/wav/{t:02d}.wav',f'wav/{id}.wav');continue
        a,sr=k.create(t.replace('Learnatica','Learn-attica').replace('idempotency','eye-dem-potency'),voice='af_heart',speed=.92,lang='en-us');z=np.where(np.abs(a)>.01)[0]
        sf.write(f'wav/{id}.wav',a[max(0,z[0]-600):z[-1]+1800],sr)
