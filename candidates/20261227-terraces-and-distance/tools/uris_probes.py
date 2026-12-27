"""Ray-check the exact Uris footprints in the exported Blender readbacks. Local units in metres."""
from pathlib import Path
import numpy as np,sys
from review import j,save
from rays import Mesh
from mesh_choice import mesh
K='Columbia/UrisHall'
def main(root,final,control,output):
    row=j(final/'index.json')[K]
    areas=j(final/'records'/(K+'.json'))['registration']
    p,t=mesh(control/'Columbia/UrisHall.npz')
    p[:,:2]-=[.943463552222,-14.3739642442916]
    ctl=Mesh(p,t)
    oldnew=[[Mesh.read(R/'cache'/K/(row['base']+s+'.fbx.npz')) for s in ['','_LOD1','_LOD2']] for R in (root,final)]
    def cast(m,points):
        n=np.zeros_like(points);n[:,2]=-1
        i,d,_=m.cast(points,n)
        assert np.all(i>=0)
        return points[:,2]-d
    def stats(v):
        return np.percentile(v,[0,50,95,100]).round(6).tolist()
    for rec in areas:
        a,b,x,y,z=rec['implemented_bounds_and_level_m']
        X,Y=np.meshgrid(np.arange(a+.05,x,.1),np.arange(b+.05,y,.1))
        q=np.c_[X.ravel(),Y.ravel(),np.full(X.size,48.)]
        ref=cast(ctl,q)
        assert abs(ref-z).max()<.00002
        rec.update(sample_count=len(q),sampling='0.10 m grid +0.05 m from minimum corner, source OBJ in stored axis frame. Values p0,50,95,100.',control=stats(ref))
        for name,frames in zip(['before','after'],oldnew):
            heights=np.array([cast(g,q) for g in frames])
            rec[name]=dict(z_m=[stats(h) for h in heights],absolute_difference_vs_obj_m=[stats(abs(h-ref)) for h in heights],
                intertier_peak_delta_m=round(float(np.ptp(heights,axis=0).max()),7))
            if name=='after':assert abs(heights-ref).max()<.00004
        print(len(q),rec['before']['z_m'][0][1],'->',rec['after']['z_m'][0][1],rec['after']['intertier_peak_delta_m'])
    save(output,areas)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
