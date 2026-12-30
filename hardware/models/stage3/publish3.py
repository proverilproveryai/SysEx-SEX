from design import *
import hashlib
mcp=json.loads((R/'mcp-lengths.json').read_text())
assert len(mcp)==len(routes)==len(rows)==49
for (n,_,p),row in zip(routes,rows):
 assert n==row[0] and abs(L(p)-mcp[n])<1e-5 and abs(float(row[5])-mcp[n])<=.0051
 row[5]=f'{mcp[n]:.2f}'
with open('docs/WIRING.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(hdr);w.writerows(rows)
text=['# Проводка 3C • SysEx-SEX','','[Нарезка CSV](WIRING.csv) · [Сборка](ASSEMBLY.md) · [Исходная ведомость этапа 2](stage3/baseline/WIRING.md)','','![Сторона пайки](../hardware/previews/stage3/wiring.png)','','Используйте каждую строку один раз. В 41 соединение Word входят 36 перемычек и пять проводов DIN. Добавлены пять проводов J3 и три шины. Сечение в мм², длины в мм. Оси трасс из SketchUp сверены с полилиниями расчёта. Изменены десять внешних трасс. Начало и конец соединений сохранены. Изоляция предполагается Ø0,64 для перемычек и Ø1,02 для внешних жил в модели. Проверьте фактический диаметр до нарезки, особенно жил 0,2 мм².','','Сервисный изгиб уже включён в ось. Столбец петли показывает разницу с упрощённым путём без изгиба. Отрезок = ось + запас с округлением вверх до 5 мм. На каждый конец оставлено по 3 мм у перемычек, 2 мм у шин, 6 мм у DIN и 5 мм у J3. Запас расходуется на подгонку и заделку. Размер зачистки определите по лепестку или клемме. Провод перед пайкой проверьте нитью. Снимать плату с гнёздами вместе.','','Всего по осям %.2f мм. Запас 338 мм. Нарезка %d мм с округлением, на 50 мм больше варианта C этапа 2. Сначала отложите 1 045 мм на перемычки, 180 мм на шины и 845 мм на два жгута.'%(sum(mcp.values()),sum(row[8] for row in rows)),'']
for title,g in [('Перемычки снизу',rows[:36]),('Шины B–W, столбцы 14 / 16 / 18',rows[36:39]),('DIN • CD1–CD5',rows[39:44]),('Жгут J3 • CE1–CE5',rows[44:])]:
 text+=['## '+title,'','|'+'|'.join(hdr)+'|','|'+'---|'*10]+['|'+'|'.join(map(str,row))+'|' for row in g]+['',f'Длина по оси {sum(mcp[r[0]] for r in g):.2f} мм, нарезать {sum(r[8] for r in g)} мм.','']
text+=['Шины отметить красным 14 (+5 В), синим 16 (3V3) и чёрным 18 (общий). CD1/CD2 через седло Y=65, CD3–CD5 через Y=25. CE1 в открытый канал X=87,85, петли CE1–CE3 держать слева от заднего винта. Под выводами ESP не давить проводом на плату. На J3 ставится съёмная колодка. Подтвердить разрешённый отбор от 5Vin до подключения.']
Path('docs/WIRING.md').write_text('\n'.join(text),encoding='utf8')
out=Path('docs/stage3')
checks=[['USB shell width',10.2,11,0.4],['DIN barrel',18,19.3,.65],['M3 through',3,3.5,.25],['RST/BOOT gauge',2.5,3.9,.7],['Panel X',3.6,3.95,.35],['Panel Z',33.05,33.4,.35],['Lid CE5',33.661,35.6,1.939],['Tray P01','','',.649],['Tray CE1','','',.742]]
with open(out/'Critical dimensions.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['feature','part mm','limit mm','radial or one-sided margin mm']);w.writerows(checks)
with open(out/'Release gates and acceptance.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['gate','acceptance','status']);w.writerows([['Wire count','49 axes match MCP','checked'],['USB','Both plugs reach normal insertion depth','pending test'],['DIN','No rotation or panel movement under cable load','pending test'],['Seating','No board flex, rocking or compression of insulation','pending test'],['Service','Unplug J3, release ties, lift DIN and MIDI together','pending test'],['Print','Verify first layer, bridges, pilot sizes and fit coupon','pending'],['STL','Owner approval','hold']])
(out/'Verification.json').write_text(json.dumps({'revision':'3C','units':'mm','volumes_mm3':{k:v.volume() for k,v in bodies.items()},'source_sha256':hashlib.sha256((R.parent/'stage2/SysEx-Stage2.skp').read_bytes()).hexdigest(),'assembly_sha256':hashlib.sha256((R/'assembly.json').read_bytes()).hexdigest(),'routes':mcp,'cut_mm':sum(r[8] for r in rows),'cad_only':True,'physical_test':False,'stl_export':False},indent=2))

