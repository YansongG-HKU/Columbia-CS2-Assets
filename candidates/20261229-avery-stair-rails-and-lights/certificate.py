"""Check the Blender exports and the physical assemblies after replay and regeneration."""
from pathlib import Path as P
import sys
if not __debug__:raise SystemExit('assertions required')
root,tools=[P(x).resolve()for x in sys.argv[1:3]]
pkg=P(__file__).resolve().parent
sys.path[:0]=list(map(str,[root/'generation/native',pkg/'recipe',pkg,tools,tools/'tools']))
from avery_fit import verify,j,savej
result=verify(root/'before',root/'after')
if (pkg/'contact.json').exists():assert j(pkg/'contact.json')==result
else:savej(root/'contact.json',result)
# Directory names segregate the per-asset records, including 0.json and 1.json.
from hashlib import sha256
import json
known=j(pkg/'operation-digests.json')
records={}
for f in (root/'generation').glob('*/records/**/*.json'):
    rel=f.relative_to(root/'generation').as_posix().replace('/records/','/')
    ref=pkg/'operations'/rel
    assert j(f)==j(ref),rel
    records[rel]=sha256(ref.read_bytes()).hexdigest()
assert records==known
# Repeat the 108-view raster at the identical pixel centres in double precision.
from seat_report import check_sides,readmesh
from avery_fit import K
repeat=check_sides(readmesh(root/'after',K,2),480,18,(.5,6,18,36,60,84))
assert repeat['raw']==j(pkg/'addendum.json')[K]['after']['back_pixels']
assert not repeat['backs']
print('Same-pixel recheck',repeat)
