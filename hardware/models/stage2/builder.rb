# encoding: UTF-8
require 'json'
module SexStudy2
 extend self
 def point(*p);Geom::Point3d.new(p.map(&:mm));end
 def move(p);Geom::Transformation.translation(p.map(&:mm));end
 def rot(axis,a);Geom::Transformation.rotation(ORIGIN,axis,a.degrees);end
 def newgroup(parent,n,layer,col=nil)
  g=parent.add_group;g.name=n;g.layer=@m.layers.add(layer);g.material='#'+col if col;g
 end
 def tube(pts,r,g)
  pts=pts.map{|p|point(*p)}
  mesh=Geom::PolygonMesh.new
  u=nil;prev=nil
  pts.each_with_index{|p,i|
   t=pts[[i-1,0].max].vector_to(pts[[i+1,pts.size-1].min]).normalize
   u= u ? t.cross(u.cross(t)).normalize : t.axes[0]
   v=t.cross(u)
   ring=8.times.map{|j|a=j*Math::PI/4;mesh.add_point(p.offset(u,(r*Math.cos(a)).mm).offset(v,(r*Math.sin(a)).mm))}
   if prev
    8.times{|j|k=(j+1)%8;mesh.add_polygon(prev[j],prev[k],ring[k]);mesh.add_polygon(prev[j],ring[k],ring[j])}
   else
    mesh.add_polygon(ring.reverse)
   end
   prev=ring
  }
  mesh.add_polygon(prev)
  g.entities.fill_from_mesh(mesh,true,12)
 end
 def panel(e,side,centres,cz,w,d,h)
  g=newgroup(e,'DIN panel','Base','394651')
  es=g.entities;l=side ? d-2.2 : w;start=side ? 2.2 : 0
  es.add_face([[start,2.2],[l,2.2],[l,h-2.2],[start,h-2.2]].map{|x,y|point(x,y,0)})
  centres.each{|x| [[0,9.6],[-13,1.7],[13,1.7]].each{|off,r|
   es.add_circle(point(x+off,cz,0),Z_AXIS,r.mm,32).first.faces.min_by(&:area).erase!
  }}
  f=es.grep(Sketchup::Face).max_by(&:area);f.reverse! if f.normal.z<0;f.pushpull(2.2.mm)
  g.transformation=(side ? rot(Z_AXIS,90) : move([0,d,0]))*rot(X_AXIS,90)
 end
 def run(dir)
  @m=Sketchup.active_model
  raise 'Use working.skp' unless %w[working SysEx-Layouts].include?(@m.title) && File.dirname(@m.path.tr('\\','/'))==dir && (@m.entities.length==0 || @m.entities.map(&:name).sort==%w[A B C])
  data=JSON.parse(File.read(dir+'/scene.json',encoding:'UTF-8'))
  ds={};@m.start_operation('Stage 2 layouts',true)
  begin
   @m.entities.clear!
   data.each_with_index{|(k,sc),i|
    g=newgroup(@m.entities,k,'Variant '+k);g.transformation=move([i*190,0,0]);e=g.entities
    sc['parts'].each{|id,n,p,rx,rz,l|
     d=ds[id]||= @m.definitions.load(dir+'/../parts/'+id+'.skp')
     obj=e.add_instance(d,move(p)*rot(Z_AXIS,rz)*rot(X_AXIS,rx));obj.name=n;obj.layer=@m.layers.add(l)
    }
    sc['boxes'].each{|n,p,(w,d,h),l,col|
     sub=newgroup(e,n,l,col);es=sub.entities
     f=es.add_face([point(0,0,0),point(w,0,0),point(w,d,0),point(0,d,0)])
     f.reverse! if f.normal.z<0;f.pushpull(h.mm);sub.transformation=move(p)
    }
    sc['panels'].each{|args|panel(e,*args)}
    sc['routes'].each{|id,col,pts|
     local=id.start_with?('P','S');sub=newgroup(e,id,local ? 'PCB wires' : 'Harness',col)
     tube(pts,local ? 0.32 : 0.51,sub)
     sub.set_attribute('Wire','mm',pts.each_cons(2).sum{|a,b|point(*a).distance(point(*b)).to_mm})
    }
   }
   @m.rendering_options['DrawSilhouettes']=false
   @m.rendering_options['ModelTransparency']=false
   @m.rendering_options['EdgeDisplayMode']=1
   @m.layers['Lid'].visible=false
   @m.active_view.camera=Sketchup::Camera.new(point(320,-180,470),point(252,53,14),Y_AXIS,false)
   @m.active_view.zoom_extents
   @m.commit_operation
   @m.entities.map{|g|[g.name,g.entities.count,g.entities.sum{|i|i.get_attribute('Wire','mm',0)}.round(2)]}.inspect
  rescue Exception=>err
   @m.abort_operation
   [err.message,err.backtrace.first(4)].inspect
  end
 end
end
SexStudy2.run(__dir__)
