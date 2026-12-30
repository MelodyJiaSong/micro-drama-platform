from reedtail import *
import round as b, copy, functools
from tools import scene_board
from PIL import ImageOps
sp=b.shot_pack; reg=b.reg; pp=b.pp
z75=rd(fold('c34')/'_internal/lock75/decision.json')
assert sha(z75['source'])==z75['sha256'] and sha(b.photo('c34')['path'])==z75['artifacts'][b.photo('c34')['path']]
assert Path(b.photo('c1')['path']).name=='X48B_views.png'
assert Path(b.old['c1B_选角近照']['path']).name=='X48B.png'
def voice(n):
 if n=='赵灵儿':
  p=b.r.names[n]['screenTestAudio'];assert 'lock75' in p
  return dict(key='c34_赵灵儿_audio',role=n+'的声音',kind='audio',path=p)
 return b.voice(n)
def photo(k):
 if k=='c1B':return b.old['c1B_选角近照']
 if k=='ZL75':
  path=z75['source'];key,role=b.reg0['assets'].get(path,{'bindings':[['c34Z_灵儿近照','赵灵儿定妆近照']]})['bindings'][0]
  return dict(key=key,role=role,kind='image',path=path)
 return b.photo(k)
def refs(q,seq):
 ids=[]
 for k in q['refs']:
  if k=='c1':ids.extend(['c1B','c1'])
  elif k=='c34':ids.extend(['ZL75','c34'])
  else:ids.append(k)
 if 'c1'in ids and q['scene']>=32:
  for k in ['p30','p29']:
   if k not in ids:ids.append(k)
 rs=[photo(i) for i in ids]+[voice(n)for n in dict.fromkeys(t[0] for t in seq)]
 assert len(rs)==len(set(z['path']for z in rs))
 return rs
def lighting(s):
 return '余杭木门前，薄日暖灰。' if s==27 else '海岛大雨，青灰阴天，潮湿低云，不出现直晒日光。' if s<=33 else '逆光冷雾，嵌着珍珠色反光的莲池，远处压着暗云。' if s<=37 else '雨后柔和天光，桃花映在青碧泉水里，皮肤保留暖调。'if s<=41 else'灰青石墙、侧窗冷光和莲池反射，肤色自然温暖。'
def make(q,key,i=None):
 s=q['scene'];ns=[i] if i else list(range(q['start'],q['end']+1))
 d=q['duration'] if not i else max(4,math.ceil(rows[s][i-1]['end']-rows[s][i-1]['t']+.4))
 seq=[lines[s,k]for k in ns if (s,k)in lines]
 rs=refs(q,seq)
 tags='、'.join(chr(96)+z['key']+'=>@'+chr(96) for z in rs)
 note=q['story'] if i==None else q['notes'][i-q['start']]
 keys=q['refs']
 a=[key,'时长：%d秒'%d,'比例：16:9','参考：'+tags,'古装真人电影，实景自然曝光、真实湿润材质、克制的运动模糊和自然表演，不做游戏渲染。定妆仅约束人脸衣服，净景只定环境，动作、表情自然变化。'+lighting(s)]
 if 'c1'in keys:a.append('李逍遥为米衣束发青年，脸看选角近照，服装看三视图，眼下自然，灰布包挎在右胯。'+('左腰长刀出鞘后只由右手持握。' if s<34 else '左腰长刀始终入鞘，不拿在手上。'))
 if 'c34'in keys:a.append('赵灵儿为成年姑娘，脸看近照。'+('此时只穿完整高领白衣，树桩蓝衫与花簪都不在身上。只取眼眉或紧脸特写。'if s<=39 else '蓝色外衫长及膝下，白衣长袖高领，花簪已经戴好。'))
 if 34<=s<=37 and 'ill' not in keys:
  a.append('迷宫由厚实宽大的浮动荷叶、雨湿短石堤和柱列组成，水上无木屋。只出现本段明确提到的石武士，远望时隔水雾辨认轮廓，细节随靠近变清晰，已碎的不再出现。'+('破天锤完好。' if s<36 else '只有要打的灰石武士可能受损，白色观音始终完好。'if s==36 else '锤子折断后留在第六座台上。' if q['group']==1 else '他已丢下断锤，阵里没有石武士了。'))
 if 'ill'in keys:a[-1]=a[-1].replace(lighting(s),'婶婶回忆是木屋暖窗光，莲子镜头是莲池冷光。')
 a.append(q['cam']+'。'+note)
 if seq:
  a.append('同期普通话，仅以下对白，声音取对应角色的音色。目光落在交谈对象或动作目标，只有说话者对口型，听者先听再接话。')
  for k in ns:
   if (s,k)in lines:
    n,t=lines[s,k];a.append(('约%.1f秒 '%(rows[s][k-1]['t']-q['first']/24)if not i else '')+n+'：'+t)
 else:a.append('全段不说话，不做说话口型。')
 a.append('只留同期动作声与环境声，不加旁白、音乐、字幕、水印或标识。')
 g=dict(id=key,text='\n'.join(a),refs=rs)
 if i is None and s>=32:g.update(duration=d,shots=['ep1_s%d_st%d'%(s,k)for k in ns])
 issues=sp.model_problems(g,'seedance2.5');assert not issues,(key,issues)
 return g
def register(rr,jobs):
 for path,x in {x['path']:x for j in jobs for x in j['refs']}.items():
  f=R/path;assert f.is_file(),path
  if x['kind']=='audio':
   assert 'preview' not in path and ('lock75' in path or '/views/'in path)
   continue
  h=sha(f);assert h not in rr['review'] and not any(z in path for z in ['/shots/','/groups/','/previews/','board.png']),path
  if path not in rr['assets']:
   use='plate' if x['key'].startswith('bg')else'identity'
   dest=W/'samples'/h;(dest/'upload').mkdir(exist_ok=True,parents=True)
   if not(dest/f.name).exists():shutil.copy2(f,dest/f.name)
   dst=dest/sp.upload_copy(dest,dict(kind='image',file=f.name,tag='@图片1'))
   assert sha(dst)not in rr['review']
   rr['assets'][path]=dict(sha256=h,upload=sha(dst),use=use,bindings=[[x['key'],x['role']]])
   if use not in rr['allowed'].setdefault(h,[]):rr['allowed'][h].append(use)
  m=rr['assets'][path];assert m['sha256']==h and [x['key'],x['role']]in m['bindings'],(path,x,m)
def stage():
 fi=rd(E/'filming.json');p=copy.deepcopy(b.pa);rr=copy.deepcopy(b.reg0)
 target={};jobs=[];boards=[]
 for s,groups in cuts.items():
  n='s'+str(s);scene=next(z for z in fi['content']['scenes']if z['id']==n)
  ps=next(z for z in p['content']['scenes']if z['id']==n)
  if s>=32:
   assert groups[-1]['end']==len(rows[s])
   scene['shots']=[];scene['groups']=[];ps['groups']=[];ps['shots']=[]
   scene['time']='暴雨'if s<34 else '阴天将暮' if s<=37 else '雨后傍晚'
   if s in [32,33,35,37,39,43]:scene['purpose']={32:'未学剑法，第一次凭本能挡下突袭。',33:'观察卷藤蓄力，学会躲开再切断绷紧的藤。',35:'看准巨叶的停点，绕过短堤找到第二和第三尊。',37:'第六尊与锤同碎，回看走过的路才发现出口。',39:'为求药拿走外衫，意识到失礼，立刻归还并退远。',43:'药终于到手，她向往外面的世界，两人约好去逛庙会。'}[s]
  for q in groups:
   j=q['group'];l,h=q['start'],q['end']
   if s<32:
    index={(27,8):9,(31,2):2,(31,4):5}[s,l]
    key=f'ep1_{n}_st{index}';z=make(q,key)
    assert ps['shots'][index-1]['id']==key
    # An insert replaces a portion of a previously shot group; leave that full take and its original script in place.
    ps['shots'][index-1]=z;st=scene['shots'][index-1]
    st.update(point=rows[s][l-1]['title'].split(' · ',2)[-1],beats=q['notes'][0],action=q['story'],camera=q['cam'],blocking=q['story'],duration=(q['last']-q['first'])/24,lighting=lighting(s),dialogue=[],cast=['c1']if s==27 else [])
   else:
    key=f'ep1_{n}_g{j}';z=make(q,key);ps['groups'].append(z)
    scene['groups'].append(dict(id='g%d'%j,shots=['st%d'%x for x in range(l,h+1)]))
    boards.append((E/'scenes'/n/'groups'/('g%d'%j)/'board.png',[rows[s][x-1]['image'] for x in range(l,h+1)]))
    for k in range(l,h+1):
     shot=rows[s][k-1];act=q['notes'][k-l];ss=make(q,f'ep1_{n}_st{k}',k)
     dialog=[dict(speaker=lines[s,k][0],text=lines[s,k][1],direction='按同组调度面向对话者，等对方讲完再回应')] if (s,k)in lines else []
     scene['shots'].append(dict(id='st%d'%k,point=shot['title'].split(' · ',2)[-1],action=act,beats=act,camera=q['cam'],blocking=q['story'],duration=round(shot['end']-shot['t'],6),lighting=lighting(s),dialogue=dialog,background=scene['background'],cast=[x for x in q['refs']if x.startswith('c')]+(['c2']if 'ill'in q['refs']else [])))
     jobs.append(ss);ps['shots'].append(ss)
   jobs.append(z);target[key]=dict(**q,lines=[lines[s,k] for k in range(l,h+1)if(s,k)in lines])
  ps['source']=sp.scene_revision(scene,fi['source_revision'])
 register(rr,jobs)
 assert len(target)==34 and sum(len(q['lines'])for q in target.values())==30
 assert all('气疗'not in j['text']and '苹果'not in j['text']and '红果' not in j['text'] for j in jobs)
 assert [q['first']for q in list(target.values())[4:]]==[q['last']for q in list(target.values())[3:-1]]
 assert list(target.values())[-1]['last']==16960
 assert sha(v['video'])==v['sha256']
 for f,m in [(reg,rr),(E/'filming.json',fi),(pp,p)]:
  if not(W/'before'/f.name).exists(): (W/'before').mkdir(exist_ok=True);shutil.copy2(f,W/'before'/f.name)
  wr(W/'stage'/f.name,m)
 wr(W/'timeline.json',target);wr(W/'keys.json',list(target));wr(W/'jobs.json',[j['id']for j in jobs])
 print('preflight',len(target),len(jobs),sum(q['duration']for q in target.values()),'seconds',flush=True)
 if 'publish'not in sys.argv:return
 for f in [reg,E/'filming.json',pp]:
  assert sha(f) in (sha(W/'before'/f.name),sha(W/'stage'/f.name),sha(W/'round1'/f.name),sha(W/'round2'/f.name),sha(W/'round3'/f.name),sha(W/'round4'/f.name),sha(W/'round5'/f.name),sha(W/'round6'/f.name))or rd(f)==rd(W/'stage'/f.name),f
 for f in [reg,E/'filming.json',pp]:
  if rd(f)!=rd(W/'stage'/f.name):
   tmp=f.with_suffix('.island.next');shutil.copy2(W/'stage'/f.name,tmp);tmp.replace(f)
 for f,images in boards:
  if f.exists() and (W/'round1'/pp.name).exists():continue
  if f.exists()and not(W/'before'/rel(f)).exists():
   (W/'before'/rel(f)).parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,W/'before'/rel(f))
  nx,ny=scene_board.grid(len(images));pic=Image.new('RGB',(512*nx,288*ny),'#151a24')
  for j,path in enumerate(images):
   with Image.open(path) as art:pic.paste(ImageOps.contain(art.convert('RGB'),(512,288)),((j%nx)*512,(j//nx)*288))
  f.parent.mkdir(exist_ok=True,parents=True);pic.save(f)
 print('published',len(boards),flush=True)
if __name__=='__main__':stage()
