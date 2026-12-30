module SysExCase
 def render(dir)
  m=Sketchup.active_model
  raise unless m.title=='draft'
  folder=File.expand_path('../../previews/simple5',dir)
  v=m.active_view
  labels=[]
  shoot=lambda{|name,center,dirn,h,up=Z_AXIS|
   target=point(*center);eye=target.offset(Geom::Vector3d.new(dirn),520.mm)
   cam=Sketchup::Camera.new(eye,target,up,false);cam.aspect_ratio=1.5;cam.height=h.mm
   v.camera=cam;v.invalidate;v.refresh;v.refresh
   labels<<[name,v.write_image(filename:folder+'/'+name+'.png',width:2100,height:1400,antialias:true)]
  }
  show=lambda{|hide|m.entities.each{|i|i.hidden=hide.include?(i.layer.name)||hide.include?(i.name)}}
  m.start_operation('Before',true)
  begin
   m.entities.each{|i|i.hidden=i.name!='Tray'}
   shoot.call('before',[61,45,11],[-0.22,-0.65,1.35],130)
  ensure
   m.abort_operation
  end
  labels.inspect
 end
end
SysExCase.render(__dir__)
