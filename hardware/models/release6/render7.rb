module SysExCase
 def render(dir)
  m=Sketchup.active_model
  raise unless m.title=='draft'
  folder=File.expand_path('../../previews/release6',dir)
  v=m.active_view
  labels=[]
  shoot=lambda{|name,center,dirn,h,up=Z_AXIS|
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
  shoot.call('posts',[61,45,11],[-0.22,-0.65,1.35],130)
  m.entities.each{|i|i.hidden=i.name!='DIN-panel'}
  shoot.call('panel',[2,45,18],[-1,0,0],62)
  show.call([])
  shoot.call('connected',[48,34,19],[-0.63,-1,1.1],200)
  show.call(['Cable'])
  shoot.call('closed',[61,45,19],[-0.58,-1,1.25],135)
  shoot.call('ports',[61,45,19],[-0.66,-1,0.28],122)
  shoot.call('bottom',[61,45,18],[-0.4,-0.8,-1],151)
  show.call(['Cable','Lid','Cover'])
  shoot.call('open',[61,45,15],[-0.25,-0.45,1.2],143)
  shoot.call('top',[61,45,15],[0,0,1],105,Y_AXIS)
  show.call(['Cable','Lid','Cover','Tray'])
  shoot.call('wiring',[61,45,12],[0,-0.3,-1],119)
  show.call(['Cable','Lid','Cover'])
  m.start_operation('Temporary exploded view',true)
  begin
   show.call(['Cable','Harness','PCB wires'])
   m.entities.each{|i|
    offset=case i.name
    when 'Lid' then [0,0,96]
    when 'Anchor' then [0,0,-13]
    when /^Spacer-MF/ then [0,0,27]
    when /^Spacer/ then [0,0,14]
    when 'Bar' then [0,0,83]
    when 'Clamp-L','Clamp-R' then [0,0,68]
    when 'ESP' then [0,0,37]
    when 'MIDI' then [0,0,37]
    when 'PCB' then [0,0,64]
    when 'Hold-F','Hold-R' then [0,0,51]
    when 'J3' then [0,0,53]
    when 'J1 IN','J2 OUT','DIN-panel','DIN nut','DIN' then [-21,0,37]
    else [0,0,0] end
    i.transform!(move(offset))
   }
   shoot.call('exploded',[54,45,72],[-0.35,-1,0.54],224)
  ensure
   m.abort_operation
  end
  show.call(['Cable'])
  m.start_operation('Temporary section',true)
  begin
   plane=m.entities.add_section_plane(point(111,16,15),Y_AXIS)
   m.entities.active_section_plane=plane
   m.rendering_options['DisplaySectionPlanes']=false
   m.rendering_options['DisplaySectionCuts']=true
   shoot.call('section',[97,16,19],[0,-1,0],49)
  ensure
   m.abort_operation
  end
  show.call(['Cable'])
  [['snap',29,4,26,32],['hook',22,86,32,22],['short',47,6,9,23],['long',79.4,16,14,34],['din',1,13.7,17,18]].each{|name,x,y,z,h|
   m.start_operation('Detail',true)
   begin
    plane=m.entities.add_section_plane(point(x,y,z),name=='din' ? Y_AXIS : X_AXIS)
    m.entities.active_section_plane=plane
    m.rendering_options['DisplaySectionPlanes']=false
    m.rendering_options['DisplaySectionCuts']=true
    shoot.call(name,[x,y,z],name=='din' ? [0,-1,0] : [-1,0,0],h)
   ensure
    m.abort_operation
   end
  }
  show.call(['Cable'])
  v.camera=Sketchup::Camera.new(point(-70,-190,290),point(68,45,19),Z_AXIS,false)
  v.zoom_extents
  labels.inspect
 end
end
SysExCase.render(__dir__)
