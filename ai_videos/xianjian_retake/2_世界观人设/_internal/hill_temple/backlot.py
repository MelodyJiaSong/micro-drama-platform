"""限定范围为本组的无人背景、实景地貌和空间机位。"""
from spatial import *
from edition import *
import hashlib
ART=DRAMA/'2_世界观人设/background/_internal/hill_temple'
VIEWS={'hill':dict(front='front01',side='side02',reverse='reverse01',wide='wide01',plan='plan01'),
       'temple':dict(front='front01',side='side01',reverse='reverse02',wide='wide01',plan='plan02'),
       'shrine_hall':dict(front='front04',side='side03',reverse='reverse02',wide='wide03',plan='plan06')}
if REV in ('m10','m11'):
    VIEWS['shrine_hall']=dict(front='front05',side='side05',reverse='reverse03',wide='wide05',plan='plan08')
if REV=='m11':
    VIEWS['shrine_hall']=dict(front='front08',side='side07',reverse='reverse04',wide='wide07',plan='plan10')
    VIEWS['temple']=dict(front='front04',side='side04',reverse='reverse03',wide='wide04',plan='plan04')
BEST={1:'d',2:'b',3:'c',4:'b',6:'c',7:'b',8:'c',9:'c',10:'b',11:'b',13:'c',14:'d',15:'b',16:'b',17:'b',18:'b',19:'b',20:'c'}
def film():
    return {d['n']:d for d in load(HERE/'camera_survey.json').values()}
def photo(d):
    name='plates/'+d['shot']+BEST.get(d['n'],'a')
    file=HERE/'photo'/name/'receipt.json';r=load(file)
    asset=ART/(name+'.png')
    first=d['instance']+'/'+VIEWS[d['instance']][d['source']]
    assert load(file.with_name('camera.json'))==d['camera']
    assert r['refs']==[first]and hashlib.sha256(asset.read_bytes()).hexdigest()==r['sha256']and REPO/r['path']==asset
    return asset,r
