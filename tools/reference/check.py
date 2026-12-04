import sys, subprocess, numpy as np
sys.argv=['x',sys.argv[1]]; import build as B
from scipy.signal import correlate
n=int(sys.argv[1]); segs=B.frames(n,B.ranges(n)); off=B.SRC[n][1]
F=str(B.OUT/f"{B.NAMES[n]}.mp4"); V=str(B.HOME/"Downloads"/f"{B.SRC[n][0]}.MOV")
def pcm(a): return np.frombuffer(subprocess.run(["ffmpeg","-v","error"]+a+["-ac","1","-ar","8000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(float)
t=0; res=[]
for k0,nf,a in segs:
    d=nf/30
    if d>2.5:
        x=pcm(["-ss",f"{t+0.3:.3f}","-t",f"{d-0.6:.3f}","-i",F]); y=pcm(["-ss",f"{k0/30+0.3:.3f}","-t",f"{d-0.6:.3f}","-i",V,"-map","0:a:0"])
        m=min(len(x),len(y)); c=correlate(x[:m],y[:m],"full"); res.append((np.argmax(c)-(m-1))/8)
    t+=d
r=np.array(res); print(f"part {n}: {len(r)} segments checked, offset ms median {np.median(r):.1f}, worst {r[np.argmax(abs(r))]:.1f}")
