
import sys,glob,soundfile as sf,sherpa_onnx as s,json
d="/tmp/video/sherpa-onnx-whisper-small.en/small.en-"
r=s.OfflineRecognizer.from_whisper(encoder=d+"encoder.int8.onnx",decoder=d+"decoder.int8.onnx",tokens=d+"tokens.txt",num_threads=1)
for i in range(1,1+len(glob.glob('/tmp/video/wav/*.wav'))):
    if i%4!=int(sys.argv[1]):continue
    a,sr=sf.read(f"/tmp/video/wav/{i:02d}.wav",dtype="float32");st=r.create_stream();st.accept_waveform(sr,a);r.decode_stream(st);print(i,st.result.text)
