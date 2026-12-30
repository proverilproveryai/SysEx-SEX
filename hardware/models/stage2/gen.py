"""Run in repository root, Python 3.10+. All coordinates and lengths in mm."""
from pathlib import Path
import math as m, json, zipfile, xml.etree.ElementTree as ET, csv
from itertools import pairwise
from collections import Counter
root=Path('hardware/models/stage2')
data=ET.fromstring(zipfile.ZipFile(next(Path().glob('MS*.docx'))).read('word/document.xml'))
rows=[]
for i in [5,6,8]:
 for tr in data.findall('.//{*}tbl')[i].findall('{*}tr')[1:]:
  cells=[''.join(t.text or '' for t in td.findall('.//{*}t')).strip() for td in tr.findall('{*}tc')]
  rows.append(cells[1:4])
local=[r for r in rows if 'DIN' not in r[0]]
din=[r for r in rows if 'DIN' in r[0]]
assert len(local)==36 and len(din)==5 and len(set(tuple(r[:2]) for r in rows))==41
def xy(k):return (3.41+2.54*(int(k[1:])-1),64.21-2.54*(ord(k[0])-65))
def mix(a,b,t):return [x*(1-t)+y*t for x,y in zip(a,b)]
def smooth(points,r):
 out=[points[0]]
 for a,b,c in zip(points,points[1:],points[2:]):
  p=mix(b,a,min(.44,r/m.dist(a,b)));q=mix(b,c,min(.44,r/m.dist(b,c)))
  for j in range(7):
   t=j/6;out.append(mix(mix(p,b,t),mix(b,q,t),t))
 out.append(points[-1])
 return [[round(x,4) for x in pt] for pt in out]
def length(p):return sum(m.dist(a,b) for a,b in pairwise(p))
palette=dict(Красный='CE4335',Синий='2474C5',Чёрный='202133',Зелёный='20996A',Фиолетовый='9157BD',Оранжевый='F1792F',Жёлтый='F6BC25',Медь='BF7D43')
wires=[];scenes={}
def wire(id,s,t,color,points,allow,section,method,r=4,loop=None):
 p=smooth(points,r) if r else points
 l=length(p);extra=l-length(smooth(loop,r)) if loop else 0
 assert extra>=-.01
 rec=[id,s,t,color,section,round(l,2),round(extra,2),allow,m.ceil((l+allow)/5)*5,method]
 wires.append(rec)
 return [id,palette[color],p]
common=[]
for j,(a,b,c) in enumerate(local):
 x,y=xy(a);X,Y=xy(b);z=-3.85-(j%2)*1.15
 if a in ('N05','V08','G08') and y!=Y:z=-6.25
 if a in ('M05','N10','J05','F08','E08'):z=-5.0
 if a in ('M08','N08','J10','E10','F10'):z=-3.85
 dy=1.15 if a in ('M05','J05','E08') else -1.15 if a in ('N10','F08') else 0
 if j+1 in (14,23,26):dy=1.1;z=-5.15
 if j+1==10:z=-4.05
 if j+1==20:z=-7.45
 pts=[(x,y,-2.35),(x,y+dy,z),(X,Y+dy,z),(X,Y,-2.35)]
 common.append(wire('P%02d'%(j+1),a,b,c,pts,6,'0,14','пайка с двух сторон',.8))
for i,k in enumerate(['14','16','18']):
 common.append(wire('S%d'%(i+1),'B'+k,'W'+k,'Медь',[(*xy(r+k),-2.05) for r in 'BW'],4,'0,25','лужёная шина, пайка отводов',0))
for key,(W,D,H,bx,by,ex,ez,dxs) in dict(A=(112,116,38,12,9,87,18,[26,68]),B=(94,110,58,11,57,38,48,[71,24]),C=(132,90,38,35,10,107,18,[65,25])).items():
 B=key=='B';C=key=='C';bz=11.8;ey=3.1;dz=19 if B else 17
 parts=[];boxes=[];routes=[];panels=[];vol=0
 def world(x,y,z):return (bx+y,by-x,bz+z) if B else (bx+x,by+y,bz+z)
 def part(n,label,p,rx=0,rz=0,layer='Parts'):parts.append([n,label,p,rx,rz,layer])
 def box(label,p,size,group='Base',col='394651'):
  global vol
  assert min(size)>0
  boxes.append([label,p,size,group,col])
  if group in ('Base','Lid','Clips'):vol+=m.prod(size)
 def block(label,x,y,z,w,d,h,group='Base',col='394651'):box(label,[x,y,z],[w,d,h],group,col)
 part('MIDI-board','MIDI',(bx,by,bz),0,-90 if B else 0)
 part('ESP32-S3','ESP',(ex,ey,ez))
 part('J3-mate','J3',world(*xy('B12'),2.5),0,-90 if B else 0)
 for x in [3,47]:
  for y in [2.4,67.6]:
   part('HEX8','M3 L8',world(x,y,-9.6));part('M3x6','M3',world(x,y,0))
 for id,col,p in common:routes.append([id,col,[world(*pt) for pt in p]])
 block('Floor',0,0,0,W,D,2.2)
 # Front wall with common window, rear or left DIN panel
 for x,w in [(0,ex-13),(ex+13,W-ex-13)]:block('Front',x,0,2.2,w,2.2,H-4.4)
 block('USB sill',ex-13,0,2.2,26,2.2,ez-5.2)
 block('USB lintel',ex-13,0,ez+6,26,2.2,H-ez-8.2)
 block('Right',W-2.2,2.2,2.2,2.2,D-4.4,H-4.4)
 if C:block('Rear',0,D-2.2,2.2,W,2.2,H-4.4)
 else:block('Left',0,2.2,2.2,2.2,D-4.4,H-4.4)
 panels.append([C,dxs,dz,W,D,H])
 vol+=2.2*((D-4.4 if C else W)*(H-4.4)-2*m.pi*(9.6**2+2*1.7**2))
 for j,u in enumerate(dxs):
  def dinxyz(x,y,z):return (-y-1.5,u+x,dz+z) if C else (u+x,D+y+1.5,dz+z)
  rz=90 if C else 0
  part('DIN5',['J1 IN','J2 OUT'][j],dinxyz(0,0,0),90,rz)
  part('MIDI-plug','DIN cable',dinxyz(0,2.1,0),-90,rz,'Cable')
  for x in [-13,13]:
   part('M3x6','DIN screw',dinxyz(x,0,0),-90,rz)
   part('M3-nut','DIN nut',dinxyz(x,-3.7,0),90,rz)
 for x in [ex-6,ex+6]:
  block('USB-C cable',x-5.5,-27.9,ez-2.3,11,30,8,'Cable','19242F')
  block('USB strain relief',x-2.6,-40,ez-1,5.2,12.1,5.2,'Cable','202E38')
 # Lid with access window above the two switches
 lx=ex+1.3;ly=ey+24.5
 for x,y,w,d in [(0,0,lx,D),(lx+8,0,W-lx-8,D),(lx,0,8,ly),(lx,ly+13,8,D-ly-13)]:
  block('Cover',x,y,H-2.2,w,d,2.2,'Lid','93A7AC')
 # Side brackets with lower shelf and removable retaining toe 
 for side in (-1,1):
  a=ex+side*16.5
  if B:
   for y in [4.6,60]:
    ax=a-5.5 if y==60 and side<0 else a
    if ax!=a:block("Bridge cross",(ax),58.4,27,5.5,3.2,2.2,"Clips","D08A44")
    block('Bridge leg',ax-1.6,y-1.6,2.2,3.2,3.2,24.8,'Clips','D08A44')
   block('Rail',a-1.8,3,27,3.6,59,2.2,'Clips','D08A44')
  for y in [15,43]:
   foot=29.2 if B else 2.2
   block('ESP pillar',a-2,y-2,foot,4,4,ez-foot,'Clips','D08A44')
   block('ESP ledge',min(a,ex+side*9),y-1.6,ez-12,7.5,3.2,1.4,'Clips','D08A44')
   block('ESP seat',ex+side*9.5-1,y-1.6,ez-10.6,2,3.2,9,'Clips','D08A44')
   block('Toe',min(a,ex+side*11),y-1.5,ez+1.1,5.5,3,1.8,'Clips','D08A44')
   block('Toe riser',a-1.5,y-1.5,ez,3,3,1.1,'Clips','D08A44')
 for x in [5.4,W-5.4]:
  for y in [5.4,D-5.4]:
   block('Lid boss',x-2.6,y-2.6,2.2,5.2,5.2,H-4.4)
   part('M3x6','Cover screw',(x,y,H),0,0,'Lid')
 for j,(s,t,color) in enumerate(din):
  u=dxs[int(j>=2)];pin=int(s[-1]);off={4:3.5355,5:-3.5355,2:0}[pin]
  a=((18.5,u+off,dz+(5 if pin==2 else 3.5355)) if C else (u+off,D-18.5,dz+(5 if pin==2 else 3.5355)))
  x,y,z=world(*xy(t),0);end=(x,y,z);hi=15.5+j*1.95
  if C:
   mid=(24+j*1.1,a[1],hi);last=(32+j*.35,y,hi)
   bends=[(25+j*1.1,a[1],hi),(25+j*1.1,a[1]+(9 if j<2 else -9),hi),(31,a[1]+(9 if j<2 else -9),hi)]
  elif B:
   mid=(a[0],D-29,hi);last=(x+(4 if j>=2 else 0),65+j*1.2,hi)
   sign=-1 if j<2 else 1
   bends=[(a[0]+sign*11,D-28,hi),(a[0]+sign*11,D-35,hi)]
  else:
   mid=(a[0],D-29,hi);last=(8.5-j*1.25,85+j*1.35,hi)
   bends=[(a[0]+6,D-29,hi),(a[0]+6,D-34,hi),(a[0]-3,D-34,hi)]
  tail=([(last[0],y,hi)] if not B and not C else [])+[(x,y,hi),end]
  routes.append(wire(key+'D'+str(j+1),s,t,color,[a,mid,*bends,last,*tail],12,'0,14','пайка DIN и PCB',3,[a,mid,last,*tail]))
 for j,(pin,color,n) in enumerate([('5Vin','Красный',1),('3V3','Синий',21),('GND','Чёрный',21),('GPIO4','Фиолетовый',18),('GPIO5','Зелёный',17)]):
  s=chr(66+j)+'12';x,y,z=world(*xy(s),15.7)
  end=(ex+(12.7 if j==2 else -12.7),ey+1.9+n*2.54,ez-8)
  ze=[5,3.3,4.6,6.1,7.35][j];zh=28.4+j*1.21
  if B:
   zh=30.1+[1,4,2,3,0][j]*1.25
   mid=(x,y+5,zh);last=(x-6.35,y-5,zh)
   loop=[(x+1.27,y+10,zh),(x-6.35,y+10,zh)]
   xx=end[0]+[0,6,-3,3,0][j]
   tail=[(xx,y-5,zh),(xx,end[1],zh)]+([(end[0],end[1],zh)] if xx!=end[0] else [])+[end]
  else:
   lane=ex-23.4+j*1.3
   mid=(x+5+j*1.35,y,zh);last=(lane,y,zh)
   loop=[(x+5+j*1.35,y+(10 if j<4 else -10),zh),(lane-6,y+(10 if j<4 else -10),zh)]
   yy=end[1]-(3 if j==2 else 0)
   tail=[(lane,y,ze),(lane,yy,ze),(end[0],yy,ze),end]
  routes.append(wire(key+'E'+str(j+1),'J3 '+s,'ESP '+pin,color,[(x,y,z),mid,*loop,last,*tail],10,'0,2' if j<3 else '0,14','обжим J3, пайка к штырю ESP',4,[(x,y,z),mid,last,*tail]))
 # Low open saddles for removable ties, one per bundle branch
 for x,y,z in ([(27,55,12),(27,34,12),(83.6,37,2.7)] if C else ([(72,69,12),(22,69,12),(84,29,25)] if B else [(7,70,12),(53,86,12),(63.6,37,2.7)])):
  block('Tie foot',x-1.6,y-1.5,2.2,3.2,3,z-2.2,'Clips','379C9B')
  block('Tie saddle',x-2.5,y-1.5,z,5,3,1,'Clips','379C9B')
  for dx in [-2.5,1.8]:block('Tie ear',x+dx,y-1.5,z+1,.7,3,1.5,'Clips','379C9B')
 scenes[key]=dict(size=[W,D,H],parts=parts,boxes=boxes,routes=routes,panels=panels,volume=round(vol/1000,1))

assert len(wires)==69
(root/'scene.json').write_text(json.dumps(scenes,ensure_ascii=False),encoding='utf8')
headers=['ID','Начало','Конец','Цвет','мм²','Ось, мм','Из них петля, мм','Запас, мм','Отрезок, мм','Соединение']
with open('docs/WIRING.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(headers);w.writerows(wires)
lines=['# Проводка • расчётная нарезка, этап 2','','На одну сборку берите общий список и только один вариант. 36 перемычек + 5 DIN = 41 соединение Word. Ещё 5 жил ESP и 3 шины дают 49 отрезков. Цвета шин отмечать на концах в порядке 14 красный, 16 синий, 18 чёрный. См. [CSV](WIRING.csv).','','Длины в миллиметрах, сечения в мм². Геометрия взята из полилиний scene.json с шестью сегментами на каждом скруглении. Петля показана как прибавка к трассе без её изгиба и уже входит в ось. Запас прибавляется один раз. Отрезок = округление вверх до 5 мм суммы оси и запаса. Учтены 3 мм на конец перемычки, 2 мм на конец шины, 6 мм на конец DIN, 5 мм на конец жгута ESP. Короткие перемычки формовать до обрезки, длинный лишний вывод после пайки укоротить. Для силовых жил проверить совместимость с обжимом.','','Предварительная нарезка. Сначала изготовить по одному шаблону из нити на реальных деталях. Трассы обозначают оси, толщина изоляции, номера DIN с тыла, размеры колодки, минимальный радиус и ход разборки ещё не проверены. Перед снятием плат отсоединить J3 и освободить жгуты. DIN извлекать вместе с платой, отсоединив панельный крепёж. Не тянуть за пайку. Питание с 5Vin требует проверки схемы платы.','']
for k,g in [('Общие соединения',wires[:39])]+[(k,wires[39+i*10:49+i*10]) for i,k in enumerate('ABC')]:
 lines+=['## '+k,'','|'+'|'.join(headers)+'|','|'+'---|'*10]+['|'+'|'.join(map(str,row))+'|' for row in g]+['',f'По оси {sum(r[5] for r in g):.1f} мм, нарезка {sum(r[8] for r in g)} мм.','']
 print(k,[round(sum(r[i] for r in g),2) for i in [5,6,7,8]],scenes.get(k,{}).get('volume'))
Path('docs/WIRING.md').write_text('\n'.join(lines),encoding='utf8')

