from direction import *
import copy, functools
sys.path.insert(0,str(I.parent/'market_review/recut'))
import river11 as r
ep,pp,reg,root=E,r.pp,r.reg,R
shot_pack,pack6,back6,read,save=r.shot_pack,r.pack6,r.back6,r.read,r.save
finger=functools.lru_cache(None)(sha)
pa=read(pp);reg0=read(reg)
idx=read(I/'index.json')
old={z['key']:z for s in pa['content']['scenes'][:18]for g in s['groups']for z in g['refs']}
def photo(k):
 if k in idx:f=Path(idx[k]['path']);assert finger(f)==idx[k]['sha256']
 elif k.startswith('c') and k[1:].isdigit():
  if k=='c2':return photo('ill')
  if k=='c34':f=fold(k)/'views/c34_赵灵儿_views.png'
  elif fold(k).name in old:return old[fold(k).name]
  else:f=fold(k)/'views'/(fold(k).name+'_views.png')
 else:f=img(k)
 path=rel(f)
 if path in reg0['assets']:key,role=reg0['assets'][path]['bindings'][0]
 elif k=='ill':key,role='c2_李大娘病中','李大娘病中素服三视图'
 elif k.startswith('c')and k[1:].isdigit():key,role=fold(k).name,fold(k).name.split('_')[1]+'三视图'
 elif k.startswith('p') and k[1:].isdigit():key,role=fold(k).name,'道具净图'
 else:key,role=('bg'+k if k.isnumeric()else 'bgI'+k)+'_'+f.stem,'场景净景'
 return dict(key=key,role=role,path=path,kind='image')
def voice(n):
 k=cast[n];name=fold(k).name+'_audio'
 if name in old:return old[name]
 path=rel(fold(k)/'views/c34_赵灵儿_audio.mp3') if k=='c34' else r.names[n]['screenTestAudio']
 return dict(key=name,role=n+'的声音',kind='audio',path=path)
battle='act' in sys.argv;w11=I/('battle' if battle else 'drama');w11.mkdir(exist_ok=True)
scope3=[k for k in G if (32<=k<=37)==battle]
shotmap={(int(i['chapter'][1:]),int(i['shot'][2:])):i for i in O['items']}
cast={i['who']:i['castId'] for i in O['cues'] if i.get('castId')}
words={(int(i['chapter'][1:]),int(i['shot'][2:])):(i['who'],i['text'])for i in O['cues'] if i.get('castId')}
assert len(words)==sum(1 for i in O['cues']if i.get('castId'))
D=[];axis={};act={};order={}
for s in scope3:
 l=1
 for j,(h,ids,d) in enumerate(G[s],1):
  dur=max(4,math.ceil(shotmap[s,h]['end']-shotmap[s,l]['t']+.52));assert dur<=30
  D.append((s,j,l,h,dur))
  if s==24:ids[0]='sick3'
  if s==30 and j==2:ids[1]='dock3'
  if s==31 and j==1:ids[1]='tide1'
  if s==28 and j==1:ids.append('p30')
  if s in (38,39,40) and j==1:ids.insert(1,'peach3')
  if s==40 and j==2:ids.insert(1,'peach1')
  if s==41:ids.insert(1,'garden1')
  if s==23 and j==1:d=d.replace('先让责问落在病人身上','先拍病人，画外是大夫对着刚回来的青年的责问')
  if s==25 and j==2:d='接上场从半开的房门传出的求药打算，蓝巾人看向屋门，再悄声招呼同伴。'+d
  if s==26:d=d.replace('左柱外侧是空矮凳','首领的身影一直遮住左柱旁的凳面，最后他从身后拿出锤与纸包，视线引向凳面')
  if s==27 and j==1:d='开头首领顺势把裹着纸包的铁锤放到木凳，纸包从锤边展开放稳。'+d
  if s==31 and j==2:d=d.replace('一条乌篷船刚系在右后短栈桥','全景交代岸线，短栈桥从右向左伸到船头，乌篷船在画左，缆绳系在身后栈桥上')
  if s==37:d+='最后石路通向两根高出水面的独立石柱，如一道敞开的水门，外接大海。这是整座岛屿的阵门。'
  if s==39:d=d.replace("无人再回答，树叶顺水漂走。","无人再回答。")+"他走远后又不安地唤她，脚步刚停便试探着偏过头去，余光往树后瞥。电光先在他脚边的落叶上照出白色。"
  if s==40 and j==1:d='接青年不守诺想要回头的瞬间，雷声震住他。'+d
  if s==40 and j==1:d+='她先在十丈外现身，从石径上疾步走过来，始终能看清她接近的方向。'
  if s==43 and j==1:
   d='开头从逍遥望去的方向接，灵儿从丹室侧门向池边的他招手，他起身跟她跨过门槛。再从门内跟到药案。'+d
   ids.insert(1,'spring2')
  if s==41:
   d+='青年以为她怕冒犯观音，要向石像合掌。她立刻摇头阻止，示意不用拜。他放下手困惑地望她。切到两人近景，石像离画，她小声解释自己真正怕的是谁。“是我姥姥”重音在“我”，眼神始终对青年，随后才警觉地望向空荡荡的来路，怕姥姥回来看见。全程不出现墓、牌位、姥姥或其他人物。镜头随后跟两人一前一后穿过宫门进入室内青石池厅，见屋顶侧窗与石池，到了室内姑娘才向身边矮池示意他稍候，自己先侧身穿过内门进隔壁丹室取药。他在池厅内望着她去。'
   ids.insert(2,'spring2')
  if s==38:
   d='连贯跟拍，起于断锤后显出的石路，逍遥从阵外莲池一侧走上石路，从两根高出水面的独立石柱之间穿过，走到阵门内侧的桃林。回望双柱之外是莲海和远海。'+d
   ids.insert(1,'maze2')
  if s==43 and j==2:
   d+='少女说这道门时，透过身边窗格切到她目光所及的远景：莲池外沿，两根孤立高石柱间是逍遥进来时穿过的水上阵门，往外就是茫茫海面。她指的是离开这座岛的出口。切回她向往外面世界的眼睛。不可拍成丹室门或宫墙门洞。'
   ids.insert(1,'maze2')
  if s==39:d+='画外女声来自树后，姑娘的每一句都不许由青年对嘴。'
  if s==27 and j==2:d+='吞药后门柱后露出随行的入鞘佩刀，他拎起行囊时也带走它。';ids.append('p29')
  if 28<=s<=31 and 'c1'in ids or s>=38 and 'c1'in ids:d+='行囊带挂左肩，入鞘长刀随包固定在左腰。';ids+=['p29']
  if 32<=s<=37:d+='白模只定重心、动作、相机和击打时刻，手、表情、衣袂及细节依真人规律自由完成，不出现模型或人偶。'
  axis[s,j]=d.split('。')[0]+'。';act[s,j]=d;order[s,j]=ids;l=h+1
def job(s,j,l,h,dur,group=True):
 key='ep1_s%d_'%s+('g%d'%j if group else 'st%d'%l)
 seq=[words[s,i]for i in range(l,h+1)if (s,i)in words]
 ids=order[s,j];rs=[]
 for k in ids:
  if k=='c1':rs.append(old['c1B_选角近照'])
  rs.append(photo(k))
 rs.extend(voice(n)for n in dict.fromkeys(a for a,b in seq))
 if group and battle:
  mv=I/'motion'/(key+'.mp4');assert read(I/'motion/decision.json')['approved'][key]==sha(mv)
  rs.append(dict(key='m3_'+key,role='动作走位',kind='video',path=rel(mv)))
 tags='、'.join(chr(96)+z['key']+'=>@'+chr(96)for z in rs)
 script=act[s,j]if group else axis[s,j]+shotmap[s,l]['detail']
 color='余杭薄日，低饱和暖木与透亮的青灰阴影。' if s<30 else '海风骤起，阴云下的青灰水面，天光穿云。' if s<=31 else '实景山林，湿润的青苔和薄雾，天光从树叶间漏下，皮肤保留暖色。'if s<=40 else'莲池和灰青石墙，透窗日光，在白衣与肤色上保留柔和的暖调。'
 hero='男主采用选角近照的脸及三视图的米衣和高束发，眼下无红晕。'if 'c1'in ids else ''
 lines='自然普通话，声样仅定本人音色。每句只说一次，先听完再接话，只有发声者对口型。按下列顺序说：'if seq else'全段无台词，只有自然环境和动作声。'
 if s==41 and group:script='前七秒广角过桥，中间交谈，最后五秒跟入室内，船不入镜。'+script
 brief='\n'.join([key,'时长：%d秒'%dur,'比例：16:9','参考：'+tags,'古装仙侠真人电影，真实自然光、镜头景深、材质与运动模糊，避免游戏渲染感。'+color+hero,'定妆只定长相服色。人物自然呼吸，视线落在交谈对象或动作目标，听者有细小反应。沿轴线同侧切换景别，由视线和动作带动，不看镜头。','调度：'+script,lines,*[n+'：'+t for n,t in seq],'只保留同期声，不加配乐、解说、字幕、题字、标识或水印。'])
 g=dict(id=key,text=brief,refs=rs)
 if group:g.update(duration=dur,shots=['ep1_s%d_st%d'%(s,k)for k in range(l,h+1)])
 bugs=shot_pack.model_problems(g,'seedance2.5');assert not bugs,(key,bugs)
 return g

def compile11():
 fi=read(ep/'filming.json');p=copy.deepcopy(pa);rr=copy.deepcopy(reg0)
 keys=[];timing={};allj=[]
 for s in scope3:
  n='s'+str(s);scene=next(i for i in fi['content']['scenes']if i['id']==n)
  sh=[];gs=[];scene['groups']=[]
  for k,j,l,h,dur in D:
   if k!=s:continue
   g=job(s,j,l,h,dur);keys.append(g['id']);gs.append(g)
   timing[g['id']]=dict(shots=['st%d'%z for z in range(l,h+1)],seconds=dur,story=act[s,j],lines=[words[s,i]for i in range(l,h+1)if (s,i)in words])
   scene['groups'].append(dict(id='g%d'%j,shots=timing[g['id']]['shots']))
   for i in range(l,h+1):
    orig=shotmap[s,i];st=scene['shots'][i-1];assert st['id']=='st%d'%i
    a=orig['detail']
    if (s,i)==(41,5):a='灵儿紧张地回望空荡的来路，拉开距离示意他进门。二人进室内石池厅，她示意稍候，独自去丹室。'
    st.update(action=a,beats=a,point=orig['title'].split(' · ',1)[1],blocking=axis[s,j],duration=round(orig['end']-orig['t'],5),dialogue=[dict(speaker=words[s,i][0],text=words[s,i][1],direction='望向正在交谈的人') ] if (s,i)in words else [])
    sh.append(job(s,j,i,i,max(4,math.ceil(st['duration']+.4)),False))
  ps=dict(id=n,source=shot_pack.scene_revision(scene,fi['source_revision']),groups=gs,shots=sh)
  existing=next((z for z in p['content']['scenes']if z['id']==n),None)
  if existing:
   if existing!=ps:
    assert not battle and n in ('s38','s25','s26','s27','s31','s39','s40','s41','s43') and not (w11/'ledger').exists()
    for g in existing['groups']:assert sha(pack6(g['id'])/'manifest.json')==read(w11/'round7a/cold.json')['packs'][g['id']]
    existing.clear();existing.update(ps)
  else:p['content']['scenes'].append(ps)
  allj+=gs+sh
 for z in allj:
  for x in z['refs']:
   path=x['path'];f=root/path;assert f.exists(),path
   if x['kind']!='image':continue
   h=finger(f);assert h not in rr['review'],path
   if path not in rr['assets']:
    use='plate' if x['key'].startswith('bg')else'identity'
    dest=w11/'samples'/h;(dest/'upload').mkdir(exist_ok=True,parents=True)
    if not(dest/f.name).exists():shutil.copy2(f,dest/f.name)
    dst=dest/shot_pack.upload_copy(dest,dict(kind='image',file=f.name,tag='@图片1'))
    assert sha(dst)not in rr['review']
    rr['assets'][path]=dict(sha256=h,upload=sha(dst),use=use,bindings=[[x['key'],x['role']]])
    rr['allowed'].setdefault(h,[])
    if use not in rr['allowed'][h]:rr['allowed'][h].append(use)
   m=rr['assets'][path];assert m['sha256']==h and [x['key'],x['role']]in m['bindings'],path
 save(w11/'keys.json',keys);save(w11/'timeline.json',timing)
 for f,z in [(reg,rr),(ep/'filming.json',fi),(pp,p)]:
  bak=back6(w11 if battle else w11/"round7b",f);assert sha(f)==sha(bak)or read(f)==z,f
  if read(f)!=z:save(f,z)
 print('compiled',len(allj),keys,flush=True)
 for z in allj:
  if battle or z['id'].split('_')[1]in ('s39','s40','s41','s43'):assert shot_pack.run(ep,z['id'],True,True)==0,z['id']
 shots,problem=shot_pack.episode_problems(ep);assert not problem
 for x in allj:
  z=next(y for y in shots if y['id']==x['id'])
  assert not z.get('stale') and shot_pack.state(pack6(z['id']),z)=='ok',(z['id'],z.get('stale'))
  assert not r.reference_use.inspect_pack(root,ep,pack6(z['id']),read(pack6(z['id'])/'manifest.json')),z['id']
 print('verified',len(allj),flush=True)
if __name__=='__main__':compile11()