"""只登记本区环境。分镜镜号与文本、人物、调度、声音及其他地点逐字段保持原状。"""
from district import *
from backlot import film,photo
from PIL import Image
BIND=load(BASE/'binding.json')
SS=EPI/'_internal/scene_shots'
KSET=tuple('ep05_s'+str(n)for n in range(1,9))
TAKES=film()
assert list(BIND['scenes'])==list(KSET) and len(TAKES)==20
SHOTS={x['shot']:x for x in TAKES.values()}
OLDPLATES={q+'_plate'for q in SHOTS}
LOOK={
1:('湿土在碎石和草根之间露出薄光。','山路回望镇侧，远灯隔着树缝。道路边不另立村门。','林缘引出山路，镇灯只留在远处。','三更低照度，草木偏冷，暖灯比重很小。'),
2:('阔叶细脉，主露珠下缘透亮。','微距画外接同一段山路，不见建筑。','主露珠落在一片草叶上，焦外叶色较暗。','冷色月光扫过湿叶边缘，露珠亮于背景。'),
3:('虚焦青叶和湿树皮，露光比前一镜疏。','回望偏低的谷地，雾和草木遮住镇端。','不另放建筑近景，远灯虚化。','与回望村口同向，蓝灰夜色。'),
4:('山岩冷灰，枝叶逆光边缘与天空分离。','低视点仰看树冠与山壁间的空隙。','枝条和山岩构成取景框。','月光穿冠，暗处仍可见岩层。'),
5:('老根贴路肩，湿泥反光断续。','侧向看谷，坡顶不作台阶或栏杆。','老树在路侧，下层草带沿山脊延长。','斜向冷光，石粒上有细小高光。'),
6:('粗根、碎砾、湿叶和压实泥土。','低视点回到岔口树脚，视野不及远山。','树根之间留小块泥面。','树下暗，交错的根纹可辨。'),
7:('湿岩、带斑点的叶子与紫花花冠。','靠近山路西侧岩壁，视野以石面为界。','岩隙中只留本处的紫花植株。','叶缘和水珠反亮，保持冷夜。'),
8:('短草接碎土，路肩可辨红花穗。','山路横过取景框，谷地留在远处。','红花穗处在草带中，未移至路心。','天边微明，岚气偏青，尚无直射日光。'),
9:('苔瓦、潮湿石台和低彩老木。','敞门两边各三格窗，单层屋面。','门前留草坪，门里可辨小炉暗影。','破晓侧光，门内低于门外亮度。'),
10:('柱脚石面粗，深木透出纵纹。','敞门在画左，近柱与窗下裙板相接。','门口是低石台，室内暗处保留旧器。','晨光浅擦门柱，殿内偏赭。'),
11:('草叶、山雾和松皮分出远近。','从门口朝南看山谷，庙门位于相机后方。','两棵松树隔开，草坪和山道在近处接合。','朝阳在左，远山保留层次。'),
12:('窗下素木旧痕和纵向木纤维。','右柱贴近镜头，向左是室内。','以门框和裙板为近景。','檐下保留阴影，窗边有暖斑。'),
13:('木柱、砖地和铜炉具有三种反光。','左侧敞门，与门柱近景在同一侧。','小炉在门内，案在更深处。','晨光斜入，室内赭黄较暗。'),
14:('瓦头、椽底与额枋有不同的磨损。','斜仰看前檐与门楣，檐线向右上抬升。','瓦下露木，天际线与檐口分开。','晨天清亮，檐底保持深色。'),
15:('松皮及其后方的山岚逐渐失焦。','长焦取坡缘，反向不见正立面。','以局部松干和山影作背景。','晨光在左后方，远峰偏冷。'),
16:('泥路、草地和近松过渡自然。','视点移到门外，朝坪南山谷。','一株松干在近处，草带前可见道路。','晨雾尚在，草面暖于远峰。'),
17:('门柱石脚、木纹和室内旧砖。','从前坪看向正殿，敞门与室内中线相接。','炉在门内，侧方仍有通道。','门外亮，殿内由窗光照亮。'),
18:('灰瓦和旧木板低彩度，石台带潮色。','回到庙前正面，门在中间，六格棂窗分列两侧。','门内保留铜炉，门前空场。','朝阳掠过窗格，门洞留暗。'),
19:('两侧山石表面粗糙，草根过渡到沙土。','外坪东口看下山路，岩间见远雾，不贴余杭河埠。','石块夹住山道，没有近处民居。','晨光勾勒岩顶，谷色偏冷。'),
20:('石肩阴面和路面沙砾反差分明。','东向再看同一缺口，山口不设桥或门楼。','两岩之间的通路接十里坡，远山间仍有云气。','侧光与上一机位相容，路面保留岩影。')}
def samefile(path,entry):
    if path.is_file():ensure_eq(load(path),entry,relative(path))
    else:dump(path,entry)
def only(before,after,fields,label):
    other=lambda q:{k:v for k,v in q.items()if k not in fields}
    ensure_eq(other(before),other(after),label)
class Bind(District):
    def __init__(self,wanted=()):
        super().__init__(wanted)
        self.book=self.tx.read(CAT)
        self.index=self.tx.read(SS/'series.json')
        self.scenes=self.book.new['scenes']
        self.drafts={};self.proof={}
    def shot(self,d,shot):
        n=d['n'];key=d['shot'];k=d['instance'];env=self.homes[k]
        assert k in BOTH and key==shot['productionKey']==d['scene']+'_'+shot['id']
        f,rec=photo(d)
        folder=ROOT/'backgrounds'/key
        project=env['blender'];lay=env['layout'];source=env['views'][ANG[d['source']]]
        assert source['sha256']==sha(REPO/self.ac[source['id']]['path'])
        optical=load(stage(k)/(k+'_lenses.json'))
        assert optical['project']==project['sha256']and optical['cameras'][key]['camera']==d['camera']and not optical['issues']
        proj=stage(k)/'projection'/(key+'.png')
        proof=load(proj.parent/(k+'_done.json'))[key]
        assert load(proj.parent/(k+'.json'))['source']==project['sha256']
        assert proof==dict(file=relative(proj),sha256=sha(proj))
        def part(tag,title,kind,path,sources,slot=None,status='source',**kwargs):
            return self.record(key+'_'+tag,f'{TITLES[k]} · {key} {d["focus"]} · '+title,'view_'+key,kind,path,sources,
                    slot=slot,category='背景',shot=key.removeprefix('ep05_'),status=status,**kwargs)
        plate=part('plate','写实空镜', 'image', f, [source], 'plate',status='current' if k in self.ready else 'source',photo=record_photo(rec,k,d['source']))
        projection=part('projection','勘景对照', 'image',proj,[project,lay],'alternate')
        check=dict(shot=key,instance=k,camera=d['camera'],master=env['master'],blender=project,projection=projection,
                    provider='codex_imagegen',requestId=rec['requestId'],outputSha256=rec['sha256'],
                    review='写实与空间已复核',reviewer='Codex · 十里坡及山神庙环境背景制作自检')
        sa.PlateReceipt.model_validate(check)
        samefile(folder/'receipt.json',check)
        generation=part('record','空镜来源与机位','plan',folder/'receipt.json',[plate,projection,env['master'],project])
        review=dict(zip(['材质','建筑','陈设','光线'],LOOK[n],strict=True))
        selection=dict(home=k,plate=plate,master=env['master'],method='写实生成',source=source,review=review)
        sa.EnvironmentUse.model_validate(selection)
        prev=shot['environment']
        assert not prev.get('production') and not prev.get('recordedRoute')
        if prev['plate']['id']==key+'_plate':
            assert prev['plate']==assetlink(self.ac[key+'_plate'])and prev['plate'] in shot['references']
            shot['references']=[plate if x==prev['plate'] else x for x in shot['references']]
        else:
            ensure_eq(prev,selection,key+' 已关联场景')
        assert plate in shot['references']
        shot['environment']=selection
        checks=[plate,source,projection,generation,project,lay]
        self.proof[key]=dict(scene=d['scene'],id=shot['id'],instance=k,space=NODES[k],area=k,focus=d['focus'],
                    camera=d['camera'],source=d['source'],review=review,files={
                        x['id']:dict(path=self.ac[x['id']]['path'],sha256=x['sha256']) for x in checks})
    def series(self,key):
        sc=self.scenes[key];rows=self.index.new['scenes']
        row,=[x for x in rows if x['part']+'_'+x['id']==key]
        path=SS/sc['sheet']
        assert path==SS/'local'/(key+'.json')
        d=self.tx.read(path);self.drafts[key]=d
        assert digest(d.raw)==sc['sha256'] and d.init['revision']==row['revision']==sa.sheet_revision(d.init)
        if sc['shots'][0]['environment']['plate']['id'] in OLDPLATES:
            ensure_eq(sc,BIND['scenes'][key],key)
            ensure_eq(row,BIND['index'][key]['index'],key+' 索引')
        refs=sa.board_references(d.new)
        assert set(refs)=={shot['id']for shot in sc['shots']}
        sites={SHOTS[shot['productionKey']]['instance'] for shot in sc['shots']}
        assert len(sites)==1 and not sc['cuts']
        k=next(iter(sites))
        sc['stage']=dict(instance=k,blender=self.projects[k])
        current=self.homes[k]['master']
        for shot,board in zip(sc['shots'],d.new['variants'][0]['shots'],strict=True):
            assert shot['id']==board['id']
            info=SHOTS[shot['productionKey']]
            assert info['scene']==key
            self.shot(info,shot)
            refs[shot['id']].update(path=self.ac[current['id']]['path'],name=TITLES[k])
        d.new['variants'][0]['backgrounds']=sa.board_backgrounds(refs)
        d.new['revision']=row['revision']=sa.sheet_revision(d.new)
        sc['sha256']=digest(d.finish())
        only(d.init,d.new,{'variants','revision'},key+' 分镜外层')
        before=d.init['variants'][0];after=d.new['variants'][0]
        only(before,after,{'backgrounds','shots'},key+' 版')
        for x,y in zip(before['shots'],after['shots'],strict=True):
            only(x,y,{'references'},key+' 镜')
            for u,v in zip(x['references'],y['references'],strict=True):
                if u['role']=='空间参考':only(u,v,{'name','path'},key+' 参考')
                else:ensure_eq(u,v,key+' 非空间参考')
        original=self.book.init['scenes'][key]
        only(original,sc,{'stage','shots','sha256'},key+' 场')
        for x,y in zip(original['shots'],sc['shots'],strict=True):
            only(x,y,{'references','environment'},key+' 选包')
            for u,v in zip(x['references'],y['references'],strict=True):
                if u!=x['environment']['plate']:ensure_eq(u,v,key+' 非环境引用')
    def retire(self):
        previous=set()
        for row in self.current.init['assets']:
            if row['subject']in TITLES and row['id'].startswith(('hd114_','space03_','cine685_')):
                previous.add(row['id'])
        for q in self.r['assets']:
            if q['id']not in previous and q['status']in ('current','source'):
                assert all(z['id']not in previous for z in q['sources']),q['id']
        for key,sc in self.scenes.items():
            if key not in KSET:
                assert not any(r['id']in previous|OLDPLATES for a in sc['shots'] for r in a['references'])
        for uid in previous|OLDPLATES:
            a=self.ac[uid]
            assert a['category']=='背景'
            state='source' if uid in OLDPLATES else 'retired'
            if a['status']!=state:
                self.old[uid]=a['status'];a['status']=state
        for x,y in zip(self.current.init['assets'],self.r['assets']):
            if x['id']in previous|OLDPLATES:only(x,y,{'status'},x['id'])
            elif x['id']not in self.ours:ensure_eq(x,y,x['id'])
    def compose(self,prior='initial'):
        super().prepare(prior)
        for key in KSET:self.series(key)
        assert list(self.proof)==list(SHOTS)
        verify_unchanged(self.book.init['scenes'],self.scenes,set(KSET))
        for x,y in zip(self.index.init['scenes'],self.index.new['scenes'],strict=True):
            only(x,y,{'revision'}if x['part']+'_'+x['id']in KSET else set(),'分集索引')
        self.retire()
        self.validate_fields()
        self.catalog=sa.EpisodeAssets.model_validate(self.book.new)
        self.verify()
        self.validate_takes()
    def validate_takes(self):
        used=set()
        for key in KSET:
            sc=self.catalog.scenes[key]
            for shot in sc.shots:
                sel=shot.environment;k=sel.home;env=self.reg.environments[k]
                assert sa.shot_space(self.reg,sc,shot)==NODES[k]
                assert not self.tree.gaps(NODES[k],SITES[k])
                def resolve(link):
                    a=self.table[link.id]
                    assert a.status in ('current','source')and (a.sha256,a.version)==(link.sha256,link.version)
                    return a
                asset=resolve(sel.plate);tag=shot.productionKey;ck=SHOTS[tag]
                rec=resolve(ar.Link.model_validate(assetlink(self.ac[PFX+tag+'_record'])))
                receipt=sa.PlateReceipt.model_validate_json((REPO/rec.path).read_bytes())
                assert (receipt.instance,receipt.shot,receipt.camera.model_dump(),receipt.master,receipt.blender)==(k,tag,ck['camera'],env.master,env.blender)
                assert asset.sources==[sel.source]and sel.source in env.views.values()and asset.photo.instance==k and sel.plate in shot.references
                geo=resolve(receipt.projection)
                assert geo.sources==[env.blender,env.layout]and asset.kind==geo.kind=='image'and asset.slot=='plate'
                assert receipt.outputSha256==asset.sha256 and receipt.requestId==asset.photo.requestId and receipt.provider==asset.photo.provider
                assert asset.sha256 not in used|{geo.sha256,*[v.sha256 for v in env.views.values()]}
                used.add(asset.sha256)
                with Image.open(REPO/asset.path)as img:
                    assert img.width>=1280 and img.height>=720 and img.size==(asset.photo.width,asset.photo.height)
                    img.verify()
                self.proof[tag]['backgroundChecked']=True
                # 如实保留全片工具的结论。它要求整份调度包，不将空景凭证冒充完整制作包。
                self.proof[tag]['productionGate']=sa.production_issues(REPO,sc,shot,env,self.table,resolve)
        assert len(used)==20
        print('逐场/逐镜',len(self.drafts),len(self.proof),'仅环境',len(used),flush=True)
if __name__=='__main__':
    r=Bind();r.compose()
    dump(ROOT/'registration/takes_dry.json',r.proof)
    h=r.tx.save(AUDIT/('pre_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'.json'))
    print('待写文件',len([q for q in h['files']if q['changed']]),len(r.old),'未落正式登记')
