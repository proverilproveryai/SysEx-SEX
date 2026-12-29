module MidiStudy
extend self
def pt(*v);v.map(&:mm);end
def part(n)
 d=@m.definitions.add(n)
 d.description="Предварительная геометрия • рев. 0.2"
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
def wire(n,pts,c)
 d=part(n){pts.each_cons(2){|a,b|e=@e.add_line(pt(*a),pt(*b));e.material=c if e}}
 put(d,0,0,0)
end
def run
 @m=Sketchup.active_model
 @m.start_operation('MIDI 0.2',true)
 begin
 @m.entities.grep(Sketchup::ComponentInstance).each{|i|i.hidden=true if i.definition.name=='ThomThom'}
 black='#242834';gold='#DAA450';metal='#BBC5CC';green='#13775C';red='#CC4435'
 zones=@m.layers.add('Резерв • отключаемый')
 glass=@m.materials.add('Свободное пространство');glass.color='#49BDEC';glass.alpha=0.16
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
 post=part('Стойка 8'){solid(8,metal){f=@e.add_face(@e.add_circle(ORIGIN,Z_AXIS,2.5.mm,20));hole(0,0,0,1.5);f}}
 perf=part('MIDI • монтаж'){
 put(board,0,0,0)
 [3,47].product([2.4,67.6]).each{|x,y|put(post,x,y,-9.6);put(screw,x,y,0)}
 [3,7].each{|k|
 d=part(k==3 ? 'H11L1SR2M + DIP6' : 'SN74AHCT125N'){
 [0,7.62].each{|x|k.times{|j|put(pin,x,-j*2.54,0,"№#{x==0 ? j+1 : 2*k-j}")}}
 if k==3
 put(part('Адаптер DIP6'){box(-1,-6.54,1,9.62,8,1.5,green)},0,0,0)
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
 put(part('10 мкФ 16 В'){[0,-2.54].each{|y|put(pin,0,y,0)};cyl(0,-1.27,1,2.5,11,'#194783')},*xy('T10'),0,'C3')
 put(part('J3 1×5'){box(-1.25,-11.41,0,2.5,12.66,2.5,black);5.times{|j|put(pin,0,-2.54*j,0);cyl(0,-2.54*j,1,0.32,7,gold)}},*xy('B12'),0)
 %w[A02-A05 D05-E05 B02-F05 E02-E05 H02-F05 E08-E16 F08-F18 G08-G10 J10-J16 G08-F12 E10-E08 F10-F08 U02-U05 U08-U14 V02-V05 V08-O05 W02-W18 M05-M18 N05-E12 J08-N05 J05-J16 P05-P14 Q05-Q18 S05-S18 M08-M14 N08-N14 O08-O18 Q08-Q14 R08-R18 M10-M08 N10-N18 B12-B14 C12-C16 D12-D18 T10-T14 U10-U18 A14-X14 A16-X16 A18-X18].each_with_index{|s,j|
 a,b=s.split('-').map{|p|xy(p)};z=-3.5-j%4*0.55
 wire(s,[[*a,-2],[*a,z],[*b,z],[*b,-2]],gold)}
 }
 usb=part('USB-C'){box(-4.5,0,0,9,7,3.4,metal);box(-3.9,-0.1,0.5,7.8,0.2,2.4,black)}
 key=part('Тактовая кнопка'){box(-2,-2,0,4,4,2,metal);cyl(0,0,2,1.4,1.4,black)}
 strip=part('ESP 1×22'){box(-1.25,0,-4.1,2.5,55.88,2.5,black);22.times{|j|cyl(0,1.27+j*2.54,-10,0.32,11,gold)}}
 esp=part('ESP32-S3-N16R8'){
 box(-14,0,-1.6,28,65,1.6,black)
 [-12.7,12.7].each{|x|put(strip,x,3,-0.0)}
 [-6,6].each{|x|put(usb,x,-1,0,x<0 ? 'USB MIDI ?' : 'UART POWER ?');put(key,x,10,0,x<0 ? 'BOOT ?' : 'RESET ?')}
 box(-9,39,0,18,19,3,metal);box(-9,58,0,18,7,1,green)}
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
 @e=@m.entities
 result=[]
 [false,true].each{|stack|
 x=stack ? 25 : 74;z=stack ? 26 : 2
 d=part(stack ? 'B • ярусы' : 'A • рядом'){
 put(perf,0,0,0);put(esp,x,0,z)
 [17,53].each_with_index{|u,j|
 put(din,u,108,3,j==0 ? 'J1 IN' : 'J2 OUT',X_AXIS,90)
 [-13,13].each{|dx|put(screw,u+dx,108,3,nil,X_AXIS,-90);put(nut,u+dx,105,3,nil,X_AXIS,90)}
 (j==0 ? %w[A02 B02] : %w[U02 V02 W02]).each_with_index{|s,k|
 a=(k==2 ? 2 : k*2+1)*Math::PI/4
 wire("DIN #{s}",[[u+5*Math.cos(a),87,3+5*Math.sin(a)],[u,78,k],[1-k,73,k],[1-k,xy(s)[1],k+1],[*xy(s),0]],red)}
 }
 %w[5V 3V3 GND GPIO4 GPIO5].each_with_index{|n,j|
 p=xy((66+j).chr+'12')
 wire(n,[[*p,8],[*p,11],[53+j,54-j*3,11],[53+j,44-j*3,z-7],[x+(stack ? 12.7 : -12.7),44-j*2.54,z-7]],gold)}
 }
 i=put(d,stack ? 132 : 0,0,0)
 b=i.bounds;result<<[b.width,b.height,b.depth].map{|v|v.to_mm.round(2)}
 reserve=part("Зоны #{d.name}"){
 [-6,6].each{|dx|box(x+dx-5.75,-31,z-2,11.5,29.9,8,glass);box(x+dx-3,7,z+3.4,6,6,10,glass)}
 box(x-17,58,z-10,34,19,22,glass)
 [17,53].each{|u|box(u-10,110,-7,20,40,20,glass);box(u-10,71,-7,20,15,20,glass)}}
 put(reserve,stack ? 132 : 0,0,0).layer=zones
 }
 @m.rendering_options['ModelTransparency']=true
 @m.active_view.camera=Sketchup::Camera.new(pt(101,-130,330),pt(101,58,6),Y_AXIS,false)
 @m.active_view.zoom_extents
 @m.commit_operation
 result.inspect
 rescue Exception=>e
 @m.abort_operation
 [e.message,e.backtrace.first(4)].inspect
 end
end
end
MidiStudy.run
