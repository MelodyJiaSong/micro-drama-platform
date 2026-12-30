"""公共场地空间登记。外部依赖仅为随实例交付的相对路径基础工程。"""
from __future__ import annotations

from collections import Counter
from hashlib import file_digest, sha256
import json
from math import isfinite
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
KINDS = {'district':'街区', 'courtyard':'庭院', 'building':'建筑', 'gate':'门楼',
         'block':'街坊', 'floor':'楼层', 'room':'房间', 'passage':'通道',
         'bridge':'桥梁', 'garden':'园地', 'landscape':'地域', 'equipment':'设施'}
SLUG = re.compile('[a-z][a-z0-9-]*')
SCHEMA = 'environment-spaces/v1'


def sha(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(path, value):
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp=path.with_suffix('.next')
    tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
    tmp.replace(path)


def require(value, message):
    if not value:
        raise ValueError(message)


def path_to(nodes, leaf):
    path=[]
    while leaf:
        require(leaf not in path and leaf in nodes,f'无效空间上级或继承环 {leaf} {path}')
        path.append(leaf)
        leaf=nodes[leaf]['parent']
    return path[::-1]


def inheritance(variants, key):
    steps=[]
    while key!='normal':
        require(key not in steps and key in variants,f'状态继承无效 {key} {steps}')
        steps.append(key)
        key=variants[key]['inherits']
    return steps[::-1]


def entries(plan):
    site,instance=plan['site'],plan['instance']
    return {site:dict(title=plan['title'],kind='场地',parent=None),
            instance:dict(title=plan['base'],kind='实例',parent=site,collections=plan['collections']),
            **plan['nodes']}


def validate_plan(plan, layout, audit):
    site=layout['id']
    spec=layout['structure']
    instance=spec['instance']
    require(re.fullmatch(r'ENV[0-9]{3,}',site) and re.fullmatch(site+r'-[A-Z][A-Z0-9]*',instance),site)
    require((site,instance,spec['building'],layout['state'])==
            (plan['site'],plan['instance'],plan['title'],plan['base']),f'{site} 场地与实例不一致')
    require(bool(plan['nodes']) and layout['units']=='m',site)
    nodes=entries(plan)
    cameras=[]; collections=[]; survey=[]; labels=set()
    for key,n in nodes.items():
        parent=n['parent']
        if key not in (site,instance):
            require(SLUG.fullmatch(key) and n['kind'] in KINDS,key)
            require(path_to(nodes,key)[:2]==[site,instance],f'{key} 必须属于唯一实例')
        require(n['title'] and (parent,n['title']) not in labels,f'同级名称冲突 {key}')
        labels.add((parent,n['title']))
        cameras.extend(n.get('cameras',[]))
        collections.extend(n.get('collections',[]))
        if n.get('survey'):survey.append(n['survey'])
    for label,actual,base in [('机位',cameras,[c['id'] for c in layout['cameras']]),
                              ('集合',collections,audit['collections']),
                              ('勘景区',survey,[r['key'] for r in spec['rooms']])]:
        require(len(actual)==len(set(actual)) and Counter(actual)==Counter(base),f'{site} {label} 分配缺失或重复')
    variants=plan['variants']
    for ident,state in variants.items():
        root=state['at']
        require(ident!='normal' and SLUG.fullmatch(ident) and state['title'] and state['description'],ident)
        require(bool(state['changes']) and root in nodes and state['proofs'],f'{ident} 缺少变化或机位')
        require(set(state['proofs'])<=set(cameras) and len(state['proofs'])==len(set(state['proofs'])),ident)
        levels=path_to(nodes,root)
        for ancestor in inheritance(variants,ident):
            require(variants[ancestor]['at'] in levels,f'{ident} 不可继承无关建筑的状态')
        for target,detail in state['changes'].items():
            require(detail and root in path_to(nodes,target),f'{ident} 改动越界 {target}')
    return nodes


def paths(site, base=ROOT/'background'):
    require(re.fullmatch(r'ENV[0-9]{3,}',site),site)
    folder=base/site
    layout=read(folder/'_internal/layout.json')
    audit=read(folder/'_internal/geometry_check.json')
    instance=layout['structure']['instance']
    require(re.fullmatch(site+r'-[A-Z][A-Z0-9]*',instance),instance)
    directory=folder/'instances'/instance
    plan=read(directory/'_internal/space_plan.json')
    validate_plan(plan,layout,audit)
    return folder,directory,plan,layout,audit


def assembly_digest(directory):
    worker=Path(__file__).resolve()
    files=[worker,worker.parent/'scout'/'assemble.py']
    if read(directory/'_internal/space_plan.json')['variants']:
        files.append(worker.parent/'scout'/'changes.py')
    return sha256(''.join(sha(p) for p in files).encode()).hexdigest()


def registered_nodes(plan, measured):
    registry={}
    model=entries(plan)
    for key,n in model.items():
        point=measured[key]
        bounds=point['bounds']
        side=[round(bounds[i+3]-v,4) for i,v in enumerate(bounds[:3])]
        center=[round((bounds[i+3]+v)/2,4) for i,v in enumerate(bounds[:3])]
        placement={'origin':center,'size':side,'yaw':0}
        states={'normal':{'title':'正常','inherits':None}}
        for state,row in plan['variants'].items():
            if row['at'] in path_to(model,key):
                states[state]={'title':row['title'],'inherits':row['inherits'],'from':row['at']}
        registry[key]={'title':n['title'],'parent':n['parent'],'kind':KINDS.get(n['kind'],n['kind']),
                       'site':plan['site'],'area':n.get('survey'),'placement':placement,
                       'states':states,'collections':[point['collection']],'objects':point['objects'],
                       'ownObjects':point['direct'],'cameras':n.get('cameras',[])}
        if 'note' in n:registry[key]['note']=n['note']
    return registry


def validate_registration(data,plan,layout,audit):
    base=validate_plan(plan,layout,audit)
    nodes=data['nodes']
    require(data['schemaVersion']==SCHEMA and data['units']=='m' and set(nodes)==set(base),'层级漂移')
    require(data['site']==plan['site'] and data['instance']==plan['instance'],'实例不符')
    require(data['passages']==layout['structure']['links'] and data['variants']==plan['variants'],'邻接或状态不符')
    require(data['base']==audit['blend_sha256'] and data['layout']==audit['layout_sha256'],'工程指纹失效')
    collections=set()
    for key,n in nodes.items():
        expected=base[key]
        p=n['placement']
        require(len(p['origin'])==3 and len(p['size'])==3 and all(isfinite(v) for v in p['origin']+p['size'])
                and all(v>0 for v in p['size']) and p['yaw']==0,f'{key} 包围盒无效')
        require(n['parent']==expected['parent'] and n['title']==expected['title']
                and n['kind']==KINDS.get(expected['kind'],expected['kind'])
                and n['site']==plan['site'] and n['area']==expected.get('survey')
                and n['cameras']==expected.get('cameras',[]) and n.get('note')==expected.get('note'),f'{key} 归属错误')
        require(n['objects']>0 and n['ownObjects']>=0 and n['objects']==n['ownObjects']+
                sum(c['objects'] for c in nodes.values() if c['parent']==key),f'{key} 物件重复或丢失')
        require(len(n['collections'])==1 and n['collections'][0] not in collections,'集合重复登记')
        collections.add(n['collections'][0])
        lineage=path_to(nodes,key)
        states={'normal':{'title':'正常','inherits':None}}
        for state,row in plan['variants'].items():
            if row['at'] in lineage:
                states[state]={'title':row['title'],'inherits':row['inherits'],'from':row['at']}
        require(n['states']==states,f'{key} 缺少状态')
        if n['parent']:
            outer=nodes[n['parent']]['placement']
            for j in range(3):
                require(abs(outer['origin'][j]-p['origin'][j])+p['size'][j]/2<=outer['size'][j]/2+.001,
                        f'{key} 越出父级集合')
    require(nodes[plan['site']]['objects']==audit['objects'],'基础工程物件数不一致')
    return data


if __name__=='__main__':
    count=total=states=0
    for f in sorted((ROOT/'background').glob('*/instances/*/_internal/space_plan.json')):
        folder,directory,plan,layout,audit=paths(f.parents[3].name)
        require(f.parent.parent==directory,'额外实例未登记')
        count+=1
        total+=len(plan['nodes'])
        states+=len(plan['variants'])
    print('sites',count,'spaces',total,'variants',states)
