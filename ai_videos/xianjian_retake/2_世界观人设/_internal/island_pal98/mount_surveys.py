"""对接资产库已有勘景栏。仅更新本组机位，保留旧版本归档，按登记工程与图像哈希逐项比对。"""
from gallery_index import root,dest,read,digest,check,L
from survey_fields import commit
import hashlib,sys,json
from pathlib import Path
from collections import Counter
import bundles
labelmap={
'arrays_hero6':'第6尊守阵像',
'arrays_hero5':'第5尊守阵像',
'arrays_hero4':'第4尊守阵像',
'arrays_hero3':'第3尊守阵像',
'arrays_hero2':'第2尊守阵像',
'arrays_hero1':'第1尊守阵像',
'course_grace':'造像近景','course_arrival':'读字落点','course_letters':'石额阴文','course_root':'小桩与老根','course_bark':'大桩树皮','course_fork':'林径分岔',
'course_pair':'桥南双像','course_pier':'桥基','course_step':'桥面踏步','course_portal':'门扇与进深','course_gate_copper':'宫门东立像','course_gate_west':'宫门西立像','forecourt_high':'前庭高位',
'shrine_whole':'宫殿全局','shrine_open':'入殿视野','course_cloth':'红毯与墙脚','course_hall':'殿内横向','course_relic':'石座木匣','course_relic_side':'木匣侧面','course_bronze':'铜炉','course_claw':'炉足','course_shrine':'神龛','course_hand':'手势细部','course_pill':'丹室近景',
'course_pool':'石池','course_pool_step':'池阶','course_vow':'内室近景','vow_through':'通行净空','vow_lamp':'灯具','cut_medicine':'药具','cut_outward':'由内向外','cut_enter':'进门视野','wedding_linen':'帐褥','wedding_candle':'烛台',
'course_tomb':'碑心原刻','mounds_plan':'墓群鸟瞰','arrays_all':'湖阵全局','arrays_cross':'踏板与叶路','arrays_cut':'洞天出口','arrays_east':'东侧石台','arrays_west':'西侧台面','arrays_inscription':'洞天题刻','arrays_up':'升桩长路','arrays_face':'守阵像面部','arrays_feet':'像脚与方石','arrays_ferry':'赭叶边缘','arrays_trigger':'踏板接缝',
'fallen_top':'倒地俯看','fallen_north':'倒地反向'}
def label(key):
    if key in labelmap:return labelmap[key]
    prefix={'+':'站位','-':'卧姿','~':'倒地'}.get(key[0],'细部')
    name=key.lstrip('+-~')
    direction={'front':'正向','reverse':'反向','wide':'广角','side':'侧向','plan':'俯视'}
    return prefix+' · '+labelmap.get(name,direction.get(name.split('_')[-1],name))
def publish(limited,apply):
    library=L.drama/L.ar.CATALOG
    owner=read(library)
    registry=L.drama/'_internal/environment_surveys.json'
    old=digest(registry);before=read(registry);after=dict(before)
    cover=digest(dest)
    details=read(dest)
    scope=set(limited)or{q['id']for q in details['groups']}
    touched={};counts=Counter()
    def ref(v,title,project):
        return dict(label=title,**{k:a for k,a in check(v,project).items()if k in ('path','sha256')})
    for g in details['groups']:
        name=g['id']
        if name not in scope:continue
        project=g['sha']
        live=owner['buildings'][name]
        assert live['blender']['sha256']==project==digest(root/g['version']/(name+'.blend'))
        assert set(live['cameras'])=={c['id']for c in g['cameras']}
        for c in g['cameras']:
            key=name+'/'+c['id']
            area=owner['environments'][c['id']]['area']
            gname,ch,p,_,_=bundles.scope(name,area,g['version'])
            directory=root/'traversal'/gname
            basis=read(directory/'survey.json')
            shot=directory/'00000.png'
            files=[]
            if shot.exists()and basis['checkpoint'].endswith(f'ch{ch}/before{p}.rpg')and digest(L.drama/basis['checkpoint'])==basis['sha']:
                files.append(dict(path=shot.relative_to(Path.cwd()).as_posix(),label=f'实机 · 第{ch}章 {p}号档',sha256=digest(shot)))
                counts['实机']+=1
            files.extend(ref(a['render'],'工程 · '+a['label'],project)for a in c['pairs'])
            files.extend(ref(a,label(a['key']),project) for a in c['details'])
            assert len(set(f['label']for f in files))==len(files),(key,[f['label']for f in files])
            assert all(f['path'].startswith('ai_videos/xianjian_retake/')and'..'not in f['path'].split('/')for f in files)
            count=len(files)
            if files[0]['label'].startswith('实机'):count-=1
            note=f"{g['state']}。下列 {count} 张为本版 Blender 工程的五向对照与试摆细节。"+('实机图只用于核对方位。'if count<len(files)else'')+"人物为量尺替身。分项结论见左栏「仙灵岛 → 分项进度」。"
            after[key]=dict(hash=project,note=note,files=files)
            touched[key]=project
            counts['试拍']+=count;counts['机位']+=1
    assert {k.split('/')[0]for k in touched}==scope
    if not limited:assert len(touched)==42
    assert all(before[k]==after[k]for k in before.keys()-touched.keys())
    print('核对',counts,'更新',sum(before.get(k)!=after[k]for k in touched),flush=True)
    if apply:
        current=read(library)
        assert digest(dest)==cover and all(current['buildings'][n]==owner['buildings'][n]for n in scope)
        commit(registry,after,old)
        print('勘景字段写回',len(touched),hashlib.sha256(registry.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':publish([k for k in sys.argv[1:]if k!='--apply'],'--apply'in sys.argv)
