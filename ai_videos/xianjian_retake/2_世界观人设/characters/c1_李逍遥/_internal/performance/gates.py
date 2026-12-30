"""c1. Two deterministic gates, anchored to the actual opened and decoded artifact. No viewer verdict."""
from recap import *
from datetime import datetime, timezone
import traceback,urllib.parse,subprocess,io
def require(ok,item):
    if not ok:raise ValueError(str(item))
def checks(p):
    return list(csv.reader(p.read_text('utf-8-sig').splitlines(),delimiter='\t'))
def manifest(p):
    return {line[66:]:line[:64] for line in (p/'SHA256SUMS').read_text('utf8').splitlines()}
def inspect_links(p):
    spans=re.findall(r'!?\[[^]\n]*\]\(([^)\n]+)\)',p.read_text('utf-8-sig'))
    for s in spans:
        if s.startswith(('http','#')):continue
        t=(p.parent/urllib.parse.unquote(s.split('#')[0])).resolve()
        require(t.is_file() and t.stat().st_size>0,('link',p,s))
    return len(spans)
def stamp(p,receipt):
    x=receipt.read_text('utf8').splitlines()
    nums=dict(line.split('=',1) for line in x if '='in line)
    require(x[0]=='6000.7.1f1' and int(nums['curves'])>0 and int(nums['missing'])==0,x[:4])
    if float(nums['editDelta_m'])<=.0001 and p.name=='b08' and 'k1016_'in p.as_posix():
        aux=card(1016)/'_internal/检查/b08'
        rep=aux/'起势帧改参.txt'
        require(rep.exists(),'初始 U144 步长采样不敏感，U43 补测未完成')
        t=(aux/'补测.md').read_text('utf8')
        require(sha(rep) in t and sha(p/'k1016_b08_Unity.zip')in t,'edit proof digest')
        rec=dict(line.split('=',1) for line in rep.read_text('utf8').splitlines()if '='in line)
        require(rec['editFrame']=='43' and float(rec['editDelta_m'])>.005 and float(rec['restoreDelta_m'])==0,'edit proof')
    else:require(float(nums['editDelta_m'])>.0001 and float(nums['restoreDelta_m'])==0,'edit')
    require(nums['coreOff']=='True' and float(nums['targetDrift_m'])<.0001,'switch')
    require(float(nums['fps'])==50 and nums['frames'].startswith('0..'),'rate')
    end=int(nums['frames'].split('..')[-1])
    cam=checks(p/'cameras.tsv')[1:];mo=checks(p/'motion.tsv')
    require(len(cam)>=15 and len(set(t[0] for t in cam))==len(cam),'lens')
    require(len(mo)==end+2 and [int(u[0])for u in mo[1:]]==list(range(end+1)),('extent',p))
    vals=np.array(mo[1:],dtype=float)
    require(np.isfinite(vals).all() and np.allclose(np.diff(vals[:,1]),20),'step')
    splice=checks(p/'transition.tsv')[1:]
    modes=','.join(t[0]for t in splice)
    require(len(splice)>=4 and all(float(q[4])>-.001 and int(q[1])>0 for q in splice),('splice',p))
    if 'actions' in p.parts:
        require(len({tuple(q[5:8])for q in splice})>=3 and all(max(float(q[2]),float(q[3]))<.001 for q in splice),'动作转换尚未生效或触发限位')
    return end+1, ' · '.join([str(end+1)+' 帧',str(len(cam))+' 机位',nums['curves']+' 轨','核心可关','改参复位误差 '+nums['restoreDelta_m']+' m','臂限位修正 '+nums['armClamp_m']+' m','下肢伸长 '+nums['legStretch_m']+' m','改目标偏差 '+nums['targetDrift_m']+' m',modes])
def verifyA(n,out,base):
    m=manifest(out)
    z=out/f'k{n}_{out.name}_Unity.zip'
    with zipfile.ZipFile(z)as archive:
        require(not archive.testzip(),'ZIP integrity')
        members=set(archive.namelist());mod=f'C1Motion/Assets/C1/LibraryC1/k{n}/k{n}'
        for suffix in ('.unity','.anim','.asset','.unity.meta','.anim.meta','.asset.meta'):
            require(mod+suffix in members,mod+suffix)
        for v in ['Packages/manifest.json','ProjectSettings/ProjectVersion.txt','Assets/C1/Studio.cs','Assets/C1/Editor/Pair.cs','Assets/C1/Editor/Batch.cs']:
            require('C1Motion/'+v in members,'missing '+v)
        require('6000.7.1f1' in archive.read('C1Motion/ProjectSettings/ProjectVersion.txt').decode(),'Unity version')
        for member in members:
            if member.startswith('C1Motion/Assets/')and not member.endswith(('.meta','/')):require(member+'.meta'in members,'missing meta '+member)
        scene=archive.read(mod+'.unity')
        guid=archive.read(mod+'.asset.meta').decode().split('guid: ')[1][:32]
        require(guid.encode()in scene,'unbound score')
        clip=archive.read(mod+'.anim.meta').decode().split('guid: ')[1][:32]
        require(clip.encode() in archive.read(mod+'.asset'),'unbound clip')
    for path in ['重开实测.txt','一致性.tsv','motion.tsv','cameras.tsv','transition.tsv',z.name]:
        require(m[path]==sha(out/path),path)
    for r in checks(out/'一致性.tsv')[1:]:
        if r[0].endswith('.tsv'):require(r[1]==r[2]==sha(out/r[0]),r[0])
    if n>=2000:
        coords=checks(out/'contacts.tsv')
        require(m['contacts.tsv']==sha(out/'contacts.tsv') and len(coords)==len(checks(out/'motion.tsv')),'contacts')
        rows=np.asarray(coords[1:],dtype=float)
        require(np.isfinite(rows).all() and list(rows[:,0])==list(range(rows.shape[0])),'contact clock')
        require(rows[:,-2:].max()<.001,'receiver reach')
    reports=[link(base,z,'审查包')+'　SHA-256 '+sha(z),'','Unity 6000.7.1f1。沿用当前指纹的隔离解包、编译及真实重开记录，另验 ZIP CRC、场景绑定、动画引用、脚本元数据、15 个相机、50 fps 时钟、改参复位、关闭核心效果、四种衔接与目标位移。','']
    for v in [out,*sorted((out/'variants').glob('*'))]:
        receipt=v/('重开实测.txt' if v==out else 'reopen.txt')
        frames,data=stamp(v,receipt)
        for f in [receipt,v/'motion.tsv',v/'transition.tsv',v/'cameras.tsv']:require(sha(f)==m[f.relative_to(out).as_posix()],f)
        reports+=[f'- {"主时间线"if v==out else v.name}　'+data+'　'+link(base,receipt,'实测日志')+'　'+link(base,v/'transition.tsv','衔接')+'　'+link(base,v/'motion.tsv','运动记录')]
    if n==1016 and (base/'补测.md').exists():reports+=['',link(base,base/'补测.md','步幅可编辑性 · U144 无响应及 U43 实测')]
    return reports
def freeze_stats(p,count):
    # Actual decoding. Check same decoded picture at adjacent PTS. Original low-motion metrics live in the pack.
    a=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-threads','2','-i',str(p),'-an','-vf','scale=384:216:flags=area,format=gray','-threads','1','-f','rawvideo','-'])
    v=np.frombuffer(a,dtype=np.uint8).reshape(-1,384*216)
    require(len(v)==count and min(v.mean(1))>=7,'decode or black')
    delta=(np.diff(v.astype(np.int16),axis=0)!=0).sum(1)
    anchors=np.r_[0,np.where(delta>0)[0]+1,len(v)];holds=np.diff(anchors)
    where=int(holds.argmax())
    return int(anchors[where]),int(holds[where])
def verifyB(n,out,base):
    m=manifest(out)
    for name,sig in m.items():
        t=out/name;require(t.is_file() and sha(t)==sig,name)
        if t.suffix.lower()=='.png':
            with Image.open(t)as im:im.verify()
    videos=sorted(out.glob('*.mp4'));require(len(videos)==2,'only two')
    frame_table=checks(out/'双版复验.tsv')[1:];play=checks(out/'播放检查.tsv')[1:]
    data=checks(out/'Composite.tsv');num=len(data)-1
    require(sha(out/'Composite.tsv')==sha(out/'White.tsv')==frame_table[0][1]==frame_table[1][1],'frame signature')
    require([int(r[0])for r in data[1:]]==list(range(num)) and all(len(r)==9 for r in data[1:]),'motion channels')
    require(len(checks(out/'逐帧对照.tsv'))==num+1,'clock')
    require(sha(videos[0])!=sha(videos[1]),'identical videos')
    require(float(frame_table[1][-1])<=2 and float(frame_table[0][-1])>5,'matte')
    lines=[f'{len(m)} 项摘要与实物一致。每帧比较人物、指节与衣物、兵器、核心几何、受方、相机及作用点。主时间线双版共用记录指纹 '+sha(out/'Composite.tsv')+'。','',
        link(base,out/'播放检查.tsv','逐条解码与低变化区')+'　'+link(base,out/'双版复验.tsv','时标与色度')+'　'+link(base,out/'一致性.tsv','重开逐图差异'),'']
    advisories=[]
    for p,row,a in zip(videos,frame_table,play,strict=True):
        require(row[2]==a[1]==sha(p) and int(a[7])==0 and int(a[4])==num,'video digest/black')
        meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,avg_frame_rate,nb_frames,duration,width,height:frame=best_effort_timestamp_time','-of','json',str(p)]))
        require(len(meta['streams'])==1,'unexpected tracks')
        st=meta['streams'][0]
        require(st['codec_type']=='video' and int(st['nb_frames'])==num and st['avg_frame_rate']=='50/1' and abs(float(st['duration'])-num/50)<.00001 and (st['width'],st['height'])==(1920,1080),st)
        require([round(float(q['best_effort_timestamp_time'])*1e6)for q in meta['frames']]==[20000*j for j in range(num)],'pts')
        first,length=freeze_stats(p,num)
        if length>10:advisories.append(f'{p.stem} U{first} 连续 {length} 张解码缩略灰度相同，需核实')
        lines+=[f'- {row[0]}，1920 × 1080，{num} 帧，50 fps，{num/50:.2f} 秒，逐帧时标完整，无声，黑帧 0。低变化最长 U{a[13]} 起 {a[12]} 帧，解码缩略灰度完全相同最长 U{first} 起 {length} 帧。']
    for v in sorted((out/'variants').glob('*')):
        seq=checks(v/'pair.tsv');frames=len(checks(v/'motion.tsv'))-1
        require(len(seq)==frames+1 and all(len(t)==9 and i==int(t[0])for i,t in enumerate(seq[1:])),v.name)
        require(len(list((v/'space').glob('*.png')))>=9,v.name)
        lines+=[f'- {v.name}　工程切换实测 {frames} 帧，已核双材质时序表和空间图。此分支留在同一 Scene，无额外独立成片。']
    unit=stage(n)
    links=[out/'说明.md',unit/(unit.name+'.md'),unit/'ref/冻结实录.md',unit/'ref/原作观察.md',unit/'ref/复玩索引.md']
    count=sum(inspect_links(p) for p in links)
    images=list(progress.present(n))
    for p in images:
        with Image.open(p)as im:im.verify()
        receipt=home/f'stills/k{n}'/p.parent.name/(p.stem+'.log')
        require(sha(p)in receipt.read_text('utf8'),p)
    if images:count+=inspect_links(unit/'cinema/图组.md')
    lines+=['',f'已检查 {count} 条相对引用，含本招主页、使用说明和实机记录。检查当时 {len(images)} 张带回执电影候选的图像及摘要。本项核验导出与已归档文件，电影图组的阶段完整性和美术质量另行审核。',link(base,home/f'k{n}_{out.name}_原速播放.tsv','原速播放记录'),'']
    return lines,advisories
def run(n,force=False,revision=None):
    out=bundle(n,revision) if revision else current(n)
    if not out:return
    base=stage(n)/'_internal/检查'/out.name
    for func,key in ((verifyA,'工程检查'),(verifyB,'导出检查')):
        p=base/(key+'.md')
        if not force and p.exists()and '**通过**' in p.read_text('utf8')and sha(out/'SHA256SUMS')in p.read_text('utf8'):continue
        hdr=[f'# {stage(n).name.split("_",1)[-1]} · {out.name} · {key}','',dt.datetime.now(dt.timezone.utc).isoformat()+'　Unity 6000.7.1f1 / Python / FFmpeg。','',
            link(base,out/'SHA256SUMS','清单')+'　'+sha(out/'SHA256SUMS'),'','脚本 '+sha(Path(__file__))+'　'+link(base,Path(__file__),'核验入口'),'']
        try:
            res=func(n,out,base)
            body,warn=(res,[]) if func==verifyA else res
            status='待复核'if warn else '通过'
        except Exception as exc:
            warn=[];status='阻塞';body=[str(exc)];traceback.print_exc()
        if p.is_file():copy(p,base/'历史'/(key+'_'+sha(p)[:10]+'.md'))
        print(n,key,status,warn,flush=True)
        doc(p,'\n'.join(hdr+['**'+status+'**','',*body,*warn]))
if __name__=='__main__':
    for i in sys.argv[1:]or list(latest):
        run(int(i))
    run_catalog()
