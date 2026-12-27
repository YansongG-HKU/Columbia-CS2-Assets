"""Measure the 14-column front, raised square, paired slopes, grass borders,
end wings, rear parapet and rooftop plant from the middle model."""
from morningside_shell import *
from collections import defaultdict
from butler_detail import K,terrace
def build():
    m=defaultdict(list)
    def cell(role,x,X,y,Y,z,Z,base=True,top=True,inner=False):
        q=box(x,X,y,Y,z,Z,(base,top))
        if inner:q=q[q[:,:,1].min(1)<Y-.00005]
        m[role].append(q)
    ground=[[-40.30,-22.5],[-29.75,-22.5],[-29.75,-24.5],[29.75,-24.5],[29.75,-22.5],
            [40.3,-22.5],[40.3,27.3],[-40.3,27.3]]
    m['foot']+=[prism(ground,2,0.,.45)]
    cell('wall',-40.,40.,-22.20,27.,.45,26.20,False,False)
    cell('base',-29.75,29.75,-24.50,-22.20,.45,6.0,False,True,True)
    step=[[-40.,-14.2],[-29.75,-14.2],[-29.75,-22.5],[29.75,-22.5],
          [29.75,-14.2],[40.,-14.2],[40.,27.],[-40.,27.]]
    m['attic']+=[prism(step,2,26.2,29.3,(False,True))]
    # Join each side into one concave profile. Rotating the original
    # T-junction through a float FBX matrix produces a thin double strip.
    side=prism([(-22.2,.45),(27.,.45),(27.,29.3),(-14.2,29.3),(-14.2,26.2),(-22.2,26.2)],0,-40.,40.)
    def is_side(q):return (abs(q[:,:,0])>39.99).all(1)&(np.ptp(q[:,:,0],axis=1)<1.e-7)
    for role in ('wall','attic'):
        q=m[role][0];m[role][0]=q[~is_side(q)]
    m['wall']+=[side[is_side(side)]]
    cell('attic',-29.75,29.75,-22.5,-22.2,22.8,26.20,True,False,True)
    # Dark roofing within a U parapet. Return coping has a 40 cm wide flange.
    parapet=[[-40.05,-14.25],[-39.6,-14.25],[-39.6,26.6],[39.6,26.6],[39.6,-14.25],
        [40.05,-14.25],[40.05,27.05],[-40.05,27.05]]
    m['parapet']+=[prism(parapet,2,29.30,30.25,(False,True))]
    cell('parapet',-29.8,29.8,-22.85,-22.18,29.30,30.25,True,True)
    cell('penthouse',-18.2,18.2,-6.20,16.2,29.30,31.40,False,True)
    for x,X,y,Y,z in [(-14,-10,18.5,21.5,30.9),(7,13,19.5,22.5,30.7),(24.5,27.5,8.5,11.5,30.5),(-28.5,-25.5,6,10,30.5)]:
        cell('plant',x,X,y,Y,29.30,z,False,True)
    for s in (-1,1):
        def rg(x,X):return sorted([s*x,s*X])
        cell('pier',*rg(25.7,28.9),-24.5,-22.19,6.,19.6,False,False,True)
        cell('border',*rg(30.8,43.2),-27.2,-23.4,0.,.25)
        cell('turf',*rg(31.,43.),-27.,-23.6,.25,.30,False,False)
        cell('wing',*rg(29.57,40.8),-23.0,-14.01,25.88,26.25)
        cell('wing',*rg(29.75,40.0),-22.20,-21.85,26.239,27.,False,True)
    # Light coloured band and cornice on the colonnade.
    cell('band',-29.75,29.75,-24.60,-22.19,19.60,22.2,True,True,True)
    cell('band',-30.05,30.05,-25.6,-24.57,22.2,22.70)
    cell('cornice',-29.95,29.95,-23.5,-22.47,28.86,29.2)
    cell('cornice',-40.9,40.9,26.98,27.9,28.9,29.2)
    for s in (-1,1):
        cell('cornice',*sorted([s*39.99,s*40.9]),-14.4,26.98,28.9,29.2)
    for x in (np.arange(14)-6.5)*3.9:
        m['column'].append(link(band(5,5.995,.815,-23.35)+[x,0.,0.],band(5,19.605,.759,-23.35)+[x,0.,0.]))
    m['slope'].append(terrace())
    cell('door',-1.65,1.65,-24.80,-24.48,.50,4.80,False,False,True)
    cell('door',-2.05,2.05,-25.10,-24.48,4.8,5.455,True,True,True)
    return {k:np.concatenate(v)for k,v in m.items()}
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:3])
    record(root,K,out,build())
