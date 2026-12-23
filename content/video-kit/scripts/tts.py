"""Speak each script line. usage: tts.py <workdir> <voice> <part> <parts> [line numbers...]
Reads <workdir>/script.json: [{"sec","text","src","pause"}...]; writes wav/NN.wav."""
import sys,json,os,numpy as np,soundfile as sf,onnxruntime as rt
from kokoro_onnx import Kokoro
W,voice,p,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);only=set(map(int,sys.argv[5:]))
o=rt.SessionOptions();o.intra_op_num_threads=2
k=Kokoro.from_session(rt.InferenceSession(W+'/kokoro-v1.0.onnx',o),W+'/voices-v1.0.bin')
SAY=[('RAG','rag'),('MCP','M C P'),('Pune','Poonay'),('arrive... tomorrow','arrive, tomorrow')]  # spelling -> how to say it
os.makedirs(W+'/wav',exist_ok=True)
for i,l in enumerate(json.load(open(W+'/script.json')),1):
    if i%n!=p or (only and i not in only):continue
    t=l['text']
    for a,b in SAY:t=t.replace(a,b)
    a,sr=k.create(t,voice=voice,speed=0.92,lang='en-us');z=np.where(np.abs(a)>.01)[0]
    sf.write(f'{W}/wav/{i:02d}.wav',a[max(0,z[0]-600):z[-1]+1800],sr)
