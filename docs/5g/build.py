from pathlib import Path
import math,csv,json,re,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as H
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
R=Path('docs/5g');M=Path('hardware/models/simple5')
old=list(csv.reader(open('docs/WIRING.csv',encoding='utf-8-sig'),delimiter=';'))[1:]
prev={r[0]:r for r in old}
raw=json.loads((M/'trace-study.json').read_text(encoding='utf8'))
axis=json.loads((M/'mcp-lengths.json').read_text())
routes={n:(c,p) for n,c,p in json.loads((M/'assembly.json').read_text())['routes']}
ends={n:(a,b) for n,a,b,d in raw}
spec=[r for r in csv.reader(open('docs/PERFBOARD-02.csv',encoding='utf-8-sig'),delimiter=';') if r[0]=='D']
assert len(ends)==len(axis)==len(routes)==51
def xy(k):return int(k[1:]),ord(k[0])-64
def world(k):
 i,j=xy(k);return 38.41+(i-1)*2.54,74.21-(j-1)*2.54
rows={}
for n,a,b,d in raw:
 c,p=routes[n]
 assert abs(d-axis[n])<.001 and abs(sum(math.dist(u,v) for u,v in zip(p,p[1:]))-axis[n])<.001
 for key,point in [(a,p[0]),(b,p[-1])]:
  if key.startswith(('DIN','ESP')):continue
  key=key.split()[-1];assert math.dist(world(key),point[:2])<.01,(n,key)
 if n.startswith(('PD','S')):
  r=spec[int(n[2:])+3 if n.startswith('PD') else int(n[1])-1]
  assert r[3:5]==[a,b]
  col={'5V':'Красный','3V3':'Синий','GND':'Чёрный'}[r[1]]
  area='0,14';extra=6;how='Изолированная перемычка, пайка'
  if n.startswith('S'):col='Лужёная медь';area='0,25';extra=4;how='Голая шина, пайка отводов'
 else:
  r=prev[n];assert r[1:3]==[a,b]
  col,area=r[3:5];extra=int(r[7]);how=r[-1] if n.startswith('C') else 'Изолированная перемычка, пайка'
 if n=='CE1':how='Стоп до проверки 5Vin. '+how
 rows[n]=[n,a,b,col,area,round(axis[n],3),extra,5*math.ceil((axis[n]+extra)/5),how]
parts=[('R1','220 Ом','A05 D05'),('R2','2,2 кОм','G10 J10'),('R3','10 кОм','J05 J08'),('R4','220 Ом','U05 U08'),('R5','220 Ом','V05 V08'),('D1','1N4148','E02 H02'),('C1','100 нФ','E10 F10'),('C2','100 нФ','M10 N10'),('C3','10 мкФ 16 В','T10 U10'),('U1','H11L1SR2M','E05 F05 G05 G08 F08 E08'),('U2','SN74AHCT125N','M05 N05 O05 P05 Q05 R05 S05 S08 R08 Q08 P08 O08 N08 M08'),('J3','JST-XH ×5','B12 C12 D12 E12 F12')]
pads=set('A02 B02 U02 V02 W02'.split()+[k for _,_,s in parts for k in s.split()])
def nets(data):
 g={k:{k} for k in pads}
 for n,a,b,*_ in data:
  if n.startswith('C'):continue
  keys={a,b}
  if n.startswith('S'):
   for i in range(1,19):
    for j in range(1,25):
     k=chr(64+j)+str(i).zfill(2)
     if abs(math.dist(xy(k),xy(a))+math.dist(xy(k),xy(b))-math.dist(xy(a),xy(b)))<.001:keys.add(k)
  for k in list(keys):keys.update(g.get(k,set()))
  for k in keys:g[k]=keys
 return g
g=nets(raw);o=nets(old)
assert len(pads)==48 and all(g[k]&pads==o[k]&pads for k in pads)
groups=[['S1','S2','S3','S4']]
for lo,hi in [(7.6,9),(6.4,7.6),(5.6,6.4),(0,5.6)]:
 groups.append(sorted([n for n,(c,p) in routes.items() if n.startswith('P') and lo<=min(t[2] for t in p)<hi],key=lambda n:-min(t[2] for t in routes[n][1])))
groups[1:2]=[groups[1][:12],groups[1][12:]]
groups.append([n for n in ends if n.startswith('C')])
order=sum(groups,[]);assert len(order)==len(set(order))==51
def save(name,lines):
 with (R/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,delimiter=';').writerows(lines)
save('WIRING.csv',[['ID','Откуда','Куда','Цвет','мм²','Ось мм','Запас мм','Заготовка мм','Соединение']]+[rows[n] for n in order])
print(groups,sum(r[7] for r in rows.values()))
for k in sorted(pads):
 if k==min(g[k]&pads):print(sorted(g[k]&pads))

for n,f in [('A','arial'),('B','arialbd')]:pdfmetrics.registerFont(TTFont(n,'C:/Windows/Fonts/'+f+'.ttf'))
C=Canvas(str(R/'SysEx-5G.pdf'),pagesize=A4);C.setTitle('SysEx-SEX • Монтаж D • 5Г')
ink='#17344B';green='#00776D';red='#B23824';gray='#627688';light='#EAF1F5'
def t(x,y,s,z=10,col=ink,f='A',center=False):
 C.setFillColor(H(col));C.setFont(f,z/mm)
 assert x+pdfmetrics.stringWidth(s,f,z)/mm*(.5 if center else 1)<208,(x,s)
 (C.drawCentredString if center else C.drawString)(x,-y,s)
def rect(x,y,w,h,col):C.setFillColor(H(col));C.rect(x,-y-h,w,h,stroke=0,fill=1)
def line(a,b,u,v,col=ink,w=.3):
 C.setLineWidth(w);C.setStrokeColor(H(col));C.line(a,-b,u,-v)
def dot(x,y,r,col):
 C.setFillColor(H(col));C.circle(x,-y,r,stroke=0,fill=1)
def para(x,y,s,width=180,size=10,col=ink):
 for ln in simpleSplit(s,'A',size,width*mm):
  t(x,y,ln,size,col);y+=size*.49
 return y+3
def page(title,sub):
 if C.getPageNumber()>1 or getattr(C,'used',False):C.showPage()
 C.used=True;C.scale(mm,mm);C.translate(0,297);C.setLineCap(1)
 t(13,13,'SYSEx-SEX    /    5Г     •     D     /     5Б.2',10,green,'B');t(181,13,'%02d'%C.getPageNumber(),11,green,'B')
 t(13,26,title,18,ink,'B');t(13,35,sub,9,gray)
 line(13,278,197,278,gray);t(13,286,'ПРОЕКТ   /   До сверки макета и отдельного согласования не резать плату и не паять.',9,red,'B')
def pic(p,x,y,w,h):
 C.drawImage(str(p),x,-y-h,w,h,preserveAspectRatio=True,anchor='c')
def table(ns,y):
 head=['ID','Начало','Конец','Цвет','мм²','Ось','+ мм','Итог']
 for j,n in enumerate(['']+ns):
  r=rows[n][:8] if n else head
  if j%2==0:rect(13,y-5,184,7,light)
  for a,s in zip([15,35,69,105,141,156,173,186],r):t(a,y,str(s),8.6,green if not j else ink,'B' if a in (15,186) else 'A')
  y+=7
 return y+2
page('Сборка MIDI-интерфейса','Плата 13 × 24  /  51 отрезок  /  ESP32-S3-N16R8  /  корпус с защёлками')
pic('hardware/previews/simple5/open.png',13,41,184,111)
y=160
for s in ['Сейчас можно проверить детали, приложить бумажный шаблон, примерить стойки и прозвонить пустую плату. Дождитесь результатов печати PLA. Резка и окончательная пайка требуют согласования.',
'Страницы 2–3 — контур и раскладка. Страницы 4–9 — оборот платы по слоям. Страница 10 — DIN и J3. Страница 11 — прозвонка. Страница 12 — установка в корпус. В конце общая ведомость.',
'Используйте только ведомость D. Одна строка соответствует одному отрезку. Таблицы в конце повторяют шаги монтажа. Перемычки P и PD имеют разные номера. Старая ведомость 3C относится к другой разводке.',
'Рабочее место — без подключённых USB и MIDI. Используйте вытяжку у пайки, держите лицо вне дыма флюса и защищайте глаза. Обрезаемые выводы придерживайте. Прозванивайте только обесточенную сборку.',
'Питание через 5Vin не подтверждено для конкретной ревизии платы. Красный CE1 до проверки оставить отсоединённым и изолированным. Сборку не включать.']:
 y=para(13,y,s,182,10,red if '5Vin' in s else ink)
page('Контур и контрольная примерка','Только рисунки ниже в масштабе 1:1. Печатать на A4 при 100 %. Контур пока не разрешён к резке.')
for f,x in enumerate((33,125)):
 def X(u):return x+(50-u if f else u)
 t(x-4,49,['Детали • белая сетка','Пайка • медные кольца'][f],10,green,'B')
 rect(x,60,50,70,'#E3F4EF');rect(min(X(35.16),X(50)),60,14.84,70,'#F9DCD6')
 for i in range(18):
  u=X(3.41+i*2.54)
  if i in (0,11,12,13,17):t(u,58,str(18-i),5.5,ink,'B',True)
  for j in range(24):
   v=65.79+j*2.54
   dot(u,v,.54,green if i==11 and 1<=j<=5 else gray);dot(u,v,.32,'#FFFFFF')
   if not i:t(u+(6 if f else -6),v+.7,chr(65+j),6)
 line(X(35.16),60,X(35.16),130,red,.4)
 t(x+25,138,'Отход '+('слева' if f else 'справа'),10,red,'B',True)
line(22,149,122,149);line(192,45,192,145)
for i in range(11):
 line(22+i*10,147,22+i*10,151);line(190,45+i*10,194,45+i*10)
t(127,150,'Обе шкалы по 100 мм',9)
y=162
for s in ['1. Проверьте обе шкалы и все крайние отверстия на просвет. Верх — ряд A. Цифры здесь заводские. Сохранить 06–18. Между 06 и 05 отмечена готовая кромка. От A до X по центрам 58,42 мм. Зелёным отмечен J3.',
'2. Вырежьте только бумагу. Перенесите на картон толщиной с макетку. Проверьте прижимы, J3, две оставшиеся крепёжные дырки и отсутствие опоры на A02. Макет 35,16 × 70 мм расчётный. Подтвердите контур отдельно.',
'3. После согласования работайте с пустой платой. Уточните материал и допустимость диска по инструкции инструмента. Зафиксируйте плату на подкладке. Нужны защита глаз, подходящая защита дыхания и удаление пыли у источника. Если материал или защита неизвестны, отложите резку.',
'4. Разметьте со стороны отхода с учётом фактической ширины диска и припуска на доводку. Не ведите центр диска по красной линии. Доведите край до разметки, удалите пыль, осмотрите медь и повторите примерку. Отбракуйте плату с трещинами, отслоением или замыканиями у края.']:
 y=para(13,y,s,181,9.5)
assert y<278
def loc(k,back=True):
 i,j=xy(k);return 24+7*((13-i) if back else i-1),57+7*(j-1)
def grid(back=True):
 rect(16,45,100,185,light)
 for i in range(1,14):
  x=loc('A%02d'%i,back)[0];t(x,51,'%02d'%i,7.8,green,'B',True)
 for j in range(24):
  y=57+7*j;t(11,y+1,chr(65+j),8,ink,'B',True)
  for i in range(13):
   dot(24+i*7,y,.85,'#ACBFCA');dot(24+i*7,y,.43,'#FFFFFF')
 t(66,227,'A01 справа сверху' if back else 'A01 слева сверху',8,green,'B',True)
page('Установите детали по координатам','Вид со стороны деталей. С этой страницы номера столбцов проектные. Заводской номер = 19 − проектный.')
grid(False)
for j,(n,val,s) in enumerate(parts):
 a=s.split();x,y=loc(a[0],False);u,v=loc(a[-1],False)
 if n.startswith('U'):
  rect(x-2,y-2,25,loc(a[len(a)//2-1],False)[1]-y+4,'#2A415A')
  t(x+10.5,y+(7 if n=='U1' else 21),n,10,'#FFFFFF','B',True)
 else:
  line(x,y,u,v,green if n[0]=='R' else '#B77732',3.8)
  t((x+u)/2,(y+v)/2+1,n,7,'#FFFFFF','B',True)
 for k in a:dot(*loc(k,False),1.05,'#FFFFFF');dot(*loc(k,False),.66,ink)
 if n in ('D1','C3','U1','U2','J3'):dot(x,y,1.15,red)
 t(122,51+14*j,n+'   '+val,9,ink,'B')
 t(122,56+14*j,s if len(a)==2 else {'U1':'1 E05 → 3 G05 • 4 G08 → 6 E08','U2':'1 M05 → 7 S05 • 8 S08 → 14 M08','J3':'B12–F12 • B12 красный'}[n],8,green)
y=238
for s in ['Сначала примерьте насухо. Паяйте по порядку R1–R5, D1, адаптер U1, U2, J3, C1–C3. Проверьте зазор R4/R5 и C1/R2. Неполярные резисторы и C1/C2 можно развернуть.',
'Красная точка — полоса D1 к E02, плюс C3 к T10, вывод 1 U1 и U2, контакт питания B12. Метка U2 к A. У U1 до пайки проверьте соответствие всех шести выводов адаптера. Панельки в высоте корпуса не учтены.']:
 y=para(13,y,s,183,9.3)

notes=['Шины — четыре отдельных куска лужёной меди. Прихватите концы и пропаяйте все точки отводов из списка. Оставьте шины раздельными до PD22. Краевые прямоугольники изолированы, их не используем.',
'Проверьте посадку каждой заготовки до пайки. У перемычек на соседние отверстия отрезок включает хвосты для удержания и подгонки. Не укладывайте весь остаток под плату.',
'В D12, E08, F10 и M08 сходятся вывод и два провода. Подводите жилы со стороны меди к выводу. Не забивайте отверстие несколькими жилами. Не оставляйте голых участков над соседними точками.',
'До следующего слоя проверьте F08, P08, D12 и C12. В точках на одной шине контакт преднамеренный. Провода на пересечениях должны оставаться изолированными.',
'PD20 огибает J3 со стороны будущей кромки, на рисунке слева. Не выпускайте провод за край. До последнего слоя проверьте G10, J08, P05, U08, M10, N05 и J10.',
'Сначала P16 и P19, затем P20 и PD06. В самом конце PD22 соединяет обе шины земли. После каждого провода проверьте его концы. На пересечении с PD11 оставьте P19 дальше от платы.']
def path(n,col,width):
 pts=[(108-(x-38.41)*7/2.54,57+(74.21-y)*7/2.54) for x,y,z in routes[n][1]]
 for p,q in zip(pts,pts[1:]):line(*p,*q,col,width)
for j,ns in enumerate(groups[:-1]):
 page(['Четыре короткие шины','Вход и короткие отводы','Земля и конденсаторы','Подтяжки и питание J3','Отводы к микросхемам','Длинные перемычки'][j],'Оборот • шаг %d из 6. Поверните вокруг вертикали, ряд A остаётся сверху. Масштаб увеличен.'%(j+1))
 grid()
 for n in sum(groups[:j],[]):path(n,'#A9BBC5',.8)
 for i,n in enumerate(ns):
  col='#'+routes[n][0];a,b=ends[n]
  path(n,'#FFFFFF',2.2);path(n,col,1.3)
  for k in (a,b):dot(*loc(k),1.6,col);dot(*loc(k),.68,'#FFFFFF')
  y=56+i*12;line(121,y-1,125,y-1,col,1.4);t(128,y,n,9,ink,'B');t(142,y,a+' – '+b,9);t(175,y,str(rows[n][7])+' мм',9,green,'B')
 t(121,46,'ID        Концы                 Отрезок',8,gray)
 if j==0:
  for i,s in enumerate(['S1   5 В     L09 M09 N09','         P09 Q09 T09 U09','S2   3V3    I05 I07 I09 I10','S3   GND   M04 N04 Q04 S04 W04','S4   GND   L11 M11 N11 O11 R11 U11']):
   t(120,116+9*i,s,8.4)
  para(121,171,'Цвет шин обозначает цепь. Все четыре шины из лужёной меди без изоляции.',72,9)
 y=para(13,239,notes[j],182,10)
 y=para(13,y,'Цветом показан текущий шаг, серым — уже уложенное. Паяйте в точках по таблице. Простое пересечение линий связи не создаёт.',182,9,green)
 assert y<278
page('Подключение DIN и ESP32','DIN на панели • маркировку контактов проверять на самом гнезде. J3 съёмный, ключ проверить до обжима.')
pic('hardware/previews/simple5/wiring.png',13,39,184,91)
y=table(groups[-1],138)
for s in ['До пайки наденьте термоусадку. CD1–CD5 припаять к лепесткам и плате, закрыть лепестки. У IN свободны 1, 2, 3. У OUT свободны 1, 3. Не соединяйте IN №2 с землёй.',
'CE2–CE5 обжать под конкретные контакты JST-XH и припаять к соответствующим штырям ESP. Прозвонить каждую жилу отдельно. TX и RX здесь означают GPIO4 и GPIO5, не штатные контакты с надписями TX/RX.',
'CE1 — отложить. Требуется схема конкретной платы или подтверждение производителя о допустимом отборе тока через 5Vin. Измерения напряжения без нагрузки недостаточно. Питание пока не подавать.']:
 y=para(13,y,s,182,9.3,red if 'отложить' in s else ink)
assert y<278,y
page('Прозвонка без питания','Отключите J3 от ESP, оба USB и все внешние кабели. Режим сопротивления, сначала замкните щупы.')
checks=[]
y=48
for key,name in [('B12','5 В'),('C12','3V3'),('D12','GND'),('E12','TX'),('F12','RX'),('A02','IN 4'),('B02','IN 5'),('D05','R1 → U1'),('U02','OUT 4'),('V02','OUT 5'),('O05','U2 → R5')]:
 dest=sorted((g[key]&pads)-{key})
 t(14,y,name,10,green,'B');t(42,y,key,10,ink,'B');t(60,y,'   '.join(dest),9)
 checks.extend([[name,key,b,'Как у замкнутых щупов',''] for b in dest]);y+=9
t(14,41,'Цепь',9,gray);t(42,41,'Щуп 1',9,gray);t(60,41,'Щуп 2 • по очереди',9,gray)
for s in ['Показание внутри каждой строки должно быть близко к сопротивлению замкнутых щупов. Отдельно прозвоните все 51 отрезок по ведомости и все отводы шин. Для жгута проверяйте оба конца до подключения.',
'Оставить свободными G05 (U1 №3), R05, S08, P08 (U2 №6, 8, 11). Проверьте под увеличением, что на них нет мостиков. Между концами резисторов, диода или конденсатора перемычек быть не должно.',
'Проверьте отсутствие устойчивого короткого замыкания между B12, C12 и D12 попарно. Заряд конденсатора может дать краткий сигнал. IN №4 и №5 не должны звониться на GND. OUT №2 должен звониться на D12.',
'Проверьте полосу D1, плюс C3 и выводы 1 обеих микросхем. Сопоставьте ключ J3 с меткой B12. При сомнении остановитесь. Прозвонка не доказывает правильность источника питания или работу MIDI.']:
 y=para(13,y,s,180,10)
assert y<278
checks.extend([['Изоляция',a,b,'Без устойчивого КЗ',''] for a,b in [('B12','C12'),('B12','D12'),('C12','D12'),('A02','D12'),('B02','D12')]])
checks.extend([[n,*ends[n],'Проверить отдельно без питания',''] for n in order])
for n in groups[0]:
 a,b=ends[n]
 for k in sorted({p for i in order if i.startswith('PD') for p in ends[i]}-{a,b}):
  if abs(math.dist(xy(k),xy(a))+math.dist(xy(k),xy(b))-math.dist(xy(a),xy(b)))<.001:checks.append([n+' отвод',a,k,'Как у замкнутых щупов',''])
save('CHECK.csv',[['Цепь','Щуп 1','Щуп 2','Ожидание','Факт']]+checks)
page('Укладка в корпус 5Б.2','После подтверждения результатов PLA и размеров крепежа. Стойки и прижимы не должны изгибать платы.')
pic('hardware/previews/simple5/exploded.png',13,40,184,106)
y=151
for s in ['1. Четыре стойки 6 мм с внутренней резьбой с двух сторон под прижимы макетки. Для ESP четыре пары 10 мм и 6 мм с хвостом 6 мм вниз. Крепите снизу восемью M3×6. Сверху ещё восемь M3×6. Удерживайте стойки от проворота.',
'2. DIN крепятся на снятой панели четырьмя винтами M3×8 с гайками после пробы C1. Опустите панель и плату вместе. Пропустите свободные стяжки через щели дна. Не натягивайте лепестки. Установите торцевые прижимы.',
'3. Уложите жгут под ESP без контакта с опорами. Установите ESP разъёмами к передней стенке. Закрепите боковые планки выступами вниз. Проверьте ход J3 и петли у крышки. Не подключайте к питанию до проверки CE1.',
'4. Заведите задние зацепы и закройте передние язычки. Для снятия нажмите их внутрь и приподнимите передний край. Перед подъёмом плат отсоедините J3 за корпус, освободите стяжки. Поднимайте макетку с панелью.']:
 y=para(13,y,s,182,10)
assert y<278
for i in range(3):
 page('Ведомость D  •  %d / 3'%(i+1),'Сечение в мм². Длины в мм. Ось уже содержит изгибы. Это повтор монтажных шагов, не второй комплект.')
 y=table(order[i*17:i*17+17],49)
 for s in ['Итог — длина заготовки. К длине трассы добавлен запас на оба конца, затем округление вверх до 5 мм. На конец предусмотрено 2 мм у шин, 3 мм у перемычек, 6 мм у DIN и 5 мм у J3. Не зачищать на весь запас.',
 'Сначала проверьте нитью и одной заготовкой. Наружный диаметр в модели 0,64 мм у перемычек, 1,02 мм у внешних проводов. Для другой изоляции или клемм повторите примерку. Сечение и диаметр изоляции проверяются отдельно.',
 'Всего 37 изолированных перемычек, четыре шины, пять проводов DIN и пять J3. По осям 1228,08 мм, заготовки 1705 мм с CE1. Для CE1 действует запрет подключения до проверки 5Vin.']:
  y=para(13,y,s,182,9.6)
 assert y<278
C.save()
import pymupdf as fitz
from PIL import Image
doc=fitz.open(R/'SysEx-5G.pdf');assert len(doc)==15
out=Image.new('RGB',(960,1020),'white')
for i,p in enumerate(doc):
 assert all(0<=a[0]<a[2]<595.5 and a[3]<842 for a in p.get_text('blocks'))
 im=p.get_pixmap(matrix=fitz.Matrix(.24,.24)).pil_image()
 out.paste(im,(i%5*192,i//5*340))
assert sum(abs(q['rect'].width/mm-100)<.01 or abs(q['rect'].height/mm-100)<.01 for q in doc[1].get_drawings() if q['type']=='s')>=2
for i,n in [(2,'parts'),(8,'solder')]:doc[i].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(R/(n+'.png'))
out.save(Path(os.environ['TEMP'])/'proof5g.png')

