"""本组正式环境发布。没有独立签章只能检查，不改变共享字段。"""
from edition_check import *
from dossier import Blind,proof,once,locked,figures,details,SEEDS
from acceptance import review_rows,evaluated,SCOPES,hashes
from types import SimpleNamespace
from collections import Counter
from PIL import Image
OBS={
'hill':(
'实机镇口到庙侧为两支可走山路。山径以格 (96,32) 为平面原点，每格 0.78 米，坡道高差和山谷轮廓按真人尺度推定。',
'两岔之间有岩块和树林。西北侧留路牌。龙涎草在 (93,−22)，止血草在 (64,48)，其可见形态按游戏色块与野生草本构造推定。',
'镇侧只留余杭镇方向的接景端。庙侧和外坪按同一标高连接，合看时平移整座庙，不在原件保存焊缝。',
'脚底、相邻边、转身与近草按 1.78 米静态包络核对，五个空间机位外有高处分岔与两处药草细部。动作连续性和多人调度另测。',
'三更主景压低饱和，以黛青谷雾衬山石和湿草。第 49 帧换为晨光，保留近草、树皮和碎石的实际尺度。',
'山径和庙坪共用 604 个接缝点。两侧局部原点不同，接景时保留一组远山，山径的清晨档对应庙坪的破晓档。'),
'temple':(
'庙门朝南，东口回坡，西侧石井。木构约宽 11.38 米、深 11.54 米，正门实测净宽 1.880 米、净高 2.316 米。',
'实机见石台、井、木门面和灰瓦破损，南坡另有枯木、矮几、白瓶与浅盘。固定格窗只通视，门洞常开，无推拉行程。',
'门外经外坪东端接山径，向北穿门即同一实例内的正殿。西南向下可绕行低处盘道，不设第二座庙。',
'沿台石退到主地面仅一级，格点和边段用刚性包络检查。门外、井沿、山墙和下层转弯均可从同一工程取景。汲水和连续表演未测。',
'晨雾中斜光擦过旧木板、灰瓦和青石，低草保持湿润细节。另一时段只改变光照、天空及材质状态。',
'屋檐、正门、六扇格窗和内殿共用同一套实物。山径接景按相同时间档和实测接边对齐，禁止把两个局部原点直接重叠。'),
'shrine_hall':(
'一间矩形殿堂，内壁宽约 10.7 米、深约 11.24 米。南门和外坪同原点，北墙为供案和小龛。室内无楼梯或第二层。',
'一龛一像一案一碗，案前红垫。铜炉在中轴偏西靠门处，倒匾和两盏残灯分列西侧，断栅伸向中部，陶缸在东北。',
'沿中间门洞回外坪，墙洞和窗格只能通光。室内空间目录的相对中心 (0,5.77,2.789) 已折算到门窗端点，实例物件不再二次平移。',
'基准广角、反打、侧拍、前向和俯视共用一个屋架。穿门、绕案、临炉、近匾按站立和转身静态包络校核，未评估动态打斗或取物表演。',
'门窗和瓦缝漏入晨光，砖面偏暗朱，梁柱旧褐，小像下有黄幔。保留暗侧层次，三更档与外坪同一时间驱动。',
'室内外共享门柱、门坎及六扇固定窗，正反向角色站位均以实例坐标为准。俯视取景以相机近裁面越过屋顶，屋面仍在原位。')}
if REV=='m11':
    hall=list(OBS['shrine_hall'])
    hall[1]='后龛一尊戴红冠的彩陶小像、两支旧木牌和一盏未燃的烛。案上单碗，案前红垫。铜炉在中轴偏西，陶缸在东北。西墙自南向北为立灯、倒匾、横倒残灯、用途不明的矮方木件与折栏。'
    hall[3]='基准五向共用屋架。穿门、绕案、临炉、近匾和西墙矮方木件周边按站立和转身静态包络实测。未评估动态打斗或取物表演。'
    OBS['shrine_hall']=tuple(hall)
DIM=['比例与方位','陈设与用途','相邻空间','动作与机位','材质与光色','画面连续性']
def preliminary(k):
    raw=dict(survey=proof(HERE/'game/sweep'/k/'grid.json'),section=k,evaluation=proof(stage(k)/(SITES[k]+'_walk.json')))
    state=dict(instance=SITES[k],space=NODES[k],layout=sha(layout(k)),project=sha(master(k)))
    q=SimpleNamespace(**state,measurements=er.Measurement.model_validate(raw))
    checked=er.check_measurements(DRAMA,q)
    print('正式实测',k,checked,flush=True)
    return dict(**state,measurements=raw,checkpoint=proof(HERE/'game/checkpoints'/f'before{SEEDS[k][0]}.rpg'))
def response(name,phase,verdict,scope):
    count=sum(len(items)for items in scope['check'].values())
    filename=ROOT/'落实记录.json'
    applied=load(filename)if filename.is_file() else {}
    if name in applied:
        msg=applied[name]
        assert len(msg)>=25 and '\n'not in msg
        return msg
    if verdict!='PASS':raise RuntimeError(name+' 缺实际落实记录')
    if phase=='终审':return '整体终审复玩并重开当前版本，按本轮报告确认空间、实例和相邻关系，保留首审及修复记录。'
    return f'已接收{phase}实际检查的 {count} 项。只在报告的对象和依赖范围内采用独立结论，其余项按版本记录单列。'
def round_entry(row):
    _,ver,name,k,verdict,scope,marks,group=row
    b=Blind(name);w=b.w
    assert (w/'frozen.txt').is_file() and b.k==k
    audit=load(w/'audit.json')
    assert audit['bundle']==sha(w/'bundle.json') and audit['report']==sha(w/'report.md')
    for q in audit['inputs']:
        assert q==proof(REPO/q['path']),q['path']
    routes=[proof(src/'walk.json')for src in b.index]
    assert audit['walks']==[q['sha256']for q in routes]
    return dict(audit=proof(w/'audit.json'),report=proof(w/'report.md'),interaction=proof(w/'interaction.json'),
                routes=routes,response=response(name,scope['phase'],verdict,scope))
def verify_baselines():
    # 历史轮只查自身存档和报告，不向其补挂新版本。
    for row in review_rows():
        _t,v,name,k,verdict,scope,marks,group=row
        w=HERE/'reviews'/name
        checkpoint=load(w/'start.json')['checkpoint']
        doc=SimpleNamespace(space=NODES[k],instance=SITES[k],checkpoint=er.File.model_validate(checkpoint))
        b=Blind(name)
        item=er.Round.model_validate(dict(audit=proof(w/'audit.json'),report=proof(w/'report.md'),
            interaction=proof(w/'interaction.json'),routes=[proof(src/'walk.json')for src in b.index],
            response='仅校验历史原件，实际处理与新版签收另列。'))
        ticket,info=er.check_round(DRAMA,doc,item,False)
        assert info['verdict']==verdict
        print(name,ticket,verdict,info['routes'],flush=True)
def study(k,r):
    locked(k)
    rows=[row for row in review_rows()if row[3]==k]
    assert len(rows)>=2 and rows[-1][5]['phase']in ('终审','终审补证')
    raw=dict(schemaVersion='pal98-independent/v1',**preliminary(k),spatial=er.spatial_fingerprint(r.tree,NODES[k]),
        viewFiles={label:sha(home_file(k,angle))for angle,label in ANG.items()},
        comparisons={n:proof(f)for n,f in figures(k).items()},details={n:proof(f)for n,f in details(k).items()},
        footage=[],observations=dict(zip(DIM,OBS[k],strict=True)),limits=LIMITS[k],rounds=[round_entry(row)for row in rows])
    schema('environment-review',raw)
    doc=er.Study.model_validate(raw)
    assert doc.viewFiles=={n:v.sha256 for n,v in r.reg.environments[k].views.items()}
    reviewers=[]
    for i,turn in enumerate(doc.rounds):
        last=i>=len(doc.rounds)-2
        ticket,info=er.check_round(DRAMA,doc,turn,last)
        assert ticket not in reviewers
        reviewers.append(ticket)
        if last:
            assert rows[i][7]==hashes(k)
            source=load(HERE/'reviews'/rows[i][2]/'registry.json')
            assert source['fingerprint']==ar.fingerprint(r.reg.environments[k])
            assert source['spatial']==raw['spatial']
    destination=ROOT/'inspection'/(k+'.json')
    destination.parent.mkdir(parents=True,exist_ok=True)
    once(destination,raw)
    return destination,reviewers[-1]
def release(write=False):
    q,closed,history,marked=evaluated()
    assert set(closed)==set(SCOPES)and all(v[0]=='通过'for line in q.values()for v in line.values()),'先独立完成五表与整体终审'
    r=District()
    r.check_prior('pending')
    r.homes.update({k:r.r['environments'][k]for k in TITLES})
    r.validate_fields()
    # 从待审快照出发，只改变通过原图的可用状态、三条 inspection 与挂接的 study。
    latest=set()
    for k,e in r.homes.items():
        assert e['status']=='pending' and not e.get('inspection')
        path,reviewer=study(k,r);latest.add(reviewer)
        refs=[e['blender'],e['layout'],*e['views'].values()]
        for t in refs:
            rec=r.ac[t['id']]
            assert t==assetlink(rec)and rangecheck(REPO/rec['path'])and rec['status']in ('current','source')
            r.ours.add(t['id'])
            if rec['kind']=='image':rec['status']='current'
        item=r.record(k+'_inspection',TITLES[k]+' · 实机和独立验收',k,'plan',path,refs)
        e['inspection']=dict(reviewer=reviewer,evidence=item,fingerprint=ar.fingerprint(r.reg.environments[k]))
        e['status']='current'
    assert len(latest)==1,'整体终审需同一人跨空间核验'
    assert all(t.init==t.new for t in (r.sp,r.sv,r.cards))
    r.validate_fields()
    er.inspect_catalog(DRAMA,r.reg,ar.fingerprint)
    result=checks(r)
    for key,values in result['fields'].items():
        assert not values['releaseGaps'] and not values['environmentGaps']
        assert r.reg.environments[key]._field_review['passed']
    result['finalReviewer']=next(iter(latest))
    result['reviews']=[q[0]for q in history]
    publish(r,'current',result,write)
    if write:inspect_schemas('current')
if __name__=='__main__':
    action=sys.argv[1]if len(sys.argv)>1 else'pre'
    if action=='pre':
        for k in TITLES:preliminary(k)
        verify_baselines()
    elif action in ('dry','release'):release(action=='release')
    else:raise KeyError(action)
