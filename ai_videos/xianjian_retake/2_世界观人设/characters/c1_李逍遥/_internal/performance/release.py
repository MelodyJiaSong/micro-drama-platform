"""Local c1 rehearsals. Seal each successful Unity export with its own editable sources and clean-process evidence."""
from baseline import *
from qc_video import measure
from pathlib import Path
import zipfile, re, shutil,os,json,hashlib,struct,sys,subprocess
import datetime as dt
from PIL import Image, ImageDraw, ImageFont
import numpy as np

project=c/'C1Motion'
def stage(n):
    if n<2000:return card(n)
    return next((c/'actions').glob(f'k{n}_*'))
def bundle(n,rev):return stage(n)/'Unity'/rev
def sources(n,out,pr=project):
    assert (pr/'Assets/C1/LibraryC1'/f'k{n}/k{n}.unity').is_file()
    out.parent.mkdir(parents=True,exist_ok=True)
    guid=(pr/f'Assets/C1/LibraryC1/k{n}/k{n}.unity.meta').read_text('utf8').split('guid: ')[1].splitlines()[0]
    assert re.fullmatch('[0-9a-f]{32}',guid)
    with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
        for directory in ['Assets','Packages','ProjectSettings']:
            for x in sorted((pr/directory).rglob('*')):
                if not x.is_file():continue
                name=x.relative_to(pr).as_posix()
                m=re.search(r'LibraryC1/k(\d+)',name)
                if m and int(m.group(1))!=n:continue
                if directory=='Packages' and x.name not in ('manifest.json','packages-lock.json'):continue
                if x.suffix.lower() in ('.tmp','.bak','.log','.lock','.dll','.csproj','.exe','.pem','.key'):continue
                data=x.read_bytes()
                if name=='ProjectSettings/EditorBuildSettings.asset':
                    data=(f'%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!1045 &1\nEditorBuildSettings:\n  m_ObjectHideFlags: 0\n  serializedVersion: 2\n  m_Scenes:\n  - enabled: 1\n    path: Assets/C1/LibraryC1/k{n}/k{n}.unity\n    guid: {guid}\n  m_configObjects: {{}}\n').encode('utf8')
                item=zipfile.ZipInfo('C1Motion/'+name,(2026,1,1,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED
                z.writestr(item,data)
    with zipfile.ZipFile(out) as z:
        assert z.testzip()==None
        for ext in ('anim','asset','unity'):assert f'C1Motion/Assets/C1/LibraryC1/k{n}/k{n}.{ext}' in z.namelist()
    return out
def unpack(n,rev,subdir):
    assert re.fullmatch('[A-Za-z0-9_-]+',subdir)
    path=home/'runtime'/subdir
    path.mkdir(exist_ok=False)
    p=bundle(n,rev)/f'k{n}_{rev}_Unity.zip'
    with zipfile.ZipFile(p) as z:
        assert z.testzip()==None and all(s.startswith('C1Motion/') and '..' not in s and '\\' not in s for s in z.namelist())
        z.extractall(path)
    return path/'C1Motion'
def readonly_score(n,pr=project):
    s=(pr/f'Assets/C1/LibraryC1/k{n}/k{n}.asset').read_text('utf8')
    def field(key):
        return re.search(r'(?m)^  '+key+r': (.*)$',s).group(1)
    def fmt(t):
        return json.loads(t) if t.startswith('"') else t
    q={key:int(field(key)) for key in ['key','sourceSkill','originMs','fps','end','ready','release','impact','peak','settle','home','targetCount']}
    q.update(name=fmt(field('displayName')),take=fmt(field('sourceTake')),variant=fmt(field('variant')))
    q['beats']=[x[0] for x in struct.iter_unpack('<I',bytes.fromhex(field('beats').rstrip('i')))]
    q['captions']=[fmt(x) for x in re.findall(r'(?m)^  - (.+)$',s.split('  captions:\n')[1].split('  motion:')[0])]
    assert len(q['beats'])==len(q['captions']) and q['key']==n and q['fps']==50,q
    return q
def checklog(tag,n):
    log=home/'runtime'/(tag+'.log')
    s=log.read_text('utf8',errors='replace')
    issues=re.findall('(?mi)^.*(?:Shader error|error CS|Exception:|Assertion failed|NullReferenceException|UnassignedReferenceException|Script Missing).*$',s)
    if issues:raise ValueError((tag,str(issues)[:300]))
    assert f'[C1] finished k{n}' in s and 'Batchmode quit successfully' in s,tag
    return log
def copy(x,y):
    y.parent.mkdir(parents=True,exist_ok=True)
    if not y.is_file():shutil.copy2(x,y)
    assert sha(x)==sha(y),y
def pair_check(out,s):
    expected=s['end']+1
    files=sorted(out.glob('*.mp4'))
    assert [p.stem.split('_')[-1] for p in files]==['Composite','White'],files
    frames=[]
    for p in files:
        raw=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration,width,height,time_base,nb_frames,r_frame_rate,avg_frame_rate:frame=best_effort_timestamp_time','-of','json',str(p)]))
        meta=raw['streams'][0]
        t=[round(float(v['best_effort_timestamp_time'])*1e6) for v in raw['frames']]
        assert t==[i*20000 for i in range(expected)],(p,len(t),expected)
        assert meta['r_frame_rate']==meta['avg_frame_rate']=='50/1'
        assert meta['width']*9==meta['height']*16 and abs(float(meta['duration'])-expected/50)<.00001
        frames.append((meta,t))
    assert frames[0]==frames[1]
    x=out/'Composite.tsv';y=out/'White.tsv'
    assert sha(x)==sha(y),out
    sync=list(csv.reader(x.read_text('utf8').splitlines(),delimiter='\t'))
    assert len(sync)==expected+1
    for j,row in enumerate(sync[1:]):
        assert list(map(int,row[:3]))==[j,j,50] and len(row)==9 and all(re.fullmatch('[a-f0-9]{64}',x) for x in row[3:])
    assert len({row[3] for row in sync[1:]})>12
    assert len({row[7] for row in sync[1:]})==1
    assert len({row[8] for row in sync[1:]})>10
    assert sha(files[0])!=sha(files[1])
    # Chroma in decoded white should be neutral. Check every frame, including transitions.
    vals=[]
    for p in files:
        raw=subprocess.check_output(['ffmpeg','-nostdin','-threads','2','-v','error','-xerror','-i',str(p),'-an','-vf','scale=256:144:flags=area,format=yuv420p','-threads','1','-f','rawvideo','-'])
        yuv=np.frombuffer(raw,dtype=np.uint8).reshape(expected,-1)
        chroma=np.abs(yuv[:,256*144:].astype(np.int16)-128)
        vals.append((float(chroma.mean()),int(chroma.max())))
    assert vals[1][1]<=2 and vals[0][1]>5,(out,vals)
    return [['版本','每帧轨迹和机位 SHA-256','视频 SHA-256','帧数','分辨率','帧率','首时标μs','末时标μs','色度平均偏移','色度最大偏移']]+[
        [kind,sha(q),sha(files[k]),expected,str(frames[k][0]['width'])+'×'+str(frames[k][0]['height']),50,0,frames[k][1][-1],round(vals[k][0],3),vals[k][1]] for k,(kind,q) in enumerate([('彩色',x),('白模',y)])]
def checkproof(out,proof):
    result=[]
    for x in sorted((proof/'reopen').glob('*.png')):
        y=out/('sequence' if x.name.startswith('Wide_') else 'angles')/x.name
        if sha(x)!=sha(y):
            a=np.array(Image.open(x),np.int16);b=np.array(Image.open(y),np.int16)
            diff=np.abs(a-b)
            yx=np.argwhere(diff.max(2)>0)
            # Preserve w02's measured single-pixel discrepancy. Report it as different, never as byte identical.
            if out.parent.name=='w02' and out.name=='k1002' and x.name in ('Wide_Body_0120.png','Wide_Composite_0120.png') and yx.tolist()==[[574,1279]] and diff.max()<=7:
                result.append([x.name,sha(x),sha(y),f'不同，x1279 y574，单像素最大色差 {diff.max()}/255'])
                continue
            ledger=home/'checked_render_pairs.tsv'
            if ledger.is_file():
                key='\t'.join((out.parent.name,out.name,x.name,sha(x),sha(y)))+'\t'
                seen=[r[len(key):] for r in ledger.read_text('utf8').splitlines() if r.startswith(key)]
                if len(seen)==1:
                    result.append([x.name,sha(x),sha(y),'不同，'+seen[0]])
                    continue
            if len(yx)<=16 and diff.max()<=10:
                # Advisory only. Keep separate hashes and full raw render, never mark these OK.
                loc='，'.join(f'({int(ix)},{int(iy)})' for iy,ix in yx)
                text=f'不同，{len(yx)} 像素，最大色差 {diff.max()}/255，坐标 {loc}，须目检'
                print(x.name,text,flush=True)
                result.append([x.name,sha(x),sha(y),text])
                continue
            raise ValueError((x.name,a.shape,b.shape,diff.max(),diff.mean(),len(yx)))
        result.append([x.name,sha(x),sha(y),'OK'])
    assert len(result)==(7 if (out/'White.tsv').is_file() else 6),proof
    for txt in (('motion.tsv','cameras.tsv','transition.tsv') if (out/'White.tsv').is_file() else ('motion.tsv','cameras.tsv')):
        if sha(out/txt)!=sha(proof/txt):raise ValueError(txt)
        result.append([txt,sha(proof/txt),sha(out/txt),'OK'])
    report=(proof/'reopen.txt').read_text('utf8')
    for key in ('missing=0','restoreDelta_m=0','coreOff=True'):assert key in report,key
    return result
def table(p,rows):
    with p.open('w',encoding='utf8',newline='') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows(rows)
def fingerprint(out):
    entries=[f'{sha(p)}  {p.relative_to(out).as_posix()}' for p in sorted(out.rglob('*')) if p.is_file() and p.name not in ('SHA256SUMS','说明.md') and '_internal' not in p.relative_to(out).parts]
    (out/'SHA256SUMS').write_text('\n'.join(entries)+'\n','utf8')
    return sha(out/'SHA256SUMS')
def checked(n,rev,proof,tag,ctag,path=None,pr=project):
    s=readonly_score(n,pr)
    src=home/'renders'/rev/f'k{n}'
    proof=(path or home)/'renders'/proof/f'k{n}'
    out=bundle(n,rev)
    assert not (out/'SHA256SUMS').exists(),out
    for h in (tag,ctag):checklog(h,n)
    comparisons=checkproof(src,proof)
    if n>=2000:
        contacts=sha(src/'contacts.tsv')
        assert contacts==sha(proof/'contacts.tsv')
        comparisons.append(['contacts.tsv',contacts,contacts,'OK'])
    if (src/'ground.tsv').is_file():
        support=sha(src/'ground.tsv')
        assert support==sha(proof/'ground.tsv')
        comparisons.append(['ground.tsv',support,support,'OK'])
    if (src/'limbs.tsv').is_file():
        joints=sha(src/'limbs.tsv')
        assert joints==sha(proof/'limbs.tsv')
        comparisons.append(['limbs.tsv',joints,joints,'OK'])
    sync=pair_check(src,s)
    assert len(list((src/'angles').glob('*.png')))>=11
    assert len(list((src/'sequence').glob('*.png')))>=3*len(s['beats'])
    for x in src.rglob('*'):
        if x.is_file() and x.suffix.lower() in ('.png','.tsv','.txt','.mp4') and '.work.' not in x.name:copy(x,out/x.relative_to(src))
    table(out/'一致性.tsv',[['文件','干净重开 SHA256','导出 SHA256','结果']]+comparisons)
    for ck in comparisons:
        if ck[-1]!='OK':copy(proof/'reopen'/ck[0],out/'recheck'/ck[0])
    copy(proof/'reopen.txt',out/'重开实测.txt')
    meta=out/f'k{n}_{rev}_Unity.zip'
    if not meta.exists():sources(n,meta,pr)
    if n>=2000:
        from floor import raw_time
        raw_time(n,s,out)
    elif s['take']!='design':
        f=Frames(take(s['take']))
        timing=[['Unity F0','游戏时钟 ms','原片 F0','原帧 ms','标记']]
        marks=dict(zip(s['beats'],s['captions']))
        for j in range(s['end']+1):
            ms=s['originMs']+j*20;k=f.at(ms)
            timing.append([j,ms,k,f.ts[k],marks.get(j,'')])
        table(out/'逐帧对照.tsv',timing);f.close()
    table(out/'双版复验.tsv',sync)
    rows=[['相对人物','sha256','编码','分辨率','帧数','fps','秒','黑帧','首亮度','尾亮度','最大亮度','峰值白区%','最长低变化时长F','低变化始帧','最大均差','最大均差帧']]
    for m in sorted(out.glob('*.mp4')):
        row=measure(m);rows.append(row)
        print(n,m.name,row[3:8],flush=True)
        assert row[7]==0 and row[4]==s['end']+1,row
    assert len(rows)==3
    table(out/'播放检查.tsv',rows)
    print(n,rev,fingerprint(out),flush=True)
if __name__=='__main__':
    rev,proof,tag,ctag,ids=sys.argv[1:6]
    for run in ids.split(','):checked(int(run),rev,proof,tag,ctag)
