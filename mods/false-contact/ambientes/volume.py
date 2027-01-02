# ganho com limitador: python volume.py entrada saida ganho_db  (teto -1 dBFS, antecipa 5 ms, solta em 80 ms)
import wave,array,sys,math
from collections import deque
w=wave.open(sys.argv[1]); p=w.getparams(); s=array.array("h",w.readframes(p.nframes)); w.close(); assert p.sampwidth==2 and p.nchannels==1
g=10**(float(sys.argv[3])/20); T=10**(-1/20)*32767; A=int(.005*p.framerate); rel=math.exp(-1/(.08*p.framerate)); N=len(s)
need=[min(1,T/max(1e-9,abs(x*g))) for x in s]+[1]*A
q=deque(); m=[]                      # menor ganho na janela futura
for i in range(N+A):
    while q and need[q[-1]]>=need[i]: q.pop()
    q.append(i)
    if q[0]<i-A: q.popleft()
    if i>=A: m.append(need[q[0]])
e=1; h=[]                            # solta devagar
for v in m: e=v if v<e else min(v,1-(1-e)*rel); h.append(e)
acc=sum([1]*A); buf=deque([1]*A); o=[]   # media suaviza a entrada; a janela garante o teto
for i in range(N):
    acc+=h[i]-buf.popleft(); buf.append(h[i]); o.append(max(-T,min(T,s[i]*g*acc/A)))
o=array.array("h",[round(x) for x in o]); cl=sum(abs(x)>=int(T) for x in o)
w=wave.open(sys.argv[2],"wb"); w.setparams(p); w.writeframes(o.tobytes()); w.close(); print("reducao max dB",round(20*math.log10(min(m)),1),"no teto",cl,"de",N)
