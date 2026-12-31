import numpy as np, json,sys,os,csv,math,trimesh
from pathlib import Path
import manifold3d as md
from manifold3d import Manifold as M
here=Path(__file__).resolve().parent
os.chdir(here.parents[2])
sys.path.insert(0,str(Path.home()/'.agents/skills/3d-printing/scripts'))
from check_stl import inspect_stl
out=Path('hardware/stl/release6')
report=Path('docs/release6')
def box(x,y,z,a,b,c):return M.cube([a,b,c]).translate([x,y,z])
def pin(x,y,z,r,h):return M.cylinder(h,r,r,32).translate([x,y,z])
plate={};cad={};test={'source':'SysEx-SEX-R6.skp','printed':False,'sliced':False,'cad':{},'files':[]}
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

 x,y=positions[len(plate)]
 plate[n]=[g.vert_properties[:,:3].tolist(),g.tri_verts.tolist(),[x,y,0]]
 test['files'][-1]['origin_mm']=[x,y,0]
 test['files'][-1]['rotation']=rot
from zipfile import ZipFile,ZIP_DEFLATED
import xml.etree.ElementTree as ET
def pack(name):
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
 path=out/(name+'.3mf')
 with ZipFile(path,'w',ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))
 with ZipFile(path) as z:
  assert not z.testzip()
  xml=ET.fromstring(z.read('3D/3dmodel.model'))
  assert len(xml[1])==len(plate)
  for i,obj in enumerate(xml[0]):
   v=np.array([[float(e.attrib[k]) for k in 'xyz'] for e in obj[0][0]])
   assert np.allclose(np.ptp(v,axis=0),test['files'][i-len(plate)]['expected_xyz_mm'])
 plate.clear()
positions=[(29,45)]
export('Tray',A,(122,90,35.6))
pack('01-Tray')
positions=[(29,74),(10,18),(96,18),(96,37),(127,18),(150,18)]
export('Lid',B,(122,90,20),(180,0,0))
export('DIN-panel',cad['DIN-panel'],(80,33.05,3.6),(0,90,90))
for k in ['Hold-F','Hold-R']:export(k,cad[k],(19.4,9.6,3.8),(180,0,0))
for k in ['Clamp-L','Clamp-R']:export(k,cad[k],(11.58,35,9.2),(180,0,0))
pack('02-Lid-and-parts')
out=out/'fit';out.mkdir(exist_ok=True)
positions=[(45,55),(93,55)]
export('DIN-fit',cad['DIN-panel']^box(-1,7.9,2,6,34.2,36),(33.05,34.2,3.6),(0,90,0))
export('USB-fit',(A^box(81,0,10,32,3,20))+box(81,0,10,32,10,1.8),(32,10,20))
pack('00-Fit')
(report/'Verification.json').write_text(json.dumps(test,indent=2))
with (report/'Critical dimensions.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['ID','X mm','Y mm','Z mm','mm3'])
 for r in test['files']:w.writerow([r['file'],*r['expected_xyz_mm'],round(r['checks']['signed_volume_mm3'],2)])


