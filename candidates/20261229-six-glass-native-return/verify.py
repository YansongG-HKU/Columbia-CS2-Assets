"""Native reimport of the standalone, complete packages. Inputs are read-only."""
from pathlib import Path as P
import subprocess,json,sys,shutil
if not __debug__:raise SystemExit('do not use optimized Python')
root=P(__file__).resolve().parent
if len(sys.argv)!=3:raise SystemExit('python verify.py COMPLETE_TREE NEW_WORK_DIRECTORY')
source,out=map(lambda s:P(s).resolve(),sys.argv[1:])
out.mkdir(parents=True)
read=lambda p:json.loads(p.read_text())
I=read(root/'index.json')
hill='Penn/HillCollegeHouse' in I
tools=root.parent/('20261227-penn-window-precision' if hill else '20261227-morningside-apse-and-sills')
sys.path.insert(0,str(tools))
import delta,pack,precision
target=source
def command(argv,log):
    with (out/log).open('xb') as f:subprocess.run(list(map(str,argv)),check=True,stdout=f,stderr=subprocess.STDOUT)
    return (out/log).read_text()
if hill:
    patch=root.parent/'20261227-hill-north-curb';prev=root.parent/'20261228-hill-complete-archive'
    target=out/'models'
    delta.apply(source,target,patch/'patches')
    pack.pack(source,prev/'reference.json',out/'source-zips',out/'source.json')
else:
    full=read(tools/'full.json')
    assert all(full[k]['final']==row['final']for k,row in I.items())
pack.pack(target,root/'index.json',out/'zips',out/'sizes.json')
assert read(out/'sizes.json')==read(root/'sizes.json')
log=command(['blender','-b','--factory-startup','--disable-autoexec','-t','1','--python-exit-code','1','--python',tools/'scan_blender.py','--',target,out/'cache',root/'index.json','.'],'blender.log')
assert not any(t in log.lower()for t in ('error','warning','traceback'))
actual={k:read(out/'cache'/k/'reopen.json')for k in I}
assert actual==read(root/'readback.json')
precision.main(root/'index.json',out/'cache',out/'precision.json')
assert read(out/'precision.json')==read(root/'precision.json')
if hill:
    command([sys.executable,patch/'check_return.py',out/'cache',out/'sizes.json'],'blender-check.log')
    for key,folder in [('source','source-zips'),('rebuilt','zips')]:
        command(['node',prev/'check_zip.mjs',key,out/folder/'Penn/HillCollegeHouse.zip'],key+'.log')
    command(['node',root.parent/'20261228-hill-verified-and-penn-sections/verify.mjs',source,target,'Penn/HillCollegeHouse'],'sections.log')
    report=command(['node',patch/'measure.mjs',source,target],'measurements.json')
    assert json.loads(report)==read(root/'measurements.json')
else:
    report=command(['node',root.parent/'20261228-six-glass-verification/verify.mjs',target],'glass.log')
    assert json.loads(report)['meshesRead']==12
print('Checked',len(I),'units,',sum(map(len,actual.values())),'native FBX returns. CS2 NOT_RUN.')
