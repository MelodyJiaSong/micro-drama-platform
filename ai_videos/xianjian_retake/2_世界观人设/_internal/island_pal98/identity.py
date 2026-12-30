"""把当前实例的真实状态、尺度、用途写在场景里。签名、引用与试渲仍按实际新工程重新取得。"""
import sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
descr={
 'island':('15、16、17，外接 18、19、20','登岛、山口、洞天、常态池畔','十九板四桩，沿桥北进。林隙向北接水阵。衣物集合关闭。'),
 'island_robe':('17','池畔 · 衣物在桩','月白衣与靛蓝披帛在小桩。两桩与临水位置同常态。'),
 'maze':('18','荷叶水阵 · 六像在位','入口、渡叶、石阵及八角台。机关未升。'),
 'maze_six':('18','荷叶水阵 · 破像后','六像残基，踏砖未触发。'),
 'maze_open':('19','荷叶水阵 · 出口已通','踏砖下压，南北出阵线抬升。'),
 'mercy':('18','水中观音 · 莲台','水阵外石台的立像。严禁与六尊阵像混用。'),
 'lotus':('17 南岸，20 长桥及庭院','莲池长桥、宫门前场','北端像朝南，南端像朝北。由南向北，经双像间向西偏转入门。'),
 'tomb':('20','灵月墓 · 首访','东侧一座旧墓。由宫墙外东西两路绕至后园。'),
 'tomb_after':('20','灵月墓 · 安葬后','东侧旧墓不变，其西七座新墓。由宫墙外绕行。'),
 'shuiyue':('20 宫前，21 内殿','水月宫 · 首访','由南门进主殿向西见三像。北接丹房、清泉与侧室。常态匣盖关闭。'),
 'shuiyue_after':('20 宫前，21 内殿','水月宫 · 遇袭后','湿地，灯烛有灭，匣盖开启，人物与断杖只做静态检验。'),
 'shuiyue_cut':('21','水月宫 · 借药','临时布置。池边药架与移镜属于美术推定。'),
 'shuiyue_wedding':('21','水月宫 · 喜房','红幔、烛台和寝具为侧室的临时布置。')}
def mark(s,k,ver,m):
    maps,scope,hint=descr[k]
    assert s.name==k,(s.name,k)
    src={t:str(s.get(t,''))for t in ('实例','用途','说明','存档地图','编号','场地范围','使用提示','原著核对')}
    print('场景标识',k,src,flush=True)
    data=dict(实例=k,编号=ver,场地范围=scope,说明=hint,存档地图='PAL98 · '+maps,用途='米制勘景、人体尺度与静态通行校核。定装原图与验收状态以管理页为准。',
        使用提示='场景为 '+k+'。机位后缀 front、reverse、side、wide、plan 分别对应正、反、侧、广、俯。替身与对照镜头供勘景。')
    if '原著核对'in s and k not in ('maze','maze_open','maze_six'):
        data['原著核对']='本实例覆盖地图 '+maps+'。过图在项目研究中有独立存档，场景间的间距为米制设计。'
    if k.startswith('maze'):data['原著核对']=hint+'水阵转换及各站实走见本版测量。'
    for a,b in data.items():s[a]=b
    m['本版场景属性']=data
def inspect(s,k,ver,m):
    data=m.get('本版场景属性')
    if data:
        assert s.name==k and s.get('实例')==k and s.get('编号')==ver and data['实例']==k
        assert all(s.get(a)==b for a,b in data.items())
def issue(source,ver,k):
    from levels import D,load,persist
    from memorial import camera
    folder=D/ver;folder.mkdir(exist_ok=True)
    if (folder/(k+'.blend')).exists():
        _,m,s=load(ver,k);inspect(s,k,ver,m)
        return
    _,m,s=load(source,k)
    if k=='shuiyue':
        n='palacereverse_front';p=m['cameras'][n];q=list(p['target']);q[1]+=.218
        camera(s,m,n,list(p['eye']),q,p['lens']*.938)
    if k in ('tomb','tomb_after'):
        from moundcover import bank
        bank(s,m)
    persist(folder,k,s,m)
def prove(ver,k):
    from levels import D,load,make
    import json
    folder=D/ver
    if not (folder/(k+'_technical.json')).exists():
        if k.startswith('shuiyue'):
            from anchormap import measure
            from survey_mesh import audit
            measure(ver,k);audit(ver,k)
        else:
            from shorecheck import run_export
            run_export(ver,k)
    p=json.loads((folder/(k+'_technical.json')).read_bytes())
    assert not p['issues'],p['issues']
    check=folder/'lod'/k/'inspection.json'
    if not check.exists():make(ver,k)
    a=json.loads(check.read_bytes())
    assert not a['issues'] and a['project']==p['project']
if __name__=='__main__':
    for t in sys.argv[sys.argv.index('--')+1:]:
        src,ver,k=t.split(':')
        print('开始',src,ver,k,flush=True)
        if src!='-':issue(src,ver,k)
        prove(ver,k)
        print('独立打开与四档核验完成',k,ver,flush=True)
