"""Take-distance analysis for the NEXUS on-device wake check (2026-12-19).

Input: windows.json, written by the NEXUS test `local_take_probe` with NEXUS_TAKES_DUMP set. It holds, for each clip,
the 16 x 96 openWakeWord feature window the wake model scored highest, plus that score.

It compares ways of measuring how close a clip is to the "Nexus" takes (raw cosine, mean-removed, per-window z-score,
last 8 frames, Euclidean), each under dynamic time warping. It prints the overlap between real calls and other words,
first with both voices' calls as the takes, then with one voice ("the owner") as the takes. Needs numpy.
Usage: python probe_take_distance.py   (run in the folder holding windows.json)
"""
import json, numpy as np, sys
rows=json.load(open('windows.json'))
call=lambda n: n.startswith(('nexus_','heynexus_'))
W={r['name']:np.array(r['window']).reshape(16,96) for r in rows}
P={r['name']:r['prob'] for r in rows}
mean=np.mean([w for w in W.values()],axis=(0,1))
def dtw(a,b,fd):
    D=np.array([[fd(x,y) for y in b] for x in a]); n,m=D.shape
    C=np.full((n,m),np.inf); L=np.zeros((n,m))
    for i in range(n):
        for j in range(m):
            if i==0 and j==0: C[i,j]=D[0,0];L[i,j]=1;continue
            c=[(C[i-1,j],L[i-1,j]) if i else None,(C[i,j-1],L[i,j-1]) if j else None,(C[i-1,j-1],L[i-1,j-1]) if i and j else None]
            c=[x for x in c if x]; best=min(c,key=lambda x:x[0]/x[1]); C[i,j]=best[0]+D[i,j];L[i,j]=best[1]+1
    return C[-1,-1]/L[-1,-1]
cos=lambda x,y:1-x@y/(np.linalg.norm(x)*np.linalg.norm(y)+1e-9)
def variant(name,f,fd=cos):
    Wv={k:f(w) for k,w in W.items()}
    res=[]
    for n,w in Wv.items():
        others=[Wv[k] for k in Wv if k!=n and call(k)]
        d=min(dtw(w,o,fd) for o in others)
        res.append((d,call(n),n))
    calls=[d for d,c,_ in res if c]; non=[d for d,c,_ in res if not c]
    worst_call=max(calls); closest_non=sorted((d,n) for d,c,n in res if not c)[:4]
    print(f"{name:28s} calls max {worst_call:.3f}  non-calls min {min(non):.3f}  gap {min(non)/worst_call:.2f}  closest non {[(n,round(d,3)) for d,n in closest_non]}")
variant("raw",lambda w:w)
variant("minus global mean",lambda w:w-mean)
variant("minus window mean",lambda w:w-w.mean(0))
variant("z-score per dim",lambda w:(w-w.mean(0))/(w.std(0)+1e-6))
variant("last 8, minus global",lambda w:w[-8:]-mean)
variant("euclid minus global",lambda w:w-mean,lambda x,y:np.linalg.norm(x-y))
print("--- owner = one voice; takes = that voice's calls, leave one out ---")
for owner in ("david","zira"):
  for vname,f in [("raw",lambda w:w),("minus window mean",lambda w:w-w.mean(0)),("z-score",lambda w:(w-w.mean(0))/(w.std(0)+1e-6))]:
    Wv={k:f(w) for k,w in W.items()}
    takes=[k for k in Wv if call(k) and owner in k]
    res=[]
    for n,w in Wv.items():
        d=min(dtw(w,Wv[t],cos) for t in takes if t!=n)
        res.append((d,n))
    own=[d for d,n in res if call(n) and owner in n]
    non=sorted((d,n) for d,n in res if not call(n))
    print(f"{owner} {vname:18s} own calls max {max(own):.3f}  non-calls min {non[0][0]:.3f} ({non[0][1]})  non below own-max: {sum(1 for d,_ in non if d<=max(own))}/{len(non)}")
print("--- relative cut-offs, z-score ---")
f=lambda w:(w-w.mean(0))/(w.std(0)+1e-6)
Wv={k:f(w) for k,w in W.items()}
for owner in ("david","zira"):
    takes=[k for k in Wv if call(k) and owner in k]
    loo=[min(dtw(Wv[a],Wv[b],cos) for b in takes if b!=a) for a in takes]
    spread=max(loo)
    for n in sorted(Wv):
        if n in takes: continue
        d=min(dtw(Wv[n],Wv[t],cos) for t in takes)
        r=d/spread
        if call(n) or r<2.0: print(f"  {owner} spread={spread:.3f} {n:20s} d={d:.3f} ratio={r:.2f}")
    non=[min(dtw(Wv[n],Wv[t],cos) for t in takes)/spread for n in Wv if not call(n)]
    print(f"  {owner}: non-calls ratio quantiles", np.round(np.quantile(non,[0,.1,.25,.5]),2), "count >=2.0:", sum(r>=2.0 for r in non),"/",len(non))
