module SysExCase
 def render(dir)
  m=Sketchup.active_model
  raise unless m.title=='SysEx-5B2'
  m.start_operation('Details',true)
  begin
  m.layers.each{|l|l.visible=true}
  folder=File.expand_path('../../previews/simple5',dir)
  v=m.active_view
  labels=[]
  shoot=lambda{|name,center,dirn,h,up=Z_AXIS|
   next unless ['base','posts','open'].include?(name)
   target=point(*center);eye=target.offset(Geom::Vector3d.new(dirn),520.mm)
   cam=Sketchup::Camera.new(eye,target,up,false);cam.aspect_ratio=1.5;cam.height=h.mm
   v.camera=cam;v.invalidate;v.refresh;v.refresh
   labels<<[name,v.write_image(filename:folder+'/'+name+'.png',width:2100,height:1400,antialias:false)]
  }
  show=lambda{|hide|m.entities.each{|i|i.hidden=hide.include?(i.layer.name)||hide.include?(i.name)}}
  m.entities.each{|i|i.hidden=!(i.name=='MIDI'||i.layer.name=='PCB wires'||i.name=='J3')}
  shoot.call('solder',[52.58,45,9],[0,0,-1],82,Y_AXIS)
  m.entities.each{|i|i.hidden=i.name!='Lid'}
  shoot.call('lid',[61,45,30],[-0.22,-0.6,-1],133)
  m.entities.each{|i|i.hidden=i.name!='Tray'}
  shoot.call('base',[61,45,11],[-0.22,-0.65,1.35],130)
  m.entities.each{|i|i.hidden=!(i.name=='Tray'||i.name.start_with?('Spacer')||i.name=='Anchor')}
  tray=m.entities.find{|i|i.name=='Tray'};mat=tray.material;tray.material='#CDD8DF'
  shoot.call('posts',[61,45,11],[-0.22,-0.65,1.35],130)
  tray.material=mat
  show.call([])
  shoot.call('connected',[48,34,19],[-0.63,-1,1.1],200)
  show.call(['Cable'])
  shoot.call('closed',[61,45,19],[-0.54,-1,1.1],143)
  shoot.call('ports',[61,45,19],[-0.66,-1,0.28],122)
  shoot.call('bottom',[61,45,18],[-0.4,-0.8,-1],151)
  show.call(['Cable','Lid','Cover'])
  shoot.call('open',[61,45,15],[-0.25,-0.45,1.2],143)
  shoot.call('top',[61,45,15],[0,0,1],105,Y_AXIS)
  show.call(['Cable','Lid','Cover','Tray'])
  shoot.call('wiring',[61,45,12],[0,-0.3,-1],119)
  show.call(['Cable','Lid','Cover'])
  labels.inspect
  ensure
   m.abort_operation
  end
 end
end
SysExCase.render(__dir__)
