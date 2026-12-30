"""用封存的实际导出和隔离重算分别记两项机检。不签独立、Web 和用户。"""
from state import *
from quality import readcsv, tell, sha
from urllib.parse import unquote,parse_qs,urlparse
from PIL import Image
import zipfile,sys,traceback,math,json,csv,hashlib
from functools import lru_cache
def out(rev,cue,key,data):
    folder=M/'checks'/rev/cue
    file=folder/(key+'.json')
    data.update(revision=rev,cue=cue,recorded=datetime.datetime.now().astimezone().isoformat(),checker=digest(Path(__file__)))
    if file.exists() and load(file).get('reference')==data.get('reference') and load(file)['state']==data['state'] and load(file).get('checker')==data['checker']:return
    if file.exists():
        old=load(file)
        hist=folder/'history'/(key+'_'+digest(file)[:12]+'.json')
        if not hist.exists():textfile(hist,file.read_text(encoding='utf8'))
    textfile(file,json.dumps(data,indent=2,ensure_ascii=False))
def refhash(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
@lru_cache(maxsize=10)
def project(rev):
    d=M/'takes'/rev;v=M/'takes'/(rev+'_clean')
    src=load(d/'source.json')
    dst=C/src['artifact']
    assert digest(dst)==src['archiveSha']==digest(d/'download.zip')
    assert refhash(src['hashes'])==src['sourceFingerprint']
    with zipfile.ZipFile(dst) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(src['hashes'])
        files={}
        for name,expect in src['hashes'].items():
            assert name.split('/')[0] in ['Assets','ProjectSettings','Packages','README.md']
            assert '..' not in name and not name.startswith('/')
            binary=z.read('C6Motion/'+name)
            assert hashlib.sha256(binary).hexdigest()==expect
            if name.startswith('Assets/') and not name.endswith('.meta'):
                assert name+'.meta' in src['hashes']
            files[name]=binary.decode('utf-8-sig',errors='replace')
        assert '6000.7.1f1' in files['ProjectSettings/ProjectVersion.txt']
        required=['C6Studio.shader','C6Air.shader','C6Player.cs','Performance.cs','Lesson.cs','Acting.cs','Business.cs','Tailor.cs','Stage.cs','Geometry.cs','Score.cs','Encounter.cs','Props.cs','Contacts.cs','Export.cs','C6Desk.cs']
        for fn in required:assert any(k.endswith('/'+fn) for k in files),fn
        guid=re.search(r'^guid: ([\da-f]+)',files['Assets/C6/C6Player.cs.meta'],re.M)[1]
        assert guid in files['Assets/Scenes/C6.unity'] and 'Motion desk' in files['Assets/Scenes/C6.unity']
        deps=json.loads(files['Packages/manifest.json'])['dependencies']
        assert all(k.startswith('com.unity.modules.') and vv=='1.0.0' for k,vv in deps.items())
        assert 'C6Studio' in files['Assets/C6/Stage.cs'] and 'C6Air' in files['Assets/C6/Stage.cs']
    log=sorted(v.glob('verify-*.log'))[-1]
    contents=log.read_text(encoding='utf8',errors='replace')
    assert 'C6 FINISH verify' in contents and 'C6 START verify' in contents
    assert not re.search(r'error CS\d+|Shader error|Exception:|Missing script|Aborting batchmode',contents)
    for dir in [v,d]:
        dep=(dir/'editor.txt').read_text(encoding='utf-8-sig').splitlines()
        assert dep[0]=='6000.7.1f1'
        assert dep[2]=='Assets/Scenes/C6.unity'
        assert dep[3] and all(depPath in src['hashes'] for depPath in dep[4:])
        if dir==v:actual=dep
    assert actual[2:]==dep[2:],(actual,dep)
    return {'archive':src['archiveSha'],'inputs':src['sourceFingerprint'],'fileCount':len(src['hashes']),'tool':actual,'deps':deps,'sceneBinding':guid,'log':log.name,'logHash':sha(log)}
def source(rev,cue):
    package=project(rev)
    original=M/'takes'/rev/cue
    rebuilt=M/'takes'/(rev+'_clean')/cue
    checks={}; info={}
    for d,stamp in ((rebuilt,'verify'),(original,'export')):
        assert (d/(stamp+'.ok')).is_file()
        assert package['tool'][3] in (d/(stamp+'.ok')).read_text(encoding='utf8')
        temp=(d/'probe.txt').read_text(encoding='utf8').splitlines()
        assert len(temp)==2 and float(temp[0].split()[-1])>.001
        peak=int(temp[1].split(',')[0])
        arr=readcsv(d/'pose.csv')
        assert len(arr)>1 and peak<len(arr)
        assert all(int(r['frame'])==i and abs(float(r['time'])-i/30)<.00005 and all(math.isfinite(float(v)) for v in r.values())for i,r in enumerate(arr))
        assert all(5<float(r['fov'])<145 for r in arr)
        assert len({tuple(r[k] for k in r if k.startswith('camera') or k.startswith('forward') or k=='fov')for r in arr})==1
        hashes=[sha(d/(p+'.png')) for p in ['Top','Front','Side','Back','ThreeQuarter']]
        assert len(set(hashes))==5
        for file in ['Master.png','white.png','core.png','bare.png','Detail.png','Contact.png']:
            with Image.open(d/file) as im:
                assert im.size==(1280,720);im.verify()
        info[stamp]={'frames':len(arr),'peak':peak,'play_sweep_scrub_offset':temp[0],'angles':hashes,'flag':sha(d/(stamp+'.ok'))}
    for file in ['pose.csv','swords.csv','contact.csv','screen.csv','probe.txt']:
        assert sha(original/file)==sha(rebuilt/file),file
        checks[file]=sha(original/file)
    result=dict(project=package,paths=checks,tests=info)
    result.update(state='通过',reference=refhash(result))
    out(rev,cue,'source',result)
    return result
def missing_links(page):
    links=re.findall(r'\]\((http://127.0.0.1:8766/[^)\s]+)\)',page.read_text(encoding='utf8'))
    full=[]
    for link in links:
        parsed=urlparse(link)
        path=unquote(parsed.path[6:]) if parsed.path.startswith('/file/') else parse_qs(parsed.query).get('path',[''])[0]
        if not path:continue
        f=ROOT/path
        assert f.resolve().is_relative_to(C) and f.is_file() and f.stat().st_size>0,link
        full.append(f)
    return full
def package(rev,cue):
    page=head(cue);t=M/'takes'/rev/cue
    q=qload(rev,cue)
    w=outpath(rev,cue)
    src=load(t.parent/'source.json')
    assert q['cue']==cue
    assert (t/'export.ok').exists()
    p=readcsv(t/'pose.csv')
    assert len(p)==q['frames'] and q['last']==len(p)-1
    assert sha(t/'pose.csv')==sha(t/'color.csv')==sha(t/'white.csv')==q['sameFrameCSV']
    assert sha(t/'contact.csv')==q['contactCSV'] and sha(t/'swords.csv')==q['swordCSV']
    observations=[];screens={};files={};playlist={};holdReviews=[]
    for k,value in q['tracks'].items():
        movie=w/(k+'.mp4');finger=value['sha256']
        assert tell(movie)==value['stream'] and sha(movie)==sha(t/(k+'.mp4'))==finger
        assert value['decoded']==q['frames'] and value['stream']['codec_type']=='video'
        assert value['stream']['width']==1280 and value['stream']['height']==720
        assert not value['black'] and not value['broken_material']
        assert value['maxMAE']<7.0
        spans=[s for s in value['lowChange'] if s[1]-s[0]>=10]
        if spans:
            from hold129 import adjudicate
            note=adjudicate(rev,cue,k,spans,p,readcsv(t/'swords.csv'),readcsv(t/'contact.csv'))
            if note is None:observations.append(k+' 短时低变化 '+str(value['lowChange']))
            else:holdReviews.append(note)
        play=t/(k+'.played.json')
        if play.is_file():
            seen=load(play)
            assert seen['sha256']==finger and seen['ended'] and seen['rate']==1 and seen['mute'] and seen['seek']>0
            playlist[k]={'time':seen['stamp'],'frames':seen['total'],'dropped':seen['dropped'],'seek':seen['seek']}
        else:observations.append(k+' 待正式播放器实播')
        files[k+'.mp4']=finger
    assert files['white.mp4']!=files['color.mp4']
    for file in ['Master','Front','Side','Back','Top','ThreeQuarter','bare','core','white','Detail','Contact','analysis']:
        path=w/(file+'.png')
        with Image.open(path)as im:im.verify()
        screens[file]=sha(path)
        if file!='analysis':assert sha(t/path.name)==screens[file]
    assert len({screens[x] for x in ['Front','Side','Top','ThreeQuarter','Back']})==5
    assert screens['Master']!=screens['white']
    stills=list(t.glob('f????.jpg'))
    assert len(stills)>=5 and (w/'f0000.jpg').exists() and (w/f"f{q['last']:04d}.jpg").exists()
    for f in stills:assert sha(f)==sha(w/f.name)
    base=dest(cue)
    stamps={}
    current=proofs(cue)
    manifest=load(M/'checks/observed/v05.json')
    for x in current:
        with Image.open(x)as file:file.verify()
        stamps[x.name]=sha(x)
        record=manifest[x.name]
        assert record['cue']==cue and record['sha']==stamps[x.name] and base/record['file']==x
        assert record['previous']==sha(base/'ref'/x.name)
        assert record['clock']==sha(HOME_R/'baseline'/record['clip']/'scan.csv')
    assert len(stamps)==sum(cue==r[0] for r in rows)
    for v in source_set(cue):
        for b in ('baseline','repeat'):
            clip=HOME_R/b/v
            assert load(clip/'video.json')['sha256']==sha(clip/'play.mp4')
    if not page.exists():raise ValueError('页未落地')
    links=missing_links(page)
    assert len(links)>=6
    for proof in current:
        if proof not in links:observations.append('待挂接核准帧 '+proof.name)
    for file in [w/'white.mp4',w/'color.mp4',C/src['artifact']]:
        if file not in links:observations.append('当前主页缺 '+file.name)
    text=page.read_text(encoding='utf8')
    if '## 已完成的取证' in text or '## 同帧空间对照' not in text:observations.append('条目详细版待上架')
    art={}
    if cue in SKILLS:
        for img in links:
            if img.suffix=='.png' and (img.is_relative_to(base/'ref/film') or '_peak_v' in img.name):
                with Image.open(img)as im:im.verify()
                art[img.relative_to(base).as_posix()]=sha(img)
        if len(set(art.values()))<3:observations.append('电影过程、峰值与反角待核')
    if q['exceptions']:
        permitted={'k6001':['tipY'],'k6003':['tipY','spiderMargin']}
        if (rev,cue)==('v008','k6003'):
            assert q['exceptions']==dict(spiderMargin=[[114,176]],tipY=[[120,278]],top=[[215,227]])
            s=readcsv(t/'screen.csv')
            assert sha(t/'screen.csv')==sha(M/'takes/v008_clean/k6003/screen.csv')
            assert all(r['bottom']==r['top']=='' for r in s[:215])
            assert float(s[215]['bottom'])==.9733 and float(s[228]['top'])==.9997
            assert [i for i,row in enumerate(s)if row['top']and float(row['top'])>1]==list(range(215,228))
            assert all(float(s[i][name])>float(s[i+1][name])for name in ('bottom','top')for i in range(215,241))
            assert all(int(z['visible'])==0 for z in p[:215]) and all(int(z['visible'])for z in p[215:242])
            permitted['k6003'].append('top')
        for item,ranges in q['exceptions'].items():
            if item not in permitted.get(cue,[]):observations.append(item+str(ranges))
            if cue=='k6003' and item=='tipY' and q['limits'][item][0]<-.05:observations.append('入地深度')
            if cue=='k6001' and item=='tipY' and ranges!=[[491,563]]:observations.append('插地时间')
    if max(max(abs(x[-2]-x[2]),abs(x[-1]-x[2])) for x in q['bones'])>.002:observations.append('骨长偏移超过 2 mm')
    result=dict(archive=src['archiveSha'],inputs=src['sourceFingerprint'],movies=files,frames=q['frames'],decoded=sha(t/'quality.json'),sourceAlignment=q['sameFrameCSV'],proof=stamps,links=len(links),stills=screens,film=art,page=sha(page),playback=playlist,flags=q['exceptions'],notes=observations)
    if holdReviews:result['holdReviews']=holdReviews
    result.update(state='通过' if not observations else '待核',reference=refhash(result))
    out(rev,cue,'pack',result)
    return result
def check(mode,rev,cues):
    errors=[]
    for cue in cues:
        for fn in ([source,package] if mode=='all' else [source] if mode=='source' else [package]):
            try:
                r=fn(rev,cue);print(cue,fn.__name__,r['state'],r.get('notes',''),flush=True)
            except Exception as e:
                traceback.print_exc();errors.append(cue+' '+fn.__name__)
                out(rev,cue,'source' if fn==source else 'pack',{'state':'待核','error':repr(e),'reference':str(e)})
    refresh('约 4–6 小时','分批汇总工程重开、实播和归档结果。未检与待核项不计通过。',False)
    if errors:raise ValueError(errors)
if __name__=='__main__':check(sys.argv[1],sys.argv[2],sys.argv[3:])
