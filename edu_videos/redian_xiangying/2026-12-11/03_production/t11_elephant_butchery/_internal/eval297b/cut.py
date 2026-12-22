from pathlib import Path
import json, hashlib, subprocess, sys, shutil
from PIL import Image, ImageDraw, ImageFont
W=Path(__file__).resolve().parent
D=W.parents[1]
R=next(p for p in D.parents if (p/'AGENTS.md').is_file())
sys.path.insert(0,str(R))
from tools.production_checklist import VideoSubmissionGate
X=R/'.audit/adhoc_agents/2026-12-12/elephant-eval-correction/production_r1/tested_output'
O=D/'renders/exports/eval455_r1'
OUT=D/'renders/exports/eval297_r2/elephant.zh.s1.34s.mp4'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,obj): p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def ff(*args):
    subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-filter_complex_threads','1',*map(str,args)],cwd=W,check=True)
def build():
    VideoSubmissionGate.require(D)
    old=O/OUT.name
    assert sha(old)==read(D/'_internal/eval_cases/no_material_labels_v1/case.json')['source_video_sha256']
    assert not OUT.exists()
    OUT.parent.mkdir(exist_ok=True)
    shutil.copytree(D/'_internal/render_eval455_r1/fonts',W/'fonts',dirs_exist_ok=True)
    shutil.copyfile(O/'captions.s1.zh.ass',W/'captions.ass')
    clips=read(O/'timeline.json')['shots'][:7]
    assets={a['id']:Path(a['path']) for a in read(X.parent/'input/task.json')['inputs']['assets']}
    drone=D.parents[1]/'02_topic/t11_elephant_butchery/assets/source/01_bone_traces/Feary_AT2_Video_1.mp4'
    changes={
      'V01':{250:'260万年前',360:'',1242:'象尸约重 10 吨',1316:'根据模型估算，完整肢骨未保存',1730:'David R. Braun · CC BY-SA 4.0'},
      'V02':{142:'象骨旁的数百件石器',1730:'David Feary · CC BY-SA 4.0'},
      'V03':{1215:'',1730:''},
      'V04':{1180:'',1235:'',1290:'只拼回了一部分',1730:'Braun et al., Nature 2026 · CC BY 4.0'},
      'V05':{1320:'',1730:''},
      'V06':{250:'研究者认为，这些细痕来自石器切割',1235:'看右下角的细痕',1320:'比例尺  5 cm 和 2 mm',1730:'Jessica Thompson · CC BY-SA 4.0',1767:'结论仅针对这根肋骨'},
      'V07':{142:'石片能切，肋骨有痕',1730:'肋骨  Braun et al., Nature 2026 · CC BY 4.0',1767:'石器  Niguss Baraki · CC BY-SA 4.0',1804:'骨痕  Jessica Thompson · CC BY-SA 4.0'}}
    states=[]
    files=[]
    for scene,clip in zip(read(X/'composition.json')[:7],clips,strict=True):
        k=scene['shot']
        assert clip['shot']==k
        motion=clip['motion']
        stages=motion['stages'] if isinstance(motion,dict) else [dict(state='static',t=clip['t'],end=clip['end'])]
        for stage in stages:
            name=k+'_'+stage['state']
            n=round((stage['end']-stage['t'])*24)
            frame=Image.new('RGB',tuple(scene['canvas']),scene['background'])
            pen=ImageDraw.Draw(frame)
            layers=[]
            for i,op in enumerate(scene['layers_in_paint_order']):
                if k=='V03' and stage['state']=='core_only' and i in (5,6,7,8,10,11,12,13): continue
                if k=='V03' and stage['state']=='flake_neutral_edge' and i in (6,11,12,13): continue
                if k=='V05' and stage['state']=='flake_neutral_edge' and i>=4 and i<=8 and i!=5: continue
                if k=='V01' and op['operation'] in ('line','polygon'):
                    continue
                action=op['operation']
                if action=='image':
                    x,y,w,h=op['placement_px']
                    if k!='V02':
                        src=Image.open(assets[op['source_id']]).convert('RGB').crop(tuple(op['crop_px']))
                        frame.paste(src.resize((w,h),Image.Resampling.LANCZOS),(x,y))
                    layers.append(op)
                    continue
                args=op['args'].copy()
                kw=op['kwargs'].copy()
                if action=='multiline_text':
                    x0,y0=args[0]
                    s={250:'',**changes[k]}.get(y0,args[1])
                    if not s: continue
                    if k=='V01' and s in ['石器','肋骨']:
                        import math
                        x0,y0,point=(183,863,(387,869)) if s=='石器' else (825,996,(693,999))
                        origin=(x0+97 if s=='石器' else x0-13,y0+30)
                        angle=math.atan2(point[1]-origin[1],point[0]-origin[0])
                        tip=[point]+[(point[0]-19*math.cos(angle+a),point[1]-19*math.sin(angle+a)) for a in [-.53,.53]]
                        box=(x0-15,y0-6,x0+99,y0+59)
                        for fn,pts,props in [('line',[origin,point],dict(fill='#10272B',width=11)),('line',[origin,point],dict(fill='#F6B85C',width=6)),('polygon',tip,dict(fill='#F6B85C',outline='#10272B',width=2)),('rounded_rectangle',box,dict(fill='#10272B',radius=11))]:
                            getattr(pen,fn)(pts,**props)
                            layers.append(dict(operation=fn,points=pts,style=props))
                        args[0]=[x0,y0]
                    f=kw['font']
                    size=f['size']
                    if k=='V01' and y0==250: size=54
                    if k in ['V03','V05'] and y0==1767: args[0]=[64,1730]
                    if k=='V04' and y0==1290: args[0]=[64,1190]; size=42
                    kw['font']=ImageFont.truetype(str(W/'fonts'/Path(f['path']).name),size)
                    assert pen.textlength(s,font=kw['font'])+x0<=1040,(k,s)
                    args[1]=s
                    layers.append(dict(text=s,xy=args[0],size=size))
                else:
                    if action in ('polygon','line'): args[0]=list(map(tuple,args[0]))
                    layers.append(op)
                getattr(pen,action)(*args,**kw)
            states.append(dict(shot=k,start=round(stage['t']*24),end=round(stage['end']*24),layers=layers))
            base=W/(name+'.png')
            frame.save(base)
            output=W/(name+'.mp4')
            files.append(output)
            args=['-loop',1,'-framerate',24,'-i',base]
            if k=='V02':
                args+=['-ss',5,'-i',drone,'-filter_complex',f'[1:v]trim=duration=6,setpts=PTS-STARTPTS,fps=24,scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x10272B,setsar=1[drone];[0:v][drone]overlay={x}:{y}:shortest=1,format=yuv420p[v]','-map','[v]']
            tmp=W/(name+'.tmp.mp4')
            if k!='V01' and not output.exists():
                previous=W.with_name('eval297')/output.name
                assert sha(previous)==read(previous.parent/'inputs.json')[str(previous.relative_to(R))]
                shutil.copyfile(previous,output)
            if not output.exists():
                ff(*args,'-an','-frames:v',n,'-c:v','libx264','-threads',4,'-preset','fast','-crf',14,'-pix_fmt','yuv420p','-r',24,tmp)
                tmp.rename(output)
            assert int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(output)]))==n
            print(name,n,flush=True)
    save(W/'layers.json',states)
    (W/'clips.txt').write_text(''.join(f"file '{p.name}'\n" for p in files),encoding='utf8')
    ff('-f','concat','-safe',0,'-i','clips.txt','-i',old,'-map','0:v','-map','1:a','-vf','ass=captions.ass:fontsdir=fonts','-c:v','libx264','-threads',5,'-preset','medium','-crf',17,'-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','final.tmp.mp4')
    (W/'final.tmp.mp4').rename(OUT)
    save(W/'inputs.json',{str(p.relative_to(R)):sha(p) for p in [Path(__file__),old,O/'timeline.json',X/'composition.json',W/'captions.ass',W/'layers.json',drone,*assets.values(),*files,OUT]})
if __name__=='__main__': build()
