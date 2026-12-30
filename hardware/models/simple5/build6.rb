# encoding: UTF-8
require 'json'
module SysExCase
 extend self
 def point(*p);Geom::Point3d.new(p.map(&:mm));end
 def move(p);Geom::Transformation.translation(p.map(&:mm));end
 def rot(axis,a);Geom::Transformation.rotation(ORIGIN,axis,a.degrees);end
 def newgroup(parent,n,layer,col=nil)
  g=parent.add_group;g.name=n;g.layer=@m.layers.add(layer);g.material='#'+col if col;g
 end
 def tube(pts,r,g)
  pts=pts.map{|p|point(*p.map{|x|x*100})};r*=100;g.transformation=Geom::Transformation.scaling(ORIGIN,0.01)
  mesh=Geom::PolygonMesh.new
  u=nil;prev=nil
  pts.each_with_index{|p,i|
   t=pts[[i-1,0].max].vector_to(pts[[i+1,pts.size-1].min]).normalize
   u= u ? t.cross(u.cross(t)).normalize : t.axes[0]
   v=t.cross(u)
   ring=10.times.map{|j|a=j*Math::PI/5;mesh.add_point(p.offset(u,(r*Math.cos(a)).mm).offset(v,(r*Math.sin(a)).mm))}
   if prev
    10.times{|j|k=(j+1)%10;mesh.add_polygon(prev[j],prev[k],ring[k]);mesh.add_polygon(prev[j],ring[k],ring[j])}
   else
    mesh.add_polygon(ring.reverse)
   end
   prev=ring
  }
  mesh.add_polygon(prev)
  g.entities.fill_from_mesh(mesh,true,12)
 end
 def bolt(n)
  d=@m.definitions.add(n+' pilot fit')
  h=n.split('x').last.to_f
  e=d.entities
  f=e.add_face(e.add_circle(ORIGIN,Z_AXIS,2.7.mm,24))
  f.reverse! if f.normal.z<0;f.pushpull(2.mm)
  e.add_circle(ORIGIN,Z_AXIS,1.5.mm,20).first.faces.min_by(&:area).pushpull(h.mm)
  e.add_circle(point(0,0,2),Z_AXIS,1.32.mm,6).first.faces.min_by(&:area).pushpull(-1.mm)
  d
 end
 def run(dir)
  @m=Sketchup.active_model
  raise 'Not the work copy' unless @m.path.tr('\\','/')==dir+'/draft.skp'
  sc=JSON.parse(File.read(dir+'/assembly.json'))
  @m.start_operation('SysEx-SEX 5B.2',true)
  begin
   @m.pages.to_a.each{|pg|@m.pages.erase(pg)}
   @m.entities.clear!
   @m.definitions.purge_unused
   @m.layers.purge_unused
   e=@m.entities
   result={}
   sc['bodies'].each{|n,(pts,fs)|
    l=n.start_with?('USB') ? 'Cable' : (n.start_with?('Spacer') ? 'Standoffs' : n)
    g=newgroup(e,n,l,{'Standoffs'=>'282C32','Hardware'=>'353535','Tray'=>'364550','DIN-panel'=>'516575','Lid'=>'ABBBC1','Cable'=>'202A34'}[l]||'C07A3A')
    mesh=Geom::PolygonMesh.new(pts.length,fs.size)
    vs=pts.map{|p|mesh.add_point(Geom::Point3d.new(p.map{|x|x*100}))}
    fs.each{|f|mesh.add_polygon(f.map{|i|vs[i]})}
    g.entities.fill_from_mesh(mesh,true,0)
    g.entities.grep(Sketchup::Edge).each{|ed|
     a,b=ed.faces
     next unless a && b
     if a.normal.parallel?(b.normal)
      ed.hidden=true
     elsif a.normal.angle_between(b.normal)<0.32
      ed.soft=true;ed.smooth=true
     end
    }
    g.transformation=Geom::Transformation.scaling(ORIGIN,1.0/2540)
    result[n]=[g.manifold?,(g.volume*25.4**3).round,g.bounds.width.to_mm.round(2)]
   }
   ds={}
   sc['parts'].each{|id,n,p,rx,rz,l|
    d=ds[id]||=(id.start_with?('M3x') ? bolt(id) : @m.definitions.load(dir+'/../parts/'+id+'.skp'))
    if id=='MIDI-board'
      board=d.entities.grep(Sketchup::ComponentInstance).find{|i|i.name=='PCB'}.definition
      board.name='Perf D 13x24'
      board.entities.clear!
      pcb=board.entities.add_group;pcb.material='#13775C';es=pcb.entities
      es.add_face([[0,0],[35.16,0],[35.16,70],[0,70]].map{|x,y|point(x,y,-1.6)})
      hole=lambda{|x,y,r|es.add_circle(point(x,y,-1.6),Z_AXIS,r.mm,12).first.faces.min_by(&:area).erase!}
      24.times{|r|13.times{|k|hole.call(3.41+k*2.54,64.21-r*2.54,0.5)}}
      [2.8,67.0].each{|y|hole.call(4.7,y,1.53)}
      f=es.grep(Sketchup::Face).max_by(&:area);f.reverse! if f.normal.z<0;f.pushpull(1.6.mm)
      result['PCB']=[pcb.manifold?,pcb.bounds.width.to_mm,es.grep(Sketchup::Face).map{|q|q.loops.size}.max]
      d.name='MIDI D 13x24'
    end
    obj=e.add_instance(d,move(p)*rot(Z_AXIS,rz)*rot(X_AXIS,rx));obj.name=n;obj.layer=@m.layers.add(l)
    obj.material='#8D989F' if id.start_with?('M3x')
   }
   sc['routes'].each{|id,col,pts|
    local=id.start_with?('P','S');sub=newgroup(e,id,local ? 'PCB wires' : 'Harness',col)
    tube(pts,local ? 0.32 : 0.51,sub)
    sub.set_attribute('Wire','mm',pts.each_cons(2).sum{|a,b|point(*a).distance(point(*b)).to_mm})
   }
   @m.rendering_options['DrawSilhouettes']=false
   @m.rendering_options['ModelTransparency']=false
   @m.rendering_options['EdgeDisplayMode']=1
   @m.entities.each{|i|i.layer.visible=true}
   @m.active_view.camera=Sketchup::Camera.new(point(-70,-190,290),point(68,45,19),Z_AXIS,false)
   @m.active_view.zoom_extents
   @m.commit_operation
   result.inspect
  rescue Exception=>err
   @m.abort_operation
   [err.message,err.backtrace.first(4)].inspect
  end
 end
end
SysExCase.run(__dir__)
