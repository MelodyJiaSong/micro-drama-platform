"""正式镜头和场图均固定物理摄影机。"""
from lumina import *
from backlot import film
def takes(site):
    for j,unit in film().items():
        if unit['instance']!=site:continue
        meta=unit['camera']
        o=camera('72 · 拍摄机位/'+unit['scene'],meta['name'],meta['eye'],meta['target'],meta['lensMm'])
        o['用途']=unit['focus'];o['移动']=unit['camTravel']
        o['焦点距离']=unit['focusMetres']
        if j in (2,3,6,7,10,12,15,19):
            o.data.dof.use_dof=True
            o.data.dof.aperture_fstop={2:18,3:5.6,6:9,7:8,10:4.8,12:5.6,15:5.6,19:6.3}[j]
            o.data.dof.focus_distance=unit['focusMetres']
            o.data.dof.aperture_blades=9
        if j in [2,4,6]:o['曝光']={2:.37,4:1.411,6:.833}[j]
        if j in [10,12]:o['曝光']=.42
    for o in bpy.data.objects:
        if o.type=='CAMERA':
            if '曝光'not in o:o['曝光']=.885 if site=='hill'else exposure(o.name)
            o['机位归属']=site

