"""Numerical control of the four portico capitals and the door return."""
from section_targets import *
K='Columbia/EarlHall'
def control(root):
    results=[]
    for l in range(3):
        m=fbx(root,K,l)[1]
        p=grid(np.r_[-4.2,-1.4,1.4,4.2],np.linspace(-.306,.306,31),np.linspace(11.622,11.678,17))
        p[:,0]+=p[:,1];p[:,1]=-17.21
        i,y=cast(m,p,1,1)
        c=(i>=0)&(y< -16.19)&(y> -17.)
        p=grid(np.linspace(-1.145,1.145,101),[-15.39],np.linspace(1.612,2.59,49))
        g,d=cast(m,p,1,1)
        z=dict(column_rays=int(len(c)),hits_at_capital=int(c.sum()),unfilled=int((~c).sum()),
          lower_door_rays=len(p),stone_course_first_y_minus_14_9=int(((g>=0)&(abs(d+14.9)<.00006)).sum()))
        print(l,z)
        results.append(z)
    return results
if __name__=='__main__':
    d=dict(prior=control(Path(sys.argv[1])),candidate=control(Path(sys.argv[2])))
    for l,row in enumerate(d['candidate']):
        assert not row['unfilled'] and not row['stone_course_first_y_minus_14_9']
    save(Path(sys.argv[3]),d)
