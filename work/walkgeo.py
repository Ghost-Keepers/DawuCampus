from pathlib import Path
import sys
sys.path.insert(0,'deps')
exec(Path('qa4.py').read_text('utf-8-sig').split('tri=0')[0])
def geos():
 for m in doc['meshes']:
  for pr in m['primitives']:
   yield m['name'],pr['material'],array(pr['attributes']['POSITION'])[array(pr['indices']).reshape(-1,3)]
if __name__=='__main__':
 for i,m in enumerate(doc['materials']):print(i,m['name'])
 for m in doc['meshes']:
  a=np.vstack([array(p['attributes']['POSITION']) for p in m['primitives']]);print(m['name'],np.round(a.min(0),1),np.round(a.max(0),1),[p['material'] for p in m['primitives']])
 for n,i,p in geos():
  if not n.split()[0] in ('01','01.1','01.2','02','02.1','03.1','13','14','06.4','12.1','12.2','12.3','14.9'):continue
  q=p[(np.ptp(p[:,:,1],1)<.01)&(p[:,0,1]<2)]
  s=np.linalg.norm(np.cross(q[:,0]-q[:,1],q[:,2]-q[:,1]),axis=1)*.5
  h=np.round(q[:,0,1],2);print(n.split()[0],i,sorted([(int(s[h==y].sum()),float(round(float(y),2))) for y in np.unique(h) if s[h==y].sum()>8],reverse=True)[:5])
