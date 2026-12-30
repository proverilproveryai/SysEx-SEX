module SysExCase
 def render(dir)
  m=Sketchup.active_model
  raise unless m.title=='draft'
  folder=File.expand_path('../../previews/stage3',dir)
  v=m.active_view
  labels=[]
  shoot=lambda{|name,center,dirn,h,up=Z_AXIS|
   target=point(*center);eye=target.offset(Geom::Vector3d.new(dirn),520.mm)
   cam=Sketchup::Camera.new(eye,target,up,false);cam.aspect_ratio=1.5;cam.height=h.mm
   v.camera=cam;v.invalidate;v.refresh;v.refresh
   labels<<[name,v.write_image(filename:folder+'/'+name+'.png',width:2100,height:1400,antialias:true)]
  }
  show=lambda{|hide|m.entities.each{|i|i.hidden=hide.include?(i.layer.name)||hide.include?(i.name)}}
  show.call([])
  shoot.call('connected',[48,34,19],[-0.63,-1,1.1],200)
  show.call(['Cable'])
  shoot.call('closed',[68,45,19],[-0.54,-1,1.1],143)
  shoot.call('ports',[68,45,19],[-0.66,-1,0.28],122)
  shoot.call('bottom',[68,45,18],[-0.4,-0.8,-1],151)
  show.call(['Cable','Lid','Cover'])
  shoot.call('open',[68,45,15],[-0.25,-0.45,1.2],143)
  shoot.call('top',[68,45,15],[0,0,1],105,Y_AXIS)
  show.call(['Cable','Lid','Cover','Tray'])
  shoot.call('wiring',[68,45,12],[0,-0.3,-1],119)
  show.call(['Cable','Lid','Cover'])
  m.start_operation('Temporary exploded view',true)
  begin
   show.call(['Cable','Harness','PCB wires'])
   m.entities.each{|i|
    offset=case i.name
    when 'Lid' then [0,0,96]
    when 'Cover' then [0,0,111]
    when 'Bar' then [0,0,83]
    when 'Clamp-L','Clamp-R' then [0,0,68]
    when 'ESP' then [0,0,37]
    when 'MIDI' then [0,0,37]
    when 'PCB' then [0,0,52]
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
   shoot.call('section',[111,16,19],[0,-1,0],49)
  ensure
   m.abort_operation
  end
  show.call(['Cable'])
  v.camera=Sketchup::Camera.new(point(-70,-190,290),point(68,45,19),Z_AXIS,false)
  v.zoom_extents
  labels.inspect
 end
end
SysExCase.render(__dir__)
