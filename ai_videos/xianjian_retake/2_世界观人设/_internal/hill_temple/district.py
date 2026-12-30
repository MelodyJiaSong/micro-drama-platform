"""十里坡及山神庙。以实机位置为索引连接本组的连续性卡、空间和原生图。"""
from edition import *
from spatial import *
from backlot import VIEWS
from screenings import sha
from ledger_patch import Transaction,Busy,digest,reprsig
from copy import deepcopy
from functools import lru_cache
sys.path.insert(0,str(REPO))
from tools import asset_registry as ar
from tools import environment_review as er
from datetime import datetime
BOTH=('hill','temple')
NAMES=dict(hill=TITLES['hill'],temple='十里坡山神庙')
BOOK=DRAMA/'_internal'
REG=BOOK/'asset_registry.json'
SPACES=BOOK/'environment_spaces.json'
SV=BOOK/'environment_surveys.json'
DECK=HERE.parent/'continuity.json'
AUDIT=REPO/'.audit/hill_temple/registration'
BASE=HERE/'evidence'/'v0'
PRIOR=load(BASE/'prior.json')
ROOT=HERE/REV
PFX='s696_'+REV+'_'
def card_title(k):
    if int(REV[1:])<11:return TITLES[k]
    return TITLES[k]+(' · 三更五向' if k=='hill'else ' · 破晓五向')
LABELS=dict(hill='山径 · 三更',temple='庙坪 · 晨雾',shrine_hall='殿内 · 漏光')
DESCRIPTIONS={
 'hill':dict(
    observed='S7 · 地图 004。镇口接两条绕山路线，灰岩丛与高草夹道。西北路牌旁进庙。龙涎草在 (93,-22)，止血草在 (64,48)。',
    design='坡路以湿褐碎石和薄泥为底。老树把两路分开，低枝下见谷雾。近处露光很窄，返身才见远处村灯。',
    built='全片山坡可绕行，两线交会后接庙坪。自镇侧向西北升高约 13.64 米。路牌、药草、老树和两端地面有独立坐标。',
    reference='按路牌、分岔、药草与两端交界辨认方向。夜色和晨雾共用地表。'),
 'temple':dict(
    observed='S8 · 地图 005。山门东口连回十里坡，井在庙西。低台基留一处常开的正门，外有窗格、灰瓦缺口和破墙。南侧还能下到树和几案旁。',
    design='偏冷晨雾托住老木，第一道暖光掠过东侧窗格和石台。门前留草坪，矮几、白瓶、浅盘留在原有下层盘道。',
    built='台外、石井、盘道和东口均与殿内同场。门洞净宽 1.880 米，净高 2.316 米。由东山口朝西入坪，过门向北入殿。',
    reference='西侧石井和东侧山道是定位两端。正门向南，往南下行另有回弯。'),
 'shrine_hall':dict(
    observed='S12 · 地图 019。赭砖地，后壁黄幔上为小坐像与烛架。中央有供桌、陶碗和跪垫。两侧有破口、残灯、倒匾、陶缸和草堆。',
    design='窗棂接晨光，缺瓦和两处墙洞给砖缝、旧幔、积尘与蛛网留一线侧光。后龛体量服从供桌，不将坐像放大成正殿主景。',
    built='单层，南门和山神庙外坪共用两根门柱、门坎、六格直棂和同一屋面。过门中轴可走到跪垫，两侧可绕案。',
    reference='S12 · 单一殿堂。南侧门外可见同一庙坪，北墙前为供桌。')}
if REV=='m11':
    DESCRIPTIONS['shrine_hall'].update(
        observed='S12 · 地图 019。赭砖地，后壁黄幔上为小坐像、两支木牌与烛架。案上单碗，案前跪垫。西墙散有残灯、倒匾、矮方木件和折栏。东北有陶缸，东、西墙有破口。',
        built='单层，南门和外坪共用两根门柱、门坎、六扇固定格窗和同一屋面。过门沿中轴可到跪垫。铜炉在中轴偏西，矮方木件的四足依砖面起伏落地。')
LIMITS={
 'hill':'游戏确证道路分岔、药草和两端出入口。高度、远山轮廓和镇灯间距按人尺度推定，镇端仅提供接景点。独立写实照片不用于测距。',
 'temple':'外坪与殿内共用常开门洞。地图切换压缩进深，按柱线与可走格合并。窗下暗部、屋背和远山为推定。雨蚀、檐下反光和雾层为美术设计。',
 'shrine_hall':'游戏可核对砖地、陈设和相对路线。门楣后侧、梁架、窗背与屋面内侧按外轮廓补全。点位按地图和实测布局，照片仅供材质与构图对照。'}
if REV=='m11':
    LIMITS['shrine_hall']='实机可核对陈设和相对路线。矮方木件用途不明，板面和四足按短凳推定。匾字「有求必應」、陶像细部及不可见的梁架内侧为美术复原。定位以工程实测为准。'
SAMPLING={
 'hill':[(1,0,'庙侧入口'),(1,3,'高处分岔'),(1,4,'紫花上方山路'),(1,8,'镇侧岔口'),(1,9,'镇口'),(1,12,'南弯'),(2,5,'止血草前'),(2,7,'高草坳'),(2,14,'老树一侧')],
 'temple':[(1,0,'东口'),(1,2,'正门前'),(1,4,'西井边'),(1,7,'北墙外'),(1,8,'东侧'),(1,12,'盘道西段'),(1,15,'下层尽头'),(2,3,'门前草坪'),(2,11,'下层回弯')],
 'shrine_hall':[(1,0,'殿内中轴'),(1,2,'后龛'),(1,4,'东墙'),(1,5,'门东'),(1,6,'门槛内'),(1,7,'西南角'),(1,9,'西侧'),(2,4,'东北角'),(2,5,'西北角')]}
def relative(f):return f.resolve().relative_to(REPO).as_posix()
def filelink(f):return dict(path=relative(f),sha256=sha(f))
def assetlink(a):return {n:a[n]for n in ('id','version','sha256')}
def ensure_eq(real,expected,tag):
    if real!=expected:raise Busy(str(tag)+' 与开工快照不符，保留本组工作，停止写入')
def rangecheck(f):
    return (f.resolve().is_relative_to(HERE) or f.resolve().is_relative_to(DRAMA/'2_世界观人设/background/_internal/hill_temple'))
def verify_unchanged(original,now,owned):
    def mask(obj):return {k:v for k,v in obj.items() if k not in owned}
    ensure_eq(mask(original),mask(now),'非本组字段')
def passages(items):
    ours=set([*NODES.values(),*BOTH,'slope'])
    return [row for row in items if row['start']in ours or row['end']in ours]
def stamped_link(row):
    return {k:v for k,v in row.items()if k!='evidence'}
def verify_links(original,new,ac):
    # 只允许本组三条已测通路的证据随同版工程更新。拓扑、尺寸和两端点逐值相等。
    assert len(original)<=len(new)
    for i,a in enumerate(original):
        b=new[i]
        if a==b:continue
        assert stamped_link(a)==stamped_link(b)
        assert (a['start'],a['end'],a['kind'])in [('hill','temple.court','路'),('temple.court','temple.hall','门'),('temple.court','temple.hall','窗')]
        suffix='join'if a['kind']=='路'else'openings'
        for row in [a,b]:
            ref=row['evidence']
            assert ref['id']=='s696_'+ref['version']+'_'+suffix
            item=ac[ref['id']]
            assert assetlink(item)==ref and item['subject'] in BOTH and rangecheck(REPO/item['path'])
            assert item['sha256']==sha(REPO/item['path'])
        assert b['evidence']['id']==PFX+suffix
def survey(k,project):
    evidence=[]
    for run,j,title in SAMPLING[k]:
        f=HERE/'game'/f'loop_{k}{run}'
        r=load(f/'walk.json')[j]
        assert r['map']==dict(hill=7,temple=8,shrine_hall=12)[k]
        data=filelink(f/r['frame'])
        assert data['sha256']==r['sha256']
        evidence.append(dict(label=f"实机 {run} · S{r['map']} ({r['u']:g},{r['v']:g}) · {title}",**data))
    assert len(set(r['sha256']for r in evidence))==len(evidence)
    return dict(hash=project['sha256'],note=DESCRIPTIONS[k]['observed']+' '+LIMITS[k],files=evidence)
def record_photo(rec,site,angle,basis=None):
    metadata={key:rec[key]for key in ('requestId','width','height')}
    metadata.update(provider='codex_imagegen',operation='image_gen',instance=site,view=ANG[angle])
    if basis:metadata['basis']=basis
    return metadata
class District:
    def __init__(self,wanted=()):
        self.tx=Transaction()
        self.current=self.tx.read(REG)
        self.r=self.current.new
        self.sp=self.tx.read(SPACES)
        self.s=self.sp.new
        self.sv=self.tx.read(SV)
        self.cards=self.tx.read(DECK)
        self.ac={q['id']:q for q in self.r['assets']}
        self.assigned={}
        self.homes={}
        self.projects={}
        self.levels={}
        self.ready=set(wanted)
        self.old={};self.ours=set()
    def record(self,key,title,subject,kind,f,sources=(),slot=None,category='背景',status='source',**fields):
        assert f.is_file() and rangecheck(f),str(f)
        uid=PFX+key
        assert uid not in self.ours and len({q['id']for q in sources})==len(sources)
        raw=dict(id=uid,version=REV,subject=subject,title=title,slot=slot or kind,status=status,category=category,
                 kind=kind,sources=list(sources),**filelink(f),**fields)
        ar.Asset.model_validate(raw)
        if uid in self.ac:
            q=self.ac[uid]
            ensure_eq({**q,'status':status},raw,uid)
            if q['status']!=status:
                assert q['status']=='source'and status=='current'
                q['status']=status
        else:
            self.r['assets'].append(raw)
            self.ac[uid]=raw
        self.ours.add(uid)
        return assetlink(raw)
    def picture(self,label):
        if label in self.assigned:return self.assigned[label]
        k,pic=label.split('/')
        angle=pic[:-2];chosen=VIEWS[k][angle]==pic
        rec=load(HERE/'photo'/label/'receipt.json')
        f=REPO/rec['path']
        src=[self.picture(q)for q in rec['refs']]
        basis=self.picture(k+'/front01')if src else None
        assert rec['sha256']==sha(f)and f.stem==pic and f.parent.name==k
        selected='current'if chosen and k in self.ready else 'source'
        result=self.record(k+'_'+pic,TITLES[k]+' · '+ANG[angle]+(''if chosen else ' · 初稿来源'),k,
                           'image',f,src,slot='alternate',variant=angle,status=selected,
                           photo=record_photo(rec,SITES[k],angle,basis))
        self.assigned[label]=result
        return result
    def home(self,k,project,layout_ref):
        parts=load(layout(k))[k]
        views={desc:self.picture(k+'/'+VIEWS[k][name]) for name,desc in ANG.items()}
        item=dict(deck='hillroad',card=k,title=card_title(k),area=k,areaTitle=TITLES[k],master=views['正向'],
                  views=views,materials=list(parts['materials']),anchors=list(parts['anchors']),blender=project,
                  simulation='已校准',limitations=LIMITS[k],status='pending',instance=SITES[k],layout=layout_ref,variants={})
        self.r['environments'][k]=item;self.homes[k]=item
        sv=survey(k,project)
        self.sv.new[SITES[k]+'/'+k]=sv
        data=DESCRIPTIONS[k]
        old=next(g for g in self.cards.new['groups']if g['id']=='hillroad')['cards']
        entry=dict(name=TITLES[k],id=k,role=LABELS[k],summary=data['design']+' '+data['reference'],
                   evidence=data['observed']+' '+data['built'],origins=[],
                   images=[dict(label=angle,path=self.ac[ref['id']]['path'])for angle,ref in views.items()],
                   sources=[dict(path=q['path'],label=q['label']) for q in sv['files']],
                   related={'hill':['temple'],'temple':['hill','shrine_hall'],'shrine_hall':['temple']}[k],shots=[])
        if any(r['id']==k for r in old):
            prior=next(r for r in old if r['id']==k)
            if 'shots'in prior:entry['shots']=deepcopy(prior['shots'])
            prior.clear();prior.update(entry)
        else:old.append(entry)
    def build(self,k):
        areas=[i for i in TITLES if SITES[i]==k]
        m=[self.picture(i+'/'+VIEWS[i]['front']) for i in areas]
        project=self.record(k+'_project',NAMES[k]+' · 整体工程',k,'geometry',master(k),m)
        self.projects[k]=project
        layout_link=self.record(k+'_layout',NAMES[k]+' · 坐标和机位',k,'plan',layout(k),[project])
        cameras={key:load(layout(k))[key]['views']['front']['camera']for key in areas}
        self.r['buildings'][k]=dict(site=k,title=NAMES[k],state='基准',scene='Scene',layout=layout_link,blender=project,cameras=cameras)
        levels={'LOD0':project}
        folder=stage(k)/'levels'/k
        for j in [1,2,3]:
            level=f'LOD{j}'
            levels[level]=self.record(k+'_'+level,NAMES[k]+' · '+level,k,'geometry',folder/(level+'.glb'),[project],variant=level)
        ev=folder/'checked.json';details=load(ev)
        assert details['project']==project['sha256'] and not details['errors']
        evidence=self.record(k+'_levels',NAMES[k]+' · 分级回读与开口量测',k,'plan',ev,levels.values())
        self.levels[k]={k:dict(project=project,inherits=None,lod=levels,evidence=evidence)}
        for v in areas:self.home(v,project,layout_link)
    def position(self):
        join=ROOT/'joined.json'
        data=load(join);locs=space_data()
        assert data['instances']=={k:v['sha256']for k,v in self.projects.items()}
        assert data['sharedVertices']==604 and data['maxSeamAfterSnap']==0 and len(data['crossings'])==445 and not data['issues']
        edge=self.record('join','十里坡与庙坪 · 接边及通行复测','hill','plan',join,self.projects.values())
        aperture=stage('temple')/'threshold.json'
        clear=load(aperture)
        assert clear['project']==self.projects['temple']['sha256'] and clear['issueCount']==0
        pane=self.record('openings','庙门与六扇窗 · 网格净空','temple','plan',aperture,[self.projects['temple']])
        nodes=self.s['nodes']
        def at(origin,size):return dict(origin=list(origin),size=size,yaw=0.)
        spot=[-24-locs['town'][0],-37.5-locs['town'][1],-locs['town'][2]]
        nodes['slope'].update(placement=at(spot,[312.,181.,73.]),
            observed='S5 接 S7，S7 西北接 S8，S8 门内为 S12。外坪还有往南下行的盘道。',
            design='以 S7 山径局部坐标为区域原点。镇侧暂接余杭规划包络西界，未实测镇内建筑，不作为镇内坐标依据。',
            built='按实机可走格与主景计范围，远山、天空及下垂崖脚只作接景。山径与庙坪可联看，项目内各自保留局部原点。',
            reference='S7 与 S8 地图交界。余杭镇至山路的接口只在本侧标出。')
        nodes['hill'].update(placement=at([0.,0.,0.],[137.,119.,39.]),states=self.levels['hill'],**DESCRIPTIONS['hill'])
        nodes['temple'].update(placement=at(stage_offset(),[114.,134.,36.]),area=None,states=self.levels['temple'],
            observed='原作外景 S8 经敞门两向通往殿内 S12，没有上楼口。',
            design='小型单层木构，正立面两边各三扇固定窗。外坪与殿内使用同一套梁、瓦、门和窗。',
            built='外坪与正殿合建，原点在门坎中央地坪。地面按米与山径联接。摄影可从坪前进殿，再向山口回看。',
            reference='门内外共用局部原点和时间标记，均在同一实例。')
        nodes['temple.court']=dict(title=TITLES['temple'],parent='temple',kind='庭院',site='temple',area='temple',
            placement=at([0.,0.,0.],[113.,132.,32.]),states={},**DESCRIPTIONS['temple'])
        center=[0.,5.77,2.789]
        nodes['temple.hall']=dict(title=TITLES['shrine_hall'],parent='temple',kind='房间',site='temple',area='shrine_hall',
            placement=at(center,[11.38,11.54,5.82]),states={},**DESCRIPTIONS['shrine_hall'])
        links=[dict(start='hill',end='temple.court',kind='路',width=1.18,height=1.78,
                    startPoint=list(locs['hGate']),endPoint=list(locs['tGate']),evidence=edge)]
        def opening(kind,pt,w,h):
            links.append(dict(start='temple.court',end='temple.hall',kind=kind,startPoint=pt,endPoint=[round(a-b,6)for a,b in zip(pt,center)],width=round(w,5),height=round(h,5),evidence=pane))
        opening('门',[0.,0.,.004],clear['door']['width'],clear['door']['height'])
        # 同一对节点只登记一条窗。取东侧中扇一处人眼高孔隙净空，其他孔隙列入同一份实测。
        eye=clear['windows'][4]['atEye'][3]
        opening('窗',eye['mid'],eye['width'],eye['height'])
        current=passages(self.s['passages'])
        for row in current:
            candidates=[new for new in links if stamped_link(new)==stamped_link(row)]
            if len(candidates)!=1:raise Busy('本组有尚未合并的连接')
            if row!=candidates[0]:
                verify_links([row],candidates,self.ac)
                row['evidence']=deepcopy(candidates[0]['evidence'])
        self.s['passages'].extend(row for row in links if row not in current)
    def snapshot(self):
        obj={}
        for stem,sheet in [('assets',self.current),('tree',self.sp),('survey',self.sv),('cards',self.cards)]:
            data=sheet.init
            if stem=='assets':
                obj[stem]=[a for a in data['assets']if a['id'].startswith('s696_')or a['subject']in TITLES ]
                obj['homes']={k:v for k,v in data['environments'].items()if k in TITLES}
                obj['projects']={k:v for k,v in data['buildings'].items()if k in BOTH}
            elif stem=='tree':
                obj[stem]={k:v for k,v in data['nodes'].items()if k in set([*NODES.values(),*BOTH,'slope'])}
                obj['passages']=passages(data['passages'])
            elif stem=='survey':
                obj[stem]={k:v for k,v in data.items()if k.split('/')[0]in BOTH}
            else:obj[stem]=[g for g in data['groups'] if g['id']=='hillroad']
        return obj
    def check_prior(self,label):
        obs=self.snapshot()
        previous=ROOT/'registration'/f'{label}.json'
        if previous.is_file():
            ensure_eq(obs,load(previous),'已记录范围')
            return
        assert label=='initial'
        for k in BOTH:
            origin=PRIOR['report'][k]
            for area,src in [('homes','homes'),('tree','spaces'),('survey','surveys')]:
                for key,raw in origin[src].items():ensure_eq(obs[area][key],raw,key)
            ensure_eq(obs['projects'][k],origin['building'],k)
        ensure_eq(obs['cards'],[PRIOR['cards']['hillroad']],'hillroad')
        assert set(obs['tree'])=={'hill','temple','slope'} and set(obs['homes'])==set(BOTH) and not obs['passages']
        assert set(obs['survey'])=={'hill/hill','temple/temple'}
        assert obs['tree']['slope']==dict(title='十里坡',parent='world',kind='地域',site=None,area=None,placement=None,states={})
        assert all(item['id'].startswith(('hd114_','cine685_','space03_'))for item in obs['assets'])
        assert not previous.exists()
        dump(previous,obs)
    def prepare(self,prior='initial'):
        self.check_prior(prior)
        for q in BOTH:self.build(q)
        self.position()
        self.validate_fields()
    def validate_fields(self):
        verify_unchanged(self.current.init['buildings'],self.r['buildings'],BOTH)
        verify_unchanged(self.current.init['environments'],self.r['environments'],TITLES)
        verify_unchanged(self.sp.init['nodes'],self.s['nodes'],{'slope','hill','temple','temple.court','temple.hall'})
        verify_unchanged(self.sv.init,self.sv.new,{'hill/hill','temple/temple','temple/shrine_hall'})
        assert all(a==b for a,b in zip(self.cards.init['groups'],self.cards.new['groups'],strict=True) if a['id']!='hillroad')
        verify_links(self.sp.init['passages'],self.s['passages'],self.ac)
        self.reg=ar.Registry.model_validate(self.r)
        self.tree=ar.SpatialCatalog.model_validate(self.s)
        self.reg._space_ids=self.tree.validate_assets(self.reg)
        self.reg._spatial=self.tree
        self.table={q.id:q for q in self.reg.assets}
        for k,item in self.homes.items():
            state=self.reg.environments[k]
            assert self.reg._space_ids[(SITES[k],k)]==NODES[k]
            er.check_spatial_files(DRAMA,self.table,self.tree,NODES[k],state)
            print(k,'空间',er.spatial_fingerprint(self.tree,NODES[k])[:16],state.gaps(),flush=True)
    def verify(self):
        for uid in self.ours:ar.verify_file(REPO,self.table[uid])
        print('已核实磁盘文件及请求',len(self.ours),flush=True)
if __name__=='__main__':
    r=District()
    r.prepare()
    r.verify()
    print('仅在内存演算，未改登记。')
