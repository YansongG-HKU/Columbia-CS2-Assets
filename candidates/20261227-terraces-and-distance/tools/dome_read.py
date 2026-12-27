"""Compare reimported crowns with the archived 2017 fit, not raw or independent validation returns."""
from pathlib import Path
import numpy as np,sys
from rays import Mesh
from review import j,save
K='Columbia/LowMemorialLibrary'
def evaluate(ref,actual,docs,out):
    fit=j(docs/'20261121-low-library-lidar-crown/fit.json')
    q=np.array(fit['profile_r_z'])
    r=np.r_[3.6,np.arange(4.,11.51,.25)]
    a=(np.arange(144)+.137)*np.pi/72.
    xy=np.dstack((r[:,None]*np.cos(a),r[:,None]*np.sin(a)+9)).reshape(-1,2)
    target=np.repeat(np.interp(r,q[:,0],q[:,1])-45,len(a))
    p=np.c_[xy,np.full(len(xy),49.)]
    d=np.zeros_like(p);d[:,2]=-1.
    stem=j(ref/'index.json')[K]['base']
    result=dict(region_radius_m=[3.6,11.5],sample_count=len(p),angles=144,datum_note='NAVD88 minus 45, crown only. Not absolute grade.',local_profile='20261121-low-library-lidar-crown/fit.json',versions={})
    def stats(x):return np.percentile(abs(x),[50,90,95,100]).round(5).tolist()
    for label,c in [('reference',ref),('candidate',actual)]:
        rec=[];all_z=[]
        for suffix in ['','_LOD1','_LOD2']:
            f=c/'cache'/K/(stem+suffix+'.fbx.npz')
            body=Mesh.read(f)
            ids,dist,_=body.cast(p,d)
            assert (ids>=0).all()
            z=49.-dist
            all_z.append(z)
            rec.append(dict(absolute_m_p50_p90_p95_max=stats(z-target),
                median_by_radius=np.c_[r,np.median(z.reshape(-1,len(a)),1)].round(5).tolist()))
        result['versions'][label]=dict(levels=rec,intertier_abs_m=[stats(all_z[i+1]-all_z[i]) for i in range(2)])
        print(label,[i['absolute_m_p50_p90_p95_max'] for i in rec],result['versions'][label]['intertier_abs_m'])
    save(out,result)
if __name__=='__main__':evaluate(*map(Path,sys.argv[1:]))
