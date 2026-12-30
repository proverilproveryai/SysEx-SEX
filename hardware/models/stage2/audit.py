import json, numpy as np
from itertools import combinations
s=json.load(open('hardware/models/stage2/scene.json'))
def samples(p):
 return np.concatenate([np.linspace(a,b,max(2,int(np.linalg.norm(np.subtract(a,b))*3))) for a,b in zip(p,p[1:])])
for k,sc in s.items():
 w={i:samples(p) for i,col,p in sc['routes']}
 print(k)
 for i,p in list(w.items())[39:]:
  hits=[]
  for n,a,b,g,_ in sc['boxes']:
   if ((p>np.array(a)-.5)&(p<np.add(a,b)+.5)).all(axis=1).any():hits.append((n,p[((p>np.array(a)-.5)&(p<np.add(a,b)+.5)).all(axis=1)][0].round(1)))
  if hits: print(i,hits)
 for i,p in list(w.items())[39:]:
  for j,q in list(w.items())[39:]:
   if i>=j:continue
   a,b=np.where(((p[:,None,:]-q[None,:,:])**2).sum(axis=2)<1.02**2)
   if len(a)>0:print(i,j,p[a[len(a)//2]].round(1),end='; ')
 print()

 if k=='A':
  for (i,p),(j,q) in combinations(list(w.items())[:39],2):
   a,b=np.where(((p[:,None,:]-q[None,:,:])**2).sum(axis=2)<.64**2)
   if j.startswith('S') and any(np.min(np.linalg.norm(q-x,axis=1))<.6 for x in [p[0],p[-1]]):continue
   if len(a)>0 and not any(np.linalg.norm(x-y)<.7 for x in [p[0],p[-1]] for y in [q[0],q[-1]]):print(i,j,p[a[len(a)//2]].round(1))

