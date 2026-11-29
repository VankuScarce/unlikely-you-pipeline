"""Shorten long pauses in a narration take: any silence (below -45 dBFS) longer than MAX seconds is cut down to MAX.
Usage: python cap_pauses.py IN.wav OUT.wav [MAX=0.55]"""
import sys,subprocess,numpy as np
src,dst=sys.argv[1:3]; sr=48000; MAXS=float(sys.argv[3]) if len(sys.argv)>3 else 0.55
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-f','f32le','-ar',str(sr),'-ac','1','-'],capture_output=True).stdout,np.float32)
w=480; n=len(a)//w; e=20*np.log10(np.sqrt((a[:n*w].reshape(n,w)**2).mean(1))+1e-9)
q=e<-45; keep=np.ones(n,bool); i=0; MAX=int(MAXS*sr/w)
while i<n:
  if q[i]:
    j=i
    while j<n and q[j]: j+=1
    if j-i>MAX: keep[i+MAX//2:j-MAX//2]=False
    i=j
  else: i+=1
out=np.concatenate([a[k*w:(k+1)*w] for k in range(n) if keep[k]])
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-',dst],input=out.astype(np.float32).tobytes())
