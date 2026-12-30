import numpy as np, json,sys,os,csv,math,trimesh
from pathlib import Path
import manifold3d as md
from manifold3d import Manifold as M
here=Path(__file__).resolve().parent
os.chdir(here.parents[2])
sys.path.insert(0,str(Path.home()/'.agents/skills/3d-printing/scripts'))
from check_stl import inspect_stl
out=Path('hardware/stl/test5v')
report=Path('docs/test5v')
def box(x,y,z,a,b,c):return M.cube([a,b,c]).translate([x,y,z])
def pin(x,y,z,r,h):return M.cylinder(h,r,r,32).translate([x,y,z])
plate={};cad={};test={'source':'SysEx-5B2.skp','printed':False,'sliced':False,'cad':{},'files':[]}
for k,(v,f,vol) in json.loads((here/'readback.json').read_text()).items():
 m=M(md.Mesh(np.array(v,np.float32),np.array(f,np.uint32)))
 print(k,m.status(),round(m.volume()-vol,4))
 assert abs(m.volume()-vol)<.1 and len(m.decompose())==1
 cad[k]=m
 test['cad'][k]=m.volume()
A=cad['Tray'];B=cad['Lid']

def export(n,m,dim,rot=(0,0,0)):
 m=m.rotate(rot).simplify(.0001)
 m=m.translate(-np.array(m.bounding_box()[:3]))
 assert len(m.decompose())==1,(n,m.bounding_box(),len(m.decompose()))
 g=m.to_mesh();path=out/(n+'.stl')
 trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts,process=False).export(str(path))
 r=inspect_stl(path,dim,.01)
 print(n,r['measured_xyz_mm'],r['problems'])
 assert not r['problems'],n
 test['files'].append(r)
 x,y=[(10,65),(43,65),(76,65),(109,65),(10,32),(39,32),(60,32),(78,32),(99,15),(140,32)][len(plate)]
 plate[n]=[g.vert_properties[:,:3].tolist(),g.tri_verts.tolist(),[x,y,0]]
 test['files'][-1]['origin_mm']=[x,y,0]
# both snap features retained, cut away unrelated board seats
frame=(A^(box(14,-1,-1,23,10,40)+box(14,81,-1,23,10,40)+box(14,0,-1,23,90,3.2)))
frame+=box(14,7,0,23,76,2.2)
export('A0-frame',frame,(23,90,35.6))
lid=B^box(14,-1,0,23,92,40)
test['opening']={}
for j in range(3):
 gap=4-j
 # offset tongue only. Maintain front ledge and tab thickness
 def shift(v):return (v[0],v[1]-j*.1 if v[1]<7 and v[2]<35.59 else v[1],v[2])
 part=lid.warp(shift)
 for i in range(j+1):part-=box(13,40+4*i,35,3,2,4)
 export('A'+str(j+1)+'-lid-0'+str(gap),part,(23,90,20),(180,0,0))
 assert (part^frame).volume()<.0001
 def bend(v):
  return (v[0],v[1]+1.75*min(1,(35.6-v[2])/12.5) if v[1]<7 and v[2]<35.59 else v[1],v[2])
 release=part.warp(bend)
 hits=[]
 for angle in np.linspace(0,14,141):
  pose=release.translate([0,-90,-35.6]).rotate([-float(angle),0,0]).translate([0,90,35.6])
  if (pose^frame).volume()>.00001:hits.append(round(float(angle),1))
 for step in range(1,31):
  if (pose.translate([0,-step/10,0])^frame).volume()>.00001:hits.append('shift'+str(step))
 for step in range(1,81):
  if (pose.translate([0,-3,step/10])^frame).volume()>.00001:hits.append('lift'+str(step))
 test['opening'][str(gap)]=hits
 if j==0:
  for stroke in (0,.8,1.2,1.5,1.75):
   s=part.warp(lambda v:(v[0],v[1]+stroke*min(1,(35.6-v[2])/12.5) if v[1]<7 and v[2]<35.59 else v[1],v[2]))
   angles=[a/10 for a in range(141) if (s.translate([0,-90,-35.6]).rotate([-a/10,0,0]).translate([0,90,35.6])^frame).volume()>.00001]
   test['stroke_'+str(stroke)]=angles
   print('hits',stroke,len(angles),angles[:1])
 print('interference deg',hits[:2],hits[-2:])
export('B1-board-foot',A^box(43,2.5,-1,21,10,14),(21,10,11.7))
export('B2-esp-foot',A^box(73.4,10,-1,12,12,8),(12,12,5.8))
for n,h in [('B3-board',3.8),('B4-esp',3.2)]:
 export(n,box(0,0,0,10,10,h)-pin(5,5,-1,1.75,8),(10,10,h))
export('C1-DIN',cad['DIN-panel']^box(-1,7.9,2,6,34.2,36),(33.05,34.2,3.6),(0,-90,0))
export('C2-USB',(A^box(81,0,13.2,32,3,15))+box(81,0,13.2,32,9,1.4),(32,9,15))
(report/'Verification.json').write_text(json.dumps(test,indent=2))

(here/'plate.json').write_text(json.dumps(plate))

from zipfile import ZipFile,ZIP_DEFLATED
import xml.etree.ElementTree as ET
ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
model=ET.Element('model',unit='millimeter',xmlns=ns)
res=ET.SubElement(model,'resources');build=ET.SubElement(model,'build')
rect=[]
for i,(n,(vs,fs,(x,y,z))) in enumerate(plate.items(),1):
 o=ET.SubElement(res,'object',id=str(i),name=n,type='model')
 mesh=ET.SubElement(o,'mesh')
 verts=ET.SubElement(mesh,'vertices')
 for p in vs:ET.SubElement(verts,'vertex',**dict(zip('xyz',map(str,p))))
 tris=ET.SubElement(mesh,'triangles')
 for f in fs:ET.SubElement(tris,'triangle',**dict(zip(['v1','v2','v3'],map(str,f))))
 ET.SubElement(build,'item',objectid=str(i),transform=f'1 0 0 0 1 0 0 0 1 {x} {y} 0')
 w,d,h=np.max(vs,axis=0)
 assert x+w<=175 and y+d<=175 and min(x,y)>=5
 for a,b,u,v in rect:assert x>=u+5 or y>=v+5 or x+w+5<=a or y+d+5<=b
 rect.append((x,y,x+w,y+d))
path=out/'SysEx-5V-tests.3mf'
with ZipFile(path,'w',ZIP_DEFLATED) as z:
 z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
 z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
 z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))
with ZipFile(path) as z:
 assert not z.testzip()
 xml=ET.fromstring(z.read('3D/3dmodel.model'))
 assert len(xml[1])==10
 for i,obj in enumerate(xml[0]):
  v=np.array([[float(e.attrib[k]) for k in 'xyz'] for e in obj[0][0]])
  assert np.allclose(np.ptp(v,axis=0),test['files'][i]['expected_xyz_mm'])
with (report/'Critical dimensions.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['ID','X mm','Y mm','Z mm','mm3'])
 for r in test['files']:w.writerow([r['file'],*r['expected_xyz_mm'],round(r['checks']['signed_volume_mm3'],2)])

for i in [9,8,3,2]:
 model[0].remove(model[0][i]);model[1].remove(model[1][i])
with ZipFile(path) as a,ZipFile(out/'SysEx-5V-start.3mf','w',ZIP_DEFLATED) as z:
 for k in a.namelist():
  z.writestr(k,ET.tostring(model,encoding='utf-8',xml_declaration=True) if k.endswith('.model') else a.read(k))
for name in ['start','tests']:
 path=out/('SysEx-5V-'+name+'.3mf')
 with ZipFile(path) as f:
  x=ET.fromstring(f.read('3D/3dmodel.model'))
  assert len(x[1])==(6 if name=='start' else 10)
  assert [o.attrib['id'] for o in x[0]]==[o.attrib['objectid'] for o in x[1]]
  print(name,[o.attrib['name'] for o in x[0]])

