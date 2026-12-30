# encoding: UTF-8
# SketchUp 2025, fresh template only. Run once. Save to a NEW name manually.
# Based on ../../stage1.rb; axes and nominal dimensions in ../../docs/MECHANICAL-DESIGN.md.
module SysExLibrary
extend self
def pt(*v);v.map(&:mm);end
def part(n)
 d=@m.definitions.add(n)
 d.description="Предварительная геометрия • рев. 1.0"
 old=@e;@e=d.entities;yield;@e=old;d
end
def put(d,x,y,z,n=nil,axis=nil,a=0)
 t=Geom::Transformation.translation(pt(x,y,z))
 t*=Geom::Transformation.rotation(ORIGIN,axis,a.degrees) if axis
 i=@e.add_instance(d,t);i.name=n||d.name;i
end
def solid(h,c)
 old=@e;g=@e.add_group;@e=g.entities
 f=yield;f.reverse! if f.normal.z<0;f.pushpull(h.mm)
 g.material=c;@e=old;g
end
def box(x,y,z,w,l,h,c)
 solid(h,c){@e.add_face([[x,y],[x+w,y],[x+w,y+l],[x,y+l]].map{|u,v|pt(u,v,z)})}
end
def cyl(x,y,z,r,h,c)
 solid(h,c){@e.add_face(@e.add_circle(pt(x,y,z),Z_AXIS,r.mm,20))}
end
def hole(x,y,z,r)
 edges=@e.add_circle(pt(x,y,z),Z_AXIS,r.mm,12)
 edges.first.faces.min_by(&:area).erase!
end
def xy(s);[25+(s[1..].to_i-9.5)*2.54,35+(76.5-s.ord)*2.54];end
def run
 @m=Sketchup.active_model
 raise 'Use a fresh empty model' unless @m.path.empty? && !@m.modified? && @m.entities.all?{|i|i.respond_to?(:definition) && i.definition.name=='ThomThom'}
 @m.start_operation('SysEx library',true)
 begin
 @m.entities.each{|i|i.hidden=true}
 @m.options['UnitsOptions']['LengthUnit']=2
 black='#242834';gold='#DAA450';metal='#BBC5CC';green='#13775C';red='#CC4435'
 pad=part('Пайка Ø1.6'){cyl(0,0,-2.5,0.8,0.9,metal)}
 pin=part('Вывод THT'){cyl(0,0,-3,0.29,4,gold);put(pad,0,0,0)}
 board=part('Макетка 50×70'){
 solid(1.6,green){
 f=@e.add_face([pt(0,0,-1.6),pt(50,0,-1.6),pt(50,70,-1.6),pt(0,70,-1.6)])
 ('A'..'X').each{|r|1.upto(18){|j|hole(*xy(r+j.to_s),-1.6,0.5)}}
 [3,47].product([2.4,67.6]).each{|x,y|hole(x,y,-1.6,1.6)}
 f.valid? ? f : @e.grep(Sketchup::Face).max_by(&:area)
 }}
 screw=part('Винт M3 условный'){cyl(0,0,-6,1.5,6,metal);cyl(0,0,0,2.6,2,metal)}
 post=part('HEX M3 AF5 L8'){solid(8,metal){f=@e.add_face(@e.add_circle(ORIGIN,Z_AXIS,(5/Math.sqrt(3)).mm,6));hole(0,0,0,1.5);f}}
 perf=part('MIDI • монтаж'){
 put(board,0,0,0,'PCB')
 [3,7].each{|k|
 d=part(k==3 ? 'H11L1SR2M + DIP6' : 'SN74AHCT125N'){
 [0,7.62].each{|x|k.times{|j|put(pin,x,-j*2.54,0,"№#{x==0 ? j+1 : 2*k-j}")}}
 if k==3
 put(part('Адаптер DIP6'){box(-1,-6.54,1,9.62,8,1.5,green)},0,0,0)
 cyl(1.45,0,6,0.42,0.1,metal)
 put(part('H11L1SR2M'){box(0.56,-6.04,2.5,6.5,7,3.5,black)},0,0,0)
 else
 box(0.56,-17.12,1,6.5,19,4,black);cyl(1.6,0,5,0.45,0.1,metal)
 end}
 put(d,*xy(k==3 ? 'E05' : 'M05'),0,k==3 ? 'U1' : 'U2')}
 ['220 Ω','2k2','10k','1N4148'].each_with_index{|n,j|
 d=part(n){
 [0,7.62].each{|x|put(pin,x,0,0);cyl(x,0,1,0.26,0.7,gold)}
 body=part(n+' корпус'){cyl(0,0,0,0.26,7.62,gold);cyl(0,0,j==3 ? 1.81 : 0.81,j==3 ? 1 : 1.15,j==3 ? 4 : 6,j==3 ? red : '#E5C28A')
 cyl(0,0,2,1.04,0.45,black) if j==3}
 put(body,0,0,1.6,nil,Y_AXIS,90)}
 [[%w[R1 A05],%w[R4 U05],%w[R5 V05]],[%w[R2 G10]],[%w[R3 J05]],[%w[D1 E02]]][j].each{|id,s|put(d,*xy(s),0,id,Z_AXIS,%w[R1 R2 D1].include?(id) ? -90 : 0)}}
 ceramic=part('100 нФ'){[0,-2.54].each{|y|put(pin,0,y,0)};box(-1.3,-3.77,1,2.6,5,5,'#DC7526')}
 put(ceramic,*xy('E10'),0,'C1');put(ceramic,*xy('M10'),0,'C2')
 put(part('10 мкФ 16 В'){[0,-2.54].each{|y|put(pin,0,y,0)};cyl(0,-1.27,1,2.5,11,'#194783');cyl(0,-2.54,12,0.54,0.08,metal)},*xy('T10'),0,'C3')
 put(part('J3 1×5'){box(-1.25,-11.41,0,2.5,12.66,2.5,black);5.times{|j|put(pin,0,-2.54*j,0);cyl(0,-2.54*j,1,0.32,7,gold)}},*xy('B12'),0)
 }
 usb=part('USB-C'){box(-4.5,0,0,9,7,3.4,metal);box(-3.9,-0.1,0.5,7.8,0.2,2.4,black)}
 key=part('SMD switch'){box(-2.2,-1.7,0,4.4,3.4,1.9,metal);cyl(0,0,1.9,1.15,1.3,black)}
 strip=part('ESP 1x22'){box(-1.25,-1.27,-4.1,2.5,55.88,2.5,black);22.times{|j|cyl(0,j*2.54,-10,0.32,11,gold)}}
 esp=part('ESP32-S3-N16R8'){
 solid(1.6,'#182328'){
 f=@e.add_face([[-14,0],[14,0],[14,57],[-14,57]].map{|x,y|pt(x,y,-1.6)})
 [-12.7,12.7].each{|x|22.times{|j|hole(x,1.9+j*2.54,-1.6,0.5)}}
 f}
 [-12.7,12.7].each{|x|put(strip,x,1.9,0,x<0 ? 'L • 3V3 / 4 / 5 / 5Vin' : 'R • GND')}
 [-6,6].each{|x|put(usb,x,-1,0,x<0 ? 'USB ?' : 'COM ?')}
 put(key,5.3,33.5,0,'RST');put(key,5.3,28.5,0,'BOOT')
 put(part('S3 shield'){box(-9,38,0,18,18.5,3.2,metal)},0,0,0)
 put(part('Antenna'){box(-9,56.5,0,18,7,1,'#243937')},0,0,0)
 box(-8,26,0,6,5,2.1,black);box(-7,16,0,5,5,1.7,'#F8F3DE')
 cyl(-4.5,18.5,1.7,1.7,0.25,'#57AFA2')
 [1.5,4,6.5,9].each{|x|box(x,20,0,1.1,2.3,1,metal)}
 }
 din=part('DIN-5 180°'){
 solid(1.5,metal){
 f=@e.add_face([[-16,-3],[-7,-10],[7,-10],[16,-3],[16,3],[7,10],[-7,10],[-16,3]].map{|x,y|pt(x,y,0)})
 [-13,13].each{|x|hole(x,0,0,1.6)};f}
 cyl(0,0,1.5,9,14,metal)
 solid(2,black){f=@e.add_face(@e.add_circle(pt(0,0,-2),Z_AXIS,8.mm,32))
 5.times{|j|a=j*Math::PI/4;hole(5*Math.cos(a),5*Math.sin(a),-2,0.85)};f}
 5.times{|j|a=j*Math::PI/4; cyl(5*Math.cos(a),5*Math.sin(a),15.5,0.75,6,gold)}
 }
 nut=part('Гайка M3'){solid(2.4,metal){f=@e.add_face(@e.add_circle(ORIGIN,Z_AXIS,3.15.mm,6));hole(0,0,0,1.5);f}}

 plug=part('MIDI plug gauge'){cyl(0,0,0,10,26,black);cyl(0,0,26,5,10,metal);cyl(0,0,36,2.5,8,black)}
 mate=part('J3 socket 1x5'){box(-1.27,-11.43,0,2.54,12.7,13,black);5.times{|j|box(-0.65,-0.65-2.54*j,13,1.3,1.3,0.2,gold)}}
 @e=@m.entities
 put(perf,0,0,0,'01 • MIDI')
 put(esp,75,3,0,'02 • ESP')
 [113,150].each_with_index{|x,j|put(din,x,51,6,j==0 ? 'J1 IN' : 'J2 OUT',X_AXIS,180)
 put(plug,x,32,1,"MIDI plug #{j+1}",X_AXIS,90)}
 put(post,98,68,-3);put(screw,109,68,3);put(nut,120,68,0);put(mate,134,75,0)
 @m.active_view.camera=Sketchup::Camera.new(pt(118,-76,265),pt(82,34,0),Y_AXIS,false)
 @m.active_view.zoom_extents
 @m.commit_operation
 'OK'
 rescue Exception=>e
 @m.abort_operation
 [e.message,e.backtrace.first(4)].inspect
 end
end
end
result=SysExLibrary.run
raise result unless result=="OK"
m=Sketchup.active_model
raise 'Wrong model' unless m.path.empty? && m.definitions['MIDI • монтаж'] && !m.definitions['USB clearance']
m.start_operation('Library details',true)
begin
SysExLibrary.module_eval do
 @m=m
 @e=m.entities
 gray='#B4C3CB'
 # Separate gauges, never a third connector
 layer=m.layers.add('Проверка • доступ USB')
 mat=m.materials.add('Шаблон USB');mat.color='#32BDC9';mat.alpha=0.25
 gauge=part('USB clearance'){box(-5.75,-30,-4,11.5,30,8,mat)}
 [-6,6].each{|dx|put(gauge,75+dx,1.9,1.7,"USB access #{dx}").layer=layer}
 layer.visible=false
 midi=m.definitions['MIDI plug gauge']
 @e=midi.entities
 solid(7,gray){f=@e.add_face(@e.add_circle(pt(0,0,-7),Z_AXIS,6.6.mm,32));@e.add_circle(pt(0,0,-7),Z_AXIS,6.1.mm,32).first.faces.max_by(&:area).erase!;@e.grep(Sketchup::Face).first}
 5.times{|j|a=j*Math::PI/4;cyl(5*Math.cos(a),-5*Math.sin(a),-6,0.65,6,gray)}
 m.entities.select{|i|i.definition==midi}.each{|i|i.transform!(Geom::Transformation.translation(pt(0,-3,0)))}
 @e=m.definitions['DIN-5 180°'].entities
 box(-1.3,-7,15.5,2.6,0.45,7,gray)
 @e=m.definitions['ESP32-S3-N16R8'].entities
 {'5Vin'=>[-12.7,1],'3V3'=>[-12.7,21],'GND'=>[12.7,21],'GPIO4'=>[-12.7,18],'GPIO5'=>[-12.7,17]}.each{|n,(x,j)|m.definitions['ESP32-S3-N16R8'].set_attribute('J3',n,[x,1.9+j*2.54,-10.0])}
end
m.rendering_options['DrawSilhouettes']=false
m.active_view.zoom_extents
m.commit_operation
'OK'
rescue Exception=>e
m.abort_operation
[e.message,e.backtrace.first(3)].inspect
end

