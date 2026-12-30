"""逐条读主版与原场映射。只对同组项目保存修改前快照，不复制别组资产。"""
from play import *
from collections import Counter
import csv
E=D/'episodes/ep01'
S=E/'_internal/scene_shots'
kinds=('hill','temple')
sites=['hill','temple','shrine_hall']
def scan(label):
    folder=W/'evidence'/label
    folder.mkdir(parents=True,exist_ok=True)
    reg=read(D/'_internal/asset_registry.json')
    assets={x['id']:x for x in reg['assets']}
    spaces=read(D/'_internal/environment_spaces.json')
    surveys=read(D/'_internal/environment_surveys.json')
    home=read(D/'2_世界观人设/_internal/continuity.json')
    cards={x['id']:x for x in home['groups'] if x['id']=='hillroad'}
    report={};belongs=set()
    for site in kinds:
        for instance,building in reg['buildings'].items():
            if building['site']!=site:continue
            belongs.update(building['cameras'])
            report[instance]=dict(building=building,spaces={k:n for k,n in spaces['nodes'].items() if n['site']==site},surveys={k:v for k,v in surveys.items() if k.startswith(instance+'/')},homes={k:reg['environments'][k] for k in building['cameras']})
    write(folder/'prior.json',dict(report=report,cards=cards))
    allrows=[];matches=[];note=[];scope={};revisions={};raw=[]
    pattern=re.compile(r'十里坡|山神庙|破庙|一杯酒的约定|庙前|问路的异乡人|御剑乘风来|授剑|草坡|山腰草|龙涎草|hillroad|\bhill\b|\btemple\b')
    for episode in sorted((D/'episodes').glob('ep*')):
        doc=read(episode/'_internal/scene_assets.json')
        series=read(episode/'_internal/scene_shots/series.json')
        aliases={(s['part'],s['id']):s for s in series['scenes']}
        for key,scene in doc['scenes'].items():
            sheet=episode/'_internal/scene_shots'/scene['sheet']
            detail=read(sheet)
            byid={r['id']:r for r in detail.get('variants',[detail])[0]['shots']}
            alias=aliases.get((scene['part'],detail['id']),{'sourceScene':detail['id']})
            instance=scene['stage']['instance']
            for shot in scene['shots']:
                sid=shot['id']
                if sid in scene.get('cuts',{}):instance=scene['cuts'][sid]['instance']
                use=shot.get('environment')or{}
                card=use.get('home','')
                row=byid[sid]
                text=' / '.join([scene['title'],shot['title'],row.get('detail')or'',row.get('subtitle')or''])
                mine=card in belongs or instance in report or any(r.get('home') in belongs for r in (use.get('recordedRoute')or{}).get('cues',[]))
                cue=pattern.findall(text)
                data=[episode.name,key,alias.get('sourceScene',''),sid,scene['title'],row['title'],instance,card,shot['actionType'],use.get('method',''),len(row.get('used',[])),len(row.get('other',[])),len(row.get('clips',[])),','.join(sorted(set(cue))),'本组' if mine else '界外']
                allrows.append(data)
                if mine:
                    scope[key]=scene;revisions[key]=dict(scene=sha(sheet),index=alias)
                    links=shot['references'];bad=[]
                    for z in links+[use.get('master'),use.get('source'),use.get('plate')]:
                        if z:
                            item=assets.get(z['id'])
                            if not item or any(item.get(k)!=v for k,v in z.items()) or not (ROOT/item['path']).is_file() or sha(ROOT/item['path'])!=z['sha256']:
                                bad.append(z['id'])
                    source=assets.get((use.get('source')or{}).get('id',''),{}).get('path','')
                    matches.append(data+[row.get('detail'),row.get('subtitle'),source,' '.join(bad),','.join(x['id'] for x in links),sha(sheet)==scene['sha256']])
                    raw.append(dict(key=key+'_'+sid,selected=shot,row=row,alias=alias))
                elif cue:note.append([key,sid,card,text[:165]])
    write(folder/'binding.json',dict(scenes=scope,index=revisions))
    write(folder/'units.json',raw)
    write(folder/'out_of_scope.json',note)
    cols=['存储目录','主场','源场','镜','场名','镜名','实例','机位卡','动作','方法','采用','其他','剪入','命中','归属']
    for name,rows,extra in [('all',allrows,[]),('owned',matches,['画面','台词','背景来源','失效','引用','分镜有效'])]:
        with (folder/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow(cols+extra);w.writerows(rows)
    sources=[]
    for record in read(GAME/'index.json')['scenes']:
        ep=GAME/record['id']/'r01/evidence.json'
        if not ep.exists():continue
        maps=read(ep).get('take',{}).get('maps',[])
        if {7,8,12,267,269,270}&set(maps) or pattern.search(record.get('place','')+record['title']):
            sources.append(dict(**record,maps=maps,evidence=sha(ep)))
    write(folder/'game_sources.json',sources)
    idx={}
    for name in ('story','filming','prompts'):
        src=E/(name+'.json')
        if not src.exists():continue
        d=read(src)['content']
        for k,r in enumerate(d.get('scenes',[d])):
            ms=pattern.findall(str(r))
            if ms:idx.setdefault(name,[]).append([k,r.get('key',r.get('id','')),sorted(set(ms))])
    write(folder/'upstream.json',idx)
    print('全部',len(set(x[1]for x in allrows)),len(allrows),'本组',len(scope),len(matches),'全组分布',Counter(r[7]for r in matches),'无关提及',len(note),'游戏线索',[(r['id'],r['maps']) for r in sources], '上游',idx)
    print('其他卡',[(x[0],x[1],x[2])for x in note][:12],'来源问题',[(r[1],r[3],r[-3],r[-1])for r in matches if r[-3]or not r[-1]])
if __name__=='__main__':scan(sys.argv[1])
