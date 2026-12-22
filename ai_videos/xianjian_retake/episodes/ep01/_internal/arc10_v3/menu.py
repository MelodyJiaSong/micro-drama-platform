from build import *
from zipfile import ZipFile,ZIP_STORED
def menu():
    nav=read(navfile)
    m=read(musicfile)
    for path in [navfile,musicfile]:
        backup=w/('before_'+path.name)
        if not backup.exists():shutil.copyfile(path,backup)
    prev=nav['scenePreviews']
    single={int(x['id'][1:]):x for x in prev if re.fullmatch(r's\d+',x['id'])}
    assert set(single)==set(range(1,48))
    new=[x for x in prev if x['id']=='s1-s47']
    for n in range(1,11):
        a,b=ranges[n]
        new.append(dict(id=f's{a}-s{b}',path=board(n).as_posix(),part=f'ep{n:02}',title=title(n),audio=True))
        for j in range(a,min(47,b)+1):
            new.append(dict(single[j],part=f'ep{n:02}'))
            if j==1:new.extend(x for x in prev if x['id']=='s1-s1')
    nav['scenePreviews']=new+[x for x in prev if not x.get('part') and x['id']!='s1-s47']
    for x in nav['sceneCuts']+nav['sourceReels']:
        if x['path'].endswith('_arc_v2') and not x['title'].startswith('旧版'):
            x['title']='旧版 v2 · '+x['title']
            if 'collection' in x:x['collection']='旧版 v2 · 实机剧情剪辑'
    paths=[]
    for key in ['scenePreviews','sceneCuts','sourceReels']:
        assert len(nav[key])==len(set(x['id'] for x in nav[key]))
        paths.extend(x['path'] for x in nav[key])
    assert len(set(paths))==len(paths)
    for r in m['scenes']:
        if 'scene'in r:r['episode']=f"ep{num(int(r['scene'][1:])):02}"
    navfile.write_text(json.dumps(nav,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
    save(musicfile,m)
def update(n):
    manifest=board(n)/'audio_preview.json'
    data=read(manifest)
    data['downloads']=[]
    if n==1:
        refs=[r for i in data['items'] for j in i['referencePacks'] for r in j['images']]
        for r in refs:
            if not Path(r['path']).exists():
                former=r['path']
                other=next(z for z in refs if z['name']==r['name'] and z['path'].split('/groups')[0]==former.split('/groups')[0] and Path(z['path']).exists())
                r.update(path=other['path'],mtime=other['mtime'],role='同场同名资产 · 审看替代')
        data['notes'][0]['items']+=[] if len(data['notes'][0]['items'])>1 else ['S4 楼上客房、S6 白瓷桂花壶原上传图路径已失效，参考栏用同场同名资产替代。']
    if n>=4:
        packfile=f'ep{n:02}_boards.zip'
        data['downloads'].append(dict(label='下载新增分镜与资产',file=packfile))
        with ZipFile(board(n)/packfile,'w',ZIP_STORED) as z:
            seen=set()
            lines=['镜号,名称,入点秒,出点秒,分镜文件,字幕']
            for i in data['items']:
                f=Path(i['image'])
                if f.stem not in lookup:continue
                gid=int(i['chapter'][1:])
                tag=f"G{gid:03}_{i['shot']}"
                dest='boards/'+tag+'.png'
                z.write(f,dest)
                lines.append(f"{tag},{i['title']},{i['t']:.3f},{i['end']:.3f},{dest},{i['subtitle']}")
                for r in i['referencePacks'][0]['images']:
                    if r['role']=='场景设计':r['role']='场景与人物站位'
                if gid==85:
                    i['detail']=i['note']={'k859':'柜台上只留下那块白巾。'}.get(f.stem,i['detail'])
                if gid==114 and f.stem=='d1138':i['title']=i['shot']+' · 胜负已分'
                if gid==111 and f.stem=='d1106':i['detail']=i['note']='一个家丁挥拳助威，旁边的人却捂住了嘴。'
                for q in i.get('referencePacks',[]):
                    for r in q['images']:
                        asset=Path(r['path'])
                        if asset in seen:continue
                        seen.add(asset)
                        if asset.parent.name=='arc_v3_assets':z.write(asset,'assets/'+asset.name)
                        if scout in asset.parents:z.write(asset,'PAL98/'+asset.parent.name+'_'+asset.name)
            z.writestr('shots.csv',('\n'.join(lines)+'\n').encode('utf-8-sig'))
    save(manifest,data)
    f=w/f'ep{n:02}.json'
    save(f,dict(read(f),manifest=sha(manifest)))
if __name__=='__main__':
    for n in range(1,11):update(n)
    menu()
