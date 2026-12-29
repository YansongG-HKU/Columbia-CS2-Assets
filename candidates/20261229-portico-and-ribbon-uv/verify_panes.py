"""Compare prior and current windows. Requires a complete replay.py and audit.py run."""
from pathlib import Path as P
import sys,hashlib,json
if not __debug__:raise SystemExit('need assertions')
root,tools=[P(x).resolve()for x in sys.argv[1:3]]
pkg=P(__file__).resolve().parent
sys.path[:0]=list(map(str,[root/'analysis-native',pkg/'recipe',pkg,tools,tools/'tools']))
from window_panorama import verify
from geo import *
from components import topology
before=root/'before';after=root/'after'
out={}
for k in j(pkg/'index.json'):
    r=verify(before,after,k,672,14)
    for n,row in enumerate(r['layers']):
        fb=readmesh(after,k,n,'_Win')
        z=topology(fb.p,fb.t)
        assert not z['wrong_pair'] and not z['collapsed_edges']and not z['repeated_triangles'],(k,n,z)
        row['topology']=z
    out[k]=r
file=pkg/'panes.json'
if file.is_file():assert j(file)==out
else:savej(root/'panes.json',out)
