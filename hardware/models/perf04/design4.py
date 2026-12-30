"""Stage 3C. Run from repository root. Coordinates mm. No STL export."""
import math,json,csv
from pathlib import Path
import numpy as np
from manifold3d import Manifold as M,CrossSection as CS,OpType
R=Path('hardware/models/perf04')
C=json.loads((R.parent/'stage2/scene.json').read_text())['C']
W,D,H,floor,wall,lid=122,90,38,2.2,2.4,2.4
Z=H-lid
pcbZ=11.8; ex=97; espZ=18
panelT=3.6; radial=0.65; pilot=1.25; through=1.75
cover=[(x,y) for x in (11,116.3) for y in (5.6,84.4)]
mounts=[(x,y) for x in (47,60) for y in (6,84)]
clamps=[(ex+s*17.6,y) for s in (-1,1) for y in (16,41)]
def block(x,y,z,a,b,c):return M.cube([a,b,c]).translate([x,y,z])
def pin(x,y,z,r,h,r2=-1):return M.cylinder(h,r,r2,32).translate([x,y,z])
def xp(x,y,z,r,h):return M.cylinder(h,r,r,48).rotate([0,90,0]).translate([x,y,z])
def rounded(x,y,z,w,d,h,r):
 return CS.square([w-2*r,d-2*r]).offset(r,quality=32).extrude(h).translate([x+r,y+r,z])
def add(ss):return M.batch_boolean(ss,OpType.Add)
def clean(m):
 m=m.simplify(.0001)
 assert m.volume()>0 and len(m.decompose())==1,(m.status(),len(m.decompose()))
 return m
# side panel keyed in two stepped guides; inserted vertically
base=rounded(0,0,0,W,D,Z,4)-rounded(wall,wall,floor,W-2*wall,D-2*wall,H,1.6)
base-=block(-1,4.7,2.2,8,80.6,40)
for y in [2,82.5]:
 base+=block(0,y if y>10 else 3.8,2,1.3,3.7,33.6)
 base+=block(3.95,y,2,2.25,5.5,33.6)
base+=block(3.95,6,2,2.25,78,3.2)
panel=block(0,5,floor,panelT,80,Z-floor-.35)
for y in [4.9,82.2]:panel-=block(-1,y,2,2.65,2.9,H)
for y in [25,65]:
 panel-=xp(-1,y,17,9+radial,6)
 for k in (-13,13):panel-=xp(-1,y+k,17,through,6)
# separated USB openings, window width 11
base-=block(82,1.6,14,30,1,25)
for x in [ex-6,ex+6]:base-=block(x-5.5,-1,15,11,6,9.4)
top=rounded(0,0,Z,W,D,lid,4)
top+=block(3.95,10,Z-2,2,70,2.25)
# corner bosses anchored along height into front or rear wall
for x,y in cover:
 base+=pin(x,y,2,4.45,Z-2)+block(x-3.1,1.9 if y<45 else 84,2,6.2,4.1,Z-2)
 base-=pin(x,y,Z-11,pilot,13)
 top-=pin(x,y,Z-1,through,5)
# Paired edge hold-downs, seated outside the laminate
clips={}
for y in [6,84]:
 low=y==6
 b=rounded(43.8,2.8 if low else 77.6,11.8,19.4,9.6,3,1.1)
 for x in (47,60):
  base+=pin(x,y,2,3.4,9.8)
  base+=block(x-2.5,6 if low else 77.6,2,5,6.4,8.2)
  base+=block(x-2.5,6 if low else 80.35,10,5,3.65,1.8)
  base-=pin(x,y,3.15,pilot,10)
  b-=pin(x,y,10,through,6)
 clips['Hold-F' if low else 'Hold-R']=clean(b)
base+=block(31.7,37,2,3,12,10)
base+=block(70.46,38,2,2.1,8,10)
# side bars transfer vertical load to board seats; relieve soldered headers
bars=[]
for side in [-1,1]:
 x=ex+side*17.6
 rail=rounded(x-3.35,11,2,6.7,35,17.4,1.6)
 rail+=block(min(x,ex+side*14.3),12,2,3.3,33,16.3)
 if side>0:rail+=block(x,12,2,5.5,33,15)
 for y in [16,41]:
  rail+=block(ex+side*9.3-1.6,y-3,2,3.2,6,14.4)
  rail+=block(min(x,ex+side*9.3),y-3,2,8.3,6,4)
  rail-=pin(x,y,10.4,pilot,10)
 # Stops on the USB end and outside the antenna
 base+=block(ex+side*10.4-1.1,60.4,2,2.2,4,16.4)+block(ex+side*10.4-1.1-(2 if side<0 else 0),60.4,2,4.2,6,13)
 base+=rail
 bar=rounded(min(x-3.35,ex+side*10.15-.78),11,19.4,11.58,35,3.2,1.1)
 for y in (16,41):
  bar+=block(ex+side*10.15-.78,y-2.5,18,1.56,5,1.6)
  bar-=pin(x,y,18,through,6)
 bars.append(clean(bar))
base+=block(ex-11,1.35,2,22,1.45,13)+block(ex-.5,1.35,14.8,1.0,1.45,3.6)
# floor wire saddles with through slots for releasable lacing, open on top
for yy in (25,65):
 saddle=block(22,yy-6,2,4,12,10)
 saddle-=block(23,yy-7,7,2,14,2.6)
 base+=saddle
for x in (71.55,75.1):base+=block(x,24,2,1.05,12,5)
# button holes 
for y in (31.6,36.6):top-=pin(ex+5.3,y,Z-1,1.95,6)
# Recessed line lettering. Coordinates use a 4 x 6 cell.
font={'S':'460600402046','E':'46060040','X':'0046 0640','U':'06004046','B':'00063645433403 33424000','C':'46060040','O':'0006464000','M':'0006234640','I':'0646 260020 0040','N':'00064046','T':'0646 2620','R':'0006464303 2340','A':'00064640 0343','D':'00062645413000','F':'000646 0333','-':'0333','y':'044400 444010','s':'440402424000','x':'0044 0440'}
font.update({'S':'460603434000','E':'46060040 0333','B':'0006464303 434000','I':'0646 2620 0040','y':'042244 2220'})
def mark(label,x,y,unit,thick):
 glyphs=[]
 for j,c in enumerate(label):
  for path in font[c].split():
   pts=[(x+unit*(6*j+int(a)),y+unit*int(b)) for a,b in zip(path[::2],path[1::2])]
   for (u,v),(s,t) in zip(pts,pts[1:]):
    l=math.hypot(s-u,t-v)
    glyphs.append(block(-thick/2,-thick/2,0,l+thick,thick,.7).rotate([0,0,math.degrees(math.atan2(t-v,s-u))]).translate([u,v,H-.4]))
 return add(glyphs)
for args in [('SysEx-SEX',38,43,.86,.84),('IN',9,63,.56,.67),('OUT',9,23,.56,.67),('USB',87,5,.46,.58),('COM',99,5,.46,.58),('RST',107,35.6,.41,.54),('BOOT',107,30.4,.41,.54)]:
 top-=mark(*args)
bodies={**clips,'Tray':clean(base),'Lid':clean(top),'DIN-panel':clean(panel),'Clamp-L':bars[0],'Clamp-R':bars[1]}
def mesh(m):
 g=m.to_mesh()
 return [g.vert_properties[:,:3].round(5).tolist(),g.tri_verts.tolist()]
print({k:(round(v.volume()),v.num_tri()) for k,v in bodies.items()})

# conductor centre lines. Source 39 board paths are kept unless the audit requires changes.
def smooth(pts,r):
 def mix(a,b,t):return a+(b-a)*t
 a=np.array(pts,float);out=[a[0]]
 for i,b in enumerate(a[1:-1],1):
  u,v=a[i-1],a[i+1]
  u=mix(b,u,min(.44,r/math.dist(u,b)));v=mix(b,v,min(.44,r/math.dist(v,b)))
  for t in np.linspace(0,1,7):out.append(mix(mix(u,b,t),mix(b,v,t),t))
 out.append(a[-1]);return np.round(out,4).tolist()
def L(p):return sum(math.dist(x,y) for x,y in zip(p,p[1:]))
baseline=json.loads((R.parent/'stage3/assembly.json').read_text())
ref={r[0]:r for r in baseline['routes']}
before={r[0]:r for r in list(csv.reader(open('docs/WIRING.csv',encoding='utf-8-sig'),delimiter=';'))[1:]}
trial=json.loads(Path('docs/PERFBOARD-03.json').read_text())
def grid(code):
 return (38.41+2.54*(int(code[1:])-1),74.21-2.54*(ord(code[0])-65))
routes=[];rows=[]
def record(n,a,b,c,p):
 routes.append([n,c,p]);rows.append([n,a,b,round(L(p),3)])
for n in 'P01 P02 P03 P04 P05 P08 P10 P13 P15 P16 P19 P20 CD1 CD2 CD3 CD4 CD5'.split():
 record(n,*before[n][1:3],*ref[n][1:])
for r in trial['routes']:
 n=r['id'];record(n,*before[n][1:3],ref[n][1],r['points_mm'])
spec=[r[1:5] for r in csv.reader(open('docs/PERFBOARD-02.csv',encoding='utf-8-sig'),delimiter=';') if r[0]=='D']
zmap={'PD06':4.05,'PD11':6.65,'PD12':7.6,'PD22':3.5}
for j,(net,kind,a,b) in enumerate(spec):
 col={'5V':'CE4335','3V3':'2474C5','GND':'202133'}[net]
 x,y=grid(a);u,v=grid(b)
 if j<4:
  record('S%d'%(j+1),a,b,col,[[x,y,9.88],[u,v,9.88]])
 else:
  n='PD%02d'%(j-3)
  z=zmap.get(n,7.75 if math.dist((x,y),(u,v))<6 else 6.35)
  def node(p):
   xx,yy=grid(p)
   for _,_,l,r in spec[:4]:
    if abs(math.dist(grid(l),grid(r))-math.dist(grid(l),(xx,yy))-math.dist(grid(r),(xx,yy)))<.001:return 9.88
   return 9.45
  mid=[(x,y,z),(u,v,z)]
  if n=='PD20':mid=[(68.1,y,z),(68.1,v,z),(u,v,z)]
  record(n,a,b,col,smooth([(x,y,node(a)),*mid,(u,v,node(b))],.72))
assert len(rows)==len(routes)==51
print('Totals',sum(r[-1] for r in rows))
(R/'trace-study.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
# Hard geometry and component registries
parts=[]
for n,label,p,rx,rz,l in C['parts']:
 if n in ('HEX8','M3x6'):continue
 if label=='ESP':p[0]=ex
 if n=='M3-nut':p[0]=panelT
 parts.append([n,label,p,rx,rz,l])
for bolt,points,z in [('M3x10',cover,H),('M3x10',mounts,14.8),('M3x10',clamps,22.6)]:
 for x,y in points:parts.append([bolt,'Cover' if z==H else 'PCB' if z==14.8 else 'Bar',[x,y,z],0,0,'Hardware'])
for y in [12,38,52,78]:parts.append(['M3x8','DIN',[-1.5,y,17],-90,90,'Hardware'])
gauges={}
for j,x in enumerate([ex-6,ex+6]):
 gauges['USB-'+str(j)]=rounded(x-5.1,-28,15.7,10.2,30,8,1)+block(x-2.6,-40,17,5.2,13,5.2)
payload=dict(bodies={n:mesh(m) for n,m in {**bodies,**gauges}.items()},parts=parts,routes=routes)
(R/'assembly.json').write_text(json.dumps(payload,ensure_ascii=False),encoding='utf8')
