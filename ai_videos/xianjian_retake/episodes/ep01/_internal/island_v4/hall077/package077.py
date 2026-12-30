from pathlib import Path
import sys,json,hashlib,copy,shutil,subprocess as sp
from PIL import Image
from tools.preview_handoff import check
E=Path('ai_videos/xianjian_retake/episodes/ep01')
P=E/'previews'
D=E/'_internal/island_v4/hall077'
F=P/'ep01_hall077'
J=P/'ep01_hall077_join'
R=F/'_internal'
U=R/'HallMatch01'/'upload'
U.mkdir(exist_ok=True,parents=True)
J.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_bytes())
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ff(*a):sp.run(['ffmpeg','-nostdin','-y','-v','error','-threads','4',*map(str,a)],check=True)
def snap(v,k,p):ff('-ss',f'{k/24:.9f}','-i',v,'-frames:v','1','-q:v',2,p)
def nav(label,p,stamp,extra=''):return dict(label=label,href='/episode-preview?path='+p.as_posix()+'&v='+stamp[:12]+extra)
old=read(P/'ep01_hall076_cut/preview.json')
src=Path(old['video'])
assert sha(src)==old['sha256']
q=read(P/'ep01_hall074/preview.json')
g=q['seedance']['groups'][0]
v=R/'preview.mp4'
c=R/'context.mp4'
motion=D/'position.mp4'
if 'encode' in sys.argv:
 for frames,out in [('map',motion),('frames',D/'trial.mp4')]:
  assert len(list((D/frames).glob('*.png')))==216
  ff('-framerate',24,'-start_number',1,'-i',D/frames/'%04d.png','-frames:v',216,'-an','-c:v','libx264','-crf',14,'-pix_fmt','yuv420p','-threads',6,'-movflags','+faststart',out)
 ff('-ss',f'{3272/24:.9f}','-i',src,'-i',D/'trial.mp4','-map','1:v','-map','0:a','-c:v','copy','-af','atrim=end_sample=432000,asetpts=PTS-STARTPTS','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',9,v)
 ff('-ss',f'{3224/24:.9f}','-t','13.2','-i',src,'-i',D/'trial.mp4','-filter_complex','[0:v]split=2[x][y];[x]trim=end_frame=48,setpts=PTS-STARTPTS[a];[y]trim=start_frame=264:end_frame=312,setpts=PTS-STARTPTS[b];[a][1:v][b]concat=n=3:v=1:a=0[v];[0:a]atrim=end_sample=624000,asetpts=PTS-STARTPTS[aud]','-map','[v]','-map','[aud]','-c:v','libx264','-crf',13,'-threads',6,'-c:a','aac','-b:a','256k','-movflags','+faststart',c)
 ff('-i',v,'-vn','-c:a','copy',R/'screen.m4a')
 ff('-ss',f'{3488/24:.9f}','-i',src,'-frames:v',1,D/'handoff.png')
refs=g['inputs']
for idx,ref in enumerate(refs):
 path=Path(ref['path'])
 if idx==0:
  path=D/'open.png';ref.update(name='客栈东廊 · 迎客机位',role='场景主图 · 只取长廊、左栏楼梯、廊尾花瓶、右侧客房的透视与开门位置')
 elif idx==7:
  path=D/'handoff.png';ref.update(name='转身接点 · 076 第 3488 帧',role='接戏参考 · 只取末拍人物朝向、相对位置和合拢的门，不作起幅')
 elif idx==8:path=motion
 else:assert sha(path)==ref['sha256']
 target=U/Path(ref['path']).with_suffix(path.suffix).name
 shutil.copyfile(path,target);ref.update(path=target.as_posix(),sha256=sha(target),bytes=target.stat().st_size)
 if ref['kind']=='image':ref['width'],ref['height']=Image.open(target).size
layout=D/'hall.blend'
g['space'].update(layout=layout.as_posix(),sha256=sha(layout))
g['space']['master'].update(view='East.077',views={'East.077':refs[0]['sha256']},layoutSha256=sha(layout),anchors=['左侧天井木栏','左后梯口','廊尾花架白瓶','右侧红漆门列'])
g.update(id='HallMatch01',title='东廊迎客 · 长廊接回原镜',prefix="""真人古装电影，清晨余杭客栈二楼。固定机位中广景，16:9，九秒一个连续镜头。全程按@图片1的机位、光色和建筑拍。左侧木栏外通天井，栏后有楼梯，长廊尽头小几上有白瓶。右侧一排红漆格门，首领身后这间开着。不得缩短走廊、封墙或移动门柱。@图片8是紧接本镜的下一帧，仅供末拍接戏，不能用作起幅。@视频1只取五人相对位置、进门先后和遮挡，不照搬人偶形体、动作或布景材质。
起幅左侧是右肩搭白店巾@图片7的李逍遥@图片2。他右边的婶婶@图片3说话用@音频1。稍远处青衣随从@图片6，稍近处蓝巾随从@图片5，右前方黑衣首领@图片4。""")
updates={2:'蓝巾侧身先进右侧客房，青衣等他让开才跟进去。两人都跨过门槛，首领转头目送。婶婶回身看逍遥，他低头听。',3:'青衣从里面轻带上门。婶婶说“逍遥”时，首领回头听她交代，随手势短暂垂眼。逍遥轻轻点头。',4:'婶婶说完“酒菜”向画面右后方转身，尚未走远。逍遥抬眼看向首领，首领双臂垂下，肩放松，平视逍遥，尚未开口。末拍接@图片8，三人位置和廊尾不变。'}
for i,(item,shot) in enumerate(zip(q['items'],g['shots'])):
 if i in updates:
  item['detail']=updates[i]
  pos=shot['staging']['positions']
  shot['text']=shot['text'].split(pos)[0]+pos+item['detail']
 st=R/(item['shot']+'.jpg')
 snap(v,round(24*item['photoAt']),st);item.update(image=st.as_posix(),badge='077 走位预演',key=item['shot'],shot=f'st{i+3}',title=f'S2 · st{i+3} · '+item['title'])
prompt=U.parent/'prompt.txt'
prompt.write_bytes('\n'.join([g['prefix'],*[s['text'] for s in g['shots']],g['suffix']]).encode('utf8'))
g.update(promptPath=prompt.as_posix(),promptSha256=sha(prompt))
q.update(title='客栈东廊 · 迎客与转身',tagline='077 · 三维走位预演 · 沿用 076 音轨 · 未出片',video=v.as_posix(),sha256=sha(v),version=F.name)
q['seedance']['cutSha256']=sha(v)
compare=nav('对照 076 接点',P/'ep01_hall076_cut',old['sha256'],'&scene=s2&shot=st7')
q['navigation']=[nav('看前后衔接',J,sha(c)),compare,dict(label='本场复盘',href='/video-review/scenes/xianjian_retake/ep01/s2')]
print(check(q,spatial=True));save(F/'preview.json',q)
qq=copy.deepcopy(q);qq.pop('video');qq['audio']=(R/'screen.m4a').as_posix();qq['sha256']=qq['seedance']['cutSha256']=sha(qq['audio'])
for i,row in enumerate(qq['items']):
 row.pop('referenceUse');row.update(video=refs[8]['path'],videoStart=row['t'],videoEnd=row['end'])
 st=R/f'pos{i}.jpg';snap(motion,round(24*row['photoAt']),st);row['image']=st.as_posix()
qq['cues']=read(P/'ep01_hall074/audio_preview.json')['cues']
print(check(qq,spatial=True));save(F/'audio_preview.json',qq)
items=copy.deepcopy(q['items'])
for item in items:
 for k in ('t','end','photoAt'):item[k]+=2
for n,a,b in [(2,0,48),(7,264,296),(8,296,312)]:
 item=copy.deepcopy(next(x for x in old['items'] if x['shot']==f's2_st{n}'))
 st=R/f'join{n}.jpg';k=(a+b)//2;snap(c,k,st)
 item.update(t=a/24,end=b/24,photoAt=k/24,image=st.as_posix(),badge='保留镜头',detail='076 整集相邻原镜，核对交接。',note='保持原声与时间。')
 item.update(key=item['shot'],shot=f'st{n}')
 if n==7:item.update(key='s2_st7_tail',title='S2 · st7 后半 · 转身走远',subtitle='')
 if n==8:item['subtitle']='小二。'
 items.insert(0 if n==2 else len(items),item)
assert all(abs(x['end']-y['t'])<.0001 for x,y in zip(items,items[1:]))
join=dict(title='第 1 集 · 东廊转身接戏',tagline='077 · 前后各两秒为保留原片，中间九秒为三维预演 · 第 11 秒接回原片',lang='zh',video=c.as_posix(),sha256=sha(c),duration=13,items=items,chapters=q['chapters'],navigation=[nav('九秒预演与拍摄资料',F,q['sha256']),*q['navigation'][1:]],version=J.name)
save(J/'preview.json',join)
print(sha(v),sha(c),sha(prompt))
