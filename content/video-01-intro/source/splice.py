import json,subprocess
D=json.load(open('/tmp/v/timed.json'));f=lambda x:round(x*30)
p=0;fl=[];n=0
cuts=[13,26,53]
fl.append('[0:v]split=4[a][b][c][d]')
for i,k in enumerate(cuts):
    fl.append(f"[{'abcd'[i]}]trim=start_frame={p}:end_frame={f(D[k-1]['start'])},setpts=PTS-STARTPTS[v{i}]");p=f(D[k-1]['end'])
fl.append(f"[d]trim=start_frame={p},setpts=PTS-STARTPTS[v3]")
fl.append('[v0][1:v][v1][2:v][v2][3:v][v3]concat=n=7:v=1[o]')
open('/tmp/v/f.txt','w').write(';'.join(fl))
