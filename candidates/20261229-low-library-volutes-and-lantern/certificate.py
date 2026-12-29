"""Probe the deliveries on disk. Re-evaluate quantization and silhouette exceptions."""
from pathlib import Path as P
import sys
if not __debug__:raise SystemExit('assertions required')
root,tools=[P(x).resolve()for x in sys.argv[1:3]]
pkg=P(__file__).resolve().parent
sys.path[:0]=list(map(str,[root/'generation/native',pkg/'recipe',pkg,tools,tools/'tools']))
from low_survey import run,j,savej
r=run(root/'before',root/'after')
for l,item in enumerate(r['after']):
    assert abs(item['base_m2']-8320.)<.001
    for k in ('common','column_deck','landing','crown'):
        c=item[k]
        assert not(c['miss']or c['off_target']or c['wrong_orientation']),(l,k,c)
    for k in ('grass','panes'):
        w=item[k]
        assert not any(w[a]for a in ('no_wall','more_than_25mm','too_close','back','frame_under_7mm','cooriented_forward')),(l,k,w)
        assert w['points']==(104400 if k=='panes'else 4104)
        assert not any(w['edges'][s]for s in ('return_edges','interior','deep'))
    for v in item['exact_visibility']:assert not v['exact_back_hits']
    for v in item['faces'].values():
        assert not v['same'] and not v['disconnected']
        assert not any(v['topology'][a]for a in ('wrong_pair','repeated_triangles','collapsed_edges')),v
for h,limit in [('lower',75.02),('upper',83.25)]:
    a,b=[r[x+'_stair'][h]for x in ('before','after')]
    assert a['medium_z_m']==b['medium_z_m'] and b['near_mid']['max_abs_mm']<.1
    assert b['tread_only']['max_abs_mm']<limit<a['tread_only']['max_abs_mm']
    assert b['mid_far']['mean_abs_mm']<a['mid_far']['mean_abs_mm']
    if h=='upper':assert b['column_base_samples']==220 and b['base_only']['max_abs_mm']<180.1
for e in r['envelope']:
    for name in ('high_return_m2','footprint_change_m2','abs_height_integral_m3'):assert e['after'][name]<e['before'][name]
dest=pkg/'contact.json'
if dest.exists():assert j(dest)==r
else:savej(root/'contact.json',r)
