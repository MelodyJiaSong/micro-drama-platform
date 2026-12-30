"""Verify the single linked Blender assembly for each selected instance before publishing it."""
from __future__ import annotations

from PIL import Image
from spaces import assembly_digest, read, require, sha, validate_registration


def register(folder,item,audit,web,deliver):
    layout=item['layout']
    ident=layout['structure']['instance']
    directory=folder/'instances'/ident
    inner=directory/'_internal'
    plan=read(inner/'space_plan.json')
    stamp=read(inner/'assembly_check.json')
    master=directory/(ident+'.blend')
    registration=directory/(ident+'_spaces.json')
    graph=validate_registration(read(registration),plan,layout,audit)
    require(stamp['worker']==assembly_digest(directory) and stamp['plan']==sha(inner/'space_plan.json') and
            stamp['model']==audit['blend_sha256'] and stamp['scenes']==graph['scenes'] and
            stamp['linked']==audit['objects'] and stamp['layout']==audit['layout_sha256'] and
            stamp['assembly']==graph['assembly']==sha(master) and stamp['spaces']==sha(registration),
            ident+' 需要重开校验')
    item['assembly']={'file':master.name,'bytes':master.stat().st_size,'sha256':stamp['assembly']}
    index=web/(item['id']+'_spaces.json')
    item['spaceIndex']={'file':index.name,'bytes':registration.stat().st_size,'sha256':deliver(registration,index)}
    item['spaces']=graph
    state_images=[]
    if graph['variants']:
        evidence=read(inner/'state_check.json')
        bind=evidence['binding']
        require(bind['assembly']==graph['assembly'] and bind['base']==graph['base'] and
                bind['worker']==sha(folder.parents[1]/'_internal'/'scout'/'state_proofs.py') and
                bind['width']==1920 and bind['samples']>=24,ident+' 状态图与总装不符')
        for key,row in graph['variants'].items():
            paths=evidence['paths'][key]
            require(len(paths)==1+len(layout['structure']['branches']) and
                    all(p['samples']>0 and p['width']>=.56 and p['height']>=1.85 for p in paths),
                    ident+' 状态通行校核缺项')
            for camera in row['proofs']:
                rec=evidence['proofs'][key+'-'+camera]
                require(rec['state']==key and rec['camera']==camera and rec['levels'][2]-rec['levels'][0]>.095,key)
                name=f"{item['id']}_state_{key}_{camera}.jpg"
                photo=directory/'states'/name
                require(rec['file']==name and rec['sha256']==sha(photo) and rec['bytes']==photo.stat().st_size,name)
                with Image.open(photo) as source:
                    require(source.size==(1920,1080) and source.format=='JPEG',name)
                    source.verify()
                state_images.append(dict(file=name,state=key,camera=camera,bytes=rec['bytes'],
                                         sha256=deliver(photo,web/name)))
        require(len(state_images)==len(evidence['proofs'])==len({v['sha256'] for v in state_images}),
                ident+' 状态图重复或缺少登记')
    item['stateImages']=state_images
