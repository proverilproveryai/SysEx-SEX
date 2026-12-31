from design7 import *
import itertools
def pipe(path,r):
 pts=np.array(path);u=None;V=[];F=[];N=10
 for i,p in enumerate(pts):
  t=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];t/=np.linalg.norm(t)
  if u is None:u=np.eye(3)[np.argmin(abs(t))]
  u=u-t*(t@u);u/=np.linalg.norm(u)
  v=np.cross(t,u)
  for j in range(N):
   a=math.tau*j/N;V.append(p+r*(math.cos(a)*u+math.sin(a)*v))
   if i:
    l=i*N+j;k=i*N+(j+1)%N
    F.extend([(l-N,k-N,k),(l-N,k,l)])
 end=(len(pts)-1)*N
 for j in range(1,N-1):F.extend([(0,j+1,j),(end,end+j,end+j+1)])
 import manifold3d as md
 return M(md.Mesh(np.array(V,dtype=np.float32),np.array(F,dtype=np.uint32)))
P={n:pipe(p,.32 if n[0]!='C' else .51) for n,c,p in routes}
for name,x in P.items():
 assert x.volume()>0,name
for k,b in bodies.items():
 print(k,sorted((round(b.min_gap(v,3),3),n) for n,v in P.items())[:4])
for n,b in bodies.items():
 for k,o in (bodies|gauges|inserts).items():
  if n!=k and (b^o).volume()>.0001:print('overlap',n,k,(b^o).volume())
for n,k in itertools.combinations(P,2):
 if n[0]=='S' or k[0]=='S' or set(next(r[1:3] for r in rows if r[0]==n))&set(next(r[1:3] for r in rows if r[0]==k)):continue
 if (P[n]^P[k]).volume()>.0001:print('wire',n,k)

# envelopes of boards, underside contacts, buttons, connector shells, tool and hardware
pcb=block(35,10,10.2,35.16,70,1.6)
esp=block(ex-14,3.1,16.4,28,57,1.6)
headers=add([block(ex+s*12.7-1.25,3.73,13.9,2.5,55.88,2.5) for s in (-1,1)])
pins=add([pin(ex+s*12.7,5+j*2.54,8,.32,11) for s in (-1,1) for j in range(22)])
checks={'PCB':pcb,'ESP':esp,'headers':headers,'antenna':block(ex-9,59.6,18,18,7,1),'pins':pins,'shield':block(ex-9,41.1,18,18,18.5,3.2)}
for x in [91,103]:checks['USB'+str(x)]=block(x-4.5,2,18,9,7.1,3.4)
for y in (25,65):
 checks['DIN'+str(y)]=xp(0,y,17,8,14)
 for u in [y-11.3,y+11.3]:checks['nut'+str(u)]=xp(panelT,u,17,3.15,2.4)
for x,y in mounts:checks['head'+str((x,y))]=pin(x,y,15.6,2.6,2)
for k,o in checks.items():
 for n,b in bodies.items():
  if (b^o).volume()>.0001:print('interference',k,n,round((b^o).volume(),3))
 for n,b in P.items():
  if (b^o).volume()>.0001 and not (k=='pins' and n.startswith('CE')):print('wire/body',k,n,round((b^o).volume(),3))
for x,y in mounts+clamps+cover:
 z=15.6 if (x,y) in mounts else 25 if (x,y) in clamps else 38
 tool=pin(x,y,z+2,3,55)
 for n,b in (bodies|P|checks).items():
  if n=='Lid' and z<38:continue
  if (tool^b).volume()>.0001:print('driver',x,y,n)

# Baseline register of solder below the perfboard. Contacts at wire terminals intentional.
def grid(code):
 return (38.41+2.54*(int(code[1:])-1),74.21-2.54*(ord(code[0])-65))
pads='E05 F05 G05 G08 F08 E08 M05 N05 O05 P05 Q05 R05 S05 S08 R08 Q08 P08 O08 N08 M08 A05 D05 U05 U08 V05 V08 G10 J10 J05 J08 E02 H02 E10 F10 M10 N10 T10 U10 B12 C12 D12 E12 F12'.split()
for k in pads:
 x,y=grid(k);o=pin(x,y,9.3,.8,.9)+pin(x,y,8.8,.29,1.4)
 for r in rows:
  if k not in r[1:3] and (o^P[r[0]]).volume()>.0001:print('pad',k,r[0])
for i,r in enumerate(rows):
 n=r[0]
 if n.startswith('S'):
  for s in rows:
   if s[0]!=n and not any(abs(math.dist(grid(r[1]),grid(k))+math.dist(grid(k),grid(r[2]))-math.dist(grid(r[1]),grid(r[2])))<.001 for k in s[1:3] if len(k)==3 and k[1:].isdigit()) and (P[n]^P[s[0]]).volume()>.0001:print('bus',n,s[0])
# straight drop installation tests
for k,o in {'panel':panel,'esp':esp,'pcb':pcb,'pins':pins,**{n:i for n,i in checks.items() if n.startswith(('USB','nut','DIN'))}}.items():
 for delta in [.1,.5,1,2,4,8,12,16,20,24,28,32,36]:
  if (o.translate([0,0,delta])^base).volume()>.0001:print('lift',k,delta);break
for n,b in gauges.items():
 for delta in [0,1,2,3,6,12,20]:
  if (base^b.translate([0,-delta,0])).volume()>.0001:print('plug',n,delta)
# fasteners and parts along tool axes
for y in [13.7,36.3,53.7,76.3]:
 tool=xp(-42,y,17,3.2,40.5)
 assert (tool^base).volume()<.001
for y in [31.6,36.6]:
 assert (pin(102.3,y,21.2,1.25,28)^top).volume()<.001
print('test done')

for x in [91,103]:
 gauge=block(x-7,-18,13.7,14,20,12)
 print('USB shoulder',x,base.min_gap(gauge,2))
 assert base.min_gap(gauge,2)>.2
for n,b in P.items():
 if n.startswith('CE'):continue
 for dz in [.5,2,5,12,24,36]:
  assert (b.translate([0,0,dz])^base).volume()<.0001,(n,dz)
print('lift ok',len(pads))

def nets(rs):
 pts=set(pads+['A02','B02','U02','V02','W02'])
 g={k:{k} for k in pts}
 for n,a,b,*_ in rs:
  if n.startswith('C'):continue
  group={a,b}
  if n.startswith('S'):
   group.update(k for r in rs if not r[0].startswith('C') for k in r[1:3] if abs(math.dist(grid(a),grid(k))+math.dist(grid(b),grid(k))-math.dist(grid(a),grid(b)))<.001)
  for k in list(group):group.update(g.get(k,set()))
  for k in group:g[k]=group
 return {k:g[k]&pts for k in pts}
old=nets(list(before.values()));new=nets(rows)
assert old==new,{k:(old[k],new[k]) for k in old if old[k]!=new[k]}
print('nets ok',len(old))
for k in old:
 x,y=grid(k)
 tip=pin(x,y,1,.75,8.35)
 for n,b in P.items():
  if n.startswith(('CE','S')) or k in next(r[1:3] for r in rows if r[0]==n):continue
  if (tip^b).volume()>.0001:print('tip',k,n)

# print('CE1 near',(base^pipe(next(p for n,c,p in routes if n=='CE1'),1.15)).bounding_box())
for n,b in inserts.items():
 for k,o in (checks|P).items():
  if (b^o).volume()>.0001:print(n,k)
for x,y in mounts+clamps:
 assert (pin(x,y,-14,3,16.6)^base).volume()<.001

# approximate released tabs: progressively displace tip towards interior
def bend(v):
 if v[1]<6.3 and v[2]<35.6 and any(abs(v[0]-x)<5.2 for x in (29,71.5)):
  return (v[0],v[1]+1.75*min(1,(35.6-v[2])/12.5),v[2])
 return v
released=top.warp(bend)
for ang,dy,dz in [(a,0,0) for a in [0,.5,1,2,3,4,5,6,7,8,9,10,11,12,13,14]]+[(14,-i*.5,0) for i in range(1,7)]+[(14,-3,i) for i in (1,3,6,12,22)]:
 b=released.translate([0,-90,-Z]).rotate([-ang,0,0]).translate([0,90+dy,Z+dz])
 for n,o in (dict(Tray=base,Panel=panel)|P|checks).items():
  if (b^o).volume()>.001:print('opening',ang,dy,dz,n,(b^o).bounding_box());break

for k,b in bodies.items():
 for n,o in P.items():assert (o^b).volume()<.0001,(k,n)
for n,o in inserts.items():
 for k,b in inserts.items():
  if n!=k:assert (o^b).volume()<.0001,(k,n)
 for k,b in P.items():assert o.min_gap(b,1)>.25,(n,k,o.min_gap(b,1))

# bottom and top fasteners, vertical access and axial distances
for i,(x,y) in enumerate(mounts+clamps):
 z=15.6 if i<4 else 25
 screw=pin(x,y,.6,2.7,2)+pin(x,y,2.6,1.5,6)+pin(x,y,z,2.7,2)+pin(x,y,z-6,1.5,6)
 for k,o in (inserts|bodies|P).items():assert (screw^o).volume()<.0001,(i,k)
 for dz in [1,3,6,10,15,20,30,40]:
  assert (inserts['Spacer-'+str(i+1)].translate([0,0,dz])^base).volume()<.0001
print('hardware OK',min((o.min_gap(b,3),n,k) for k,o in inserts.items() for n,b in P.items()))

for pitch in (22,22.6,23,23.5):
 for y in (25,65):
  for s in (-1,1):assert (panel^xp(-1,y+s*pitch/2,17,1.5,6)).volume()<.001
for y in (25,65):assert (panel^xp(-1,y,17,8.5,6)).volume()<.001
print('DIN slots passed')

