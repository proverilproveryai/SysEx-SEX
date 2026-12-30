# encoding: UTF-8
module SexStudy2
 def preview(dir,key)
  m=Sketchup.active_model
  raise unless %w[working SysEx-Layouts].include?(m.title) && m.entities.map(&:name).sort==%w[A B C]
  v=m.active_view;g=m.entities.find{|i|i.name==key}
  m.entities.each{|i|i.hidden=i!=g}
  folder=File.expand_path('../../previews/stage2',dir)
  offsets={'open'=>[0.24,-0.52,1.0],'closed'=>[-0.7,1,0.65],'bottom'=>[0.15,-0.4,-1],'front'=>[0.65,-1,0.58]}
  offsets.each{|id,delta|
   m.layers['Lid'].visible=%w[closed front].include?(id)
   %w[Base Clips Cable].each{|l|m.layers[l].visible=id!='bottom'}
   m.rendering_options['EdgeDisplayMode']=id=='bottom' ? 0 : 1
   b=Geom::BoundingBox.new
   g.entities.each{|i|b.add(i.bounds) if i.layer.visible?}
   target=g.transformation*b.center
   eye=target.offset(Geom::Vector3d.new(delta),500.mm)
   cam=Sketchup::Camera.new(eye,target,id=='bottom' ? Y_AXIS : Z_AXIS,false)
   cam.aspect_ratio=1.33333333
   pts=8.times.map{|i|g.transformation*b.corner(i)-target}
   cam.height=2.12*[pts.map{|p|p.dot(cam.yaxis).abs}.max,pts.map{|p|p.dot(cam.xaxis).abs}.max*0.75].max
   v.camera=cam;v.refresh
   raise id unless v.write_image(filename:folder+'/'+key+'-'+id+'.png',width:1600,height:1200,antialias:true)
  }
  m.entities.each{|i|i.hidden=false}
  m.layers['Lid'].visible=false
  v.camera=Sketchup::Camera.new(point(320,-180,470),point(252,53,14),Y_AXIS,false)
  v.zoom_extents
  'OK'
 end
end
SexStudy2.preview(__dir__,$variant)
