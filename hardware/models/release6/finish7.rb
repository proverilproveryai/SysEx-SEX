m=Sketchup.active_model
path=File.join(__dir__,'SysEx-SEX-R6.skp')
raise unless m.title=='draft' && !File.exist?(path) && m.pages.count==0
m.entities.each{|i|i.hidden=false;i.layer=m.layers.add(i.name+' screws') if ['Anchor','PCB','Bar'].include?(i.name)}
m.shadow_info['DisplayShadows']=false
v=m.active_view
all=m.layers.map(&:name)
[['01 • Корпус',['Cable']],['02 • Подключение',[]],['03 • Монтаж',['Lid','Cable']],['04 • Пайка',['Lid','Tray','Cable','Hardware','Anchor screws','PCB screws','Bar screws','Standoffs']],['05 • Основание',all-['Tray']],['06 • Стойки',all-['Tray','Anchor screws','Standoffs']]].each_with_index{|(n,off),i|
 m.layers.each{|l|l.visible=!off.include?(l.name) unless l==m.layers[0]}
 target=SysExCase.point(i==1 ? 40 : 61,i==1 ? 35 : 45,18)
 cam=Sketchup::Camera.new(target.offset(Geom::Vector3d.new([[ -0.54,-1,1.1],[-0.63,-1,1.1],[-0.25,-0.45,1.2],[0,-0.3,-1],[-0.22,-0.65,1.35],[-0.22,-0.65,1.35]][i]),520.mm),target,i==3 ? Y_AXIS : Z_AXIS,false)
 cam.height=([150,205,151,126,140,140][i]).mm
 v.camera=cam
 page=m.pages.add(n)
 page.transition_time=0
}
m.pages.selected_page=m.pages[0]
v.refresh
w=m.entities.select{|i|i.get_attribute('Wire','mm')}
raise unless w.size==51 && w.all?(&:manifold?)
out=w.to_h{|i| [i.name,i.get_attribute('Wire','mm')]}
File.write(File.join(__dir__,'mcp-lengths.json'),JSON.pretty_generate(out))
[m.save(path),m.path,m.pages.map(&:name),out.values.sum,m.entities.count].inspect
