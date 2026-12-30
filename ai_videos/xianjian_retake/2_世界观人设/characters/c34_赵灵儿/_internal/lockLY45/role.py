from asset import *
from tools import character_sheet
vdir=li/'赵灵儿人物卡_LY45'
stand=p/'arc_v4_cast/linger15'
former=li/'赵灵儿表情对照第七轮/ZL75.png'
roles=li/'赵灵儿人物卡_LY40与LY31'
original_voice=prev/(role+'_ZL75.mp3')
def crop(f,dim,z):
 a,b,x,y=dim;z.parent.mkdir(exist_ok=True,parents=True)
 ff('-i',f,'-vf',f'crop={a}:{b}:{x}:{y}:exact=1','-frames:v',1,z)
def prepare():
 folder=w/'views';folder.mkdir(exist_ok=True)
 with Image.open(w/'full.png') as pic:width,height=pic.size
 print(width,height)
 for j,k in enumerate(['front','side','back']):
  crop(w/'full.png',[width//3,height,j*width//3,0],folder/view(k).name)
  crop(src,[724,724,j*724,0],w/'card'/(['A01','A04','A05'][j]+'.png'))
 meta=character_sheet.compose(folder,role);save(w/'angles.json',meta)
 assert all(v['sha256']==sha(folder/view(v['role']).name)for v in meta['sources'])
 for k in ['front','side','back','views']:promote(folder/view(k).name,view(k))
 promote(view('front'),li/(role+'.png'))
 promote(src,vdir/'LY45.png')
 promote(w/'portrait.png',vdir/'portrait.png')
 promote(sheet,vdir/'F01.png')
 for k in ['A01','A04','A05']:promote(w/'card'/(k+'.png'),vdir/(k+'.png'))
 for k in ['LY40','LY31']:promote(roles/(k+'.png'),vdir/(k+'.png'))
 save(w/'decision.json',dict(selected='LY45',source=rel(src),character=role,sha256=sha(src),decision='用户选定 LY45，更新人物卡、视图、故事板、预览与图片参考。沿用原声。',time=ts(),artifacts={rel(f):sha(f)for f in [sheet,view('front'),view('side'),view('back'),li/(role+'.png'),src,portrait]}))
def register():
 rr=ep/'_internal/reference_use.json'
 def apply(m):
  for image,origin in [(src,former),(sheet,sheet)]:
   h=sha(image);sample=w/'sample'/h
   (sample/'upload').mkdir(exist_ok=True,parents=True)
   shutil.copy2(image,sample/image.name)
   rec=dict(file=image.name,tag='@图片1',kind='image')
   u=sample/shot_pack.upload_copy(sample,rec);v=sha(u)
   assert h not in m['review']and v not in m['review']
   r=copy.deepcopy(m['assets'][rel(origin)]);assert r['use']=='identity'
   r.update(sha256=h,upload=v);m['assets'][rel(image)]=r
   if 'identity'not in m['allowed'].setdefault(h,[]):m['allowed'][h].append('identity')
  for k in chosen:
   if get(k).exists():m['review'][sha(get(k))]=rel(get(k))
 updateobj(rr,apply)
def bind():
 changes=[]
 def apply(m):
  for s in m['content']['scenes']:
   for item in s['groups']+s['shots']:
    for r in item.get('refs',[]):
     if r.get('path')==rel(former):
      assert r['kind']=='image' and '灵儿' in r['key']
      r['path']=rel(src);changes.append(item['id'])
  assert rel(former)not in str(m)
  if changes:m['approved_revision']=None
 updateobj(pp,apply)
 print('images',len(changes))
 if changes:save(w/'packs.json',changes)
def cast():
 promote(src,casting/'v10/LY45.png')
 for f in [casting/'index.json',casting/'v10/_internal/index.json']:
  def apply(x):
   r=next(v for v in x['roles']if v['character']==role)
   r['caption']='定版 LY45 · 正面与双侧面'
   r['options']=[v for v in r['options'] if v['code']!='LY45']
   for v in r['options']:
    if v['code']=='ZL75':v.update(trait='前版 · 晴光',note='保留旧试镜供比较。')
   r['options'].insert(0,dict(code='LY45',trait='已选 · 仙灵岛',note='白珠花、浅蓝飘带与水滴玉坠。浅笑看 LY31，开怀看 LY40。',sha256=sha(src)))
  updateobj(f,apply)
 promote(w/'decision.json',casting/'selected/LY45/selection.json')
 updateobj(nav,lambda b:b['casting']['c34'].update(label='赵灵儿 · 已定 LY45 · 历次选角'))
if __name__=='__main__':
 for k in sys.argv[1:]:dict(prepare=prepare,register=register,bind=bind,cast=cast)[k]()
def setcard(t,shots=False):
 t['summary']='LY45 · 仙灵岛少宫主。眉眼清亮，鼻尖微翘。半披双髻配白珠花、浅蓝飘带和水滴玉坠，白交领宽袖、靛蓝短比甲，浅蓝腰绦系在身前。'
 t['evidence']='她先看一眼来人，才决定要不要笑。听见逍遥也自幼失去双亲，眼里的警惕慢慢散去。报上名字时，笑先到了眼睛里。问完「你呢」，停一下，等他接话。'
 if t.get('audition'):t['audition']['label']='历史试镜 · ZL75 旧造型（仅供原声对照）'
 face=[ref(vdir/(id+'.png'),label)for id,label in [('A01','正面'),('A04','朝左侧面'),('A05','朝右侧面')]]
 views=[ref(view(k),v) for k,v in zip(('front','side','back'),('全身正面','全身侧面','全身背面'))]
 t['images']=[ref(src,'LY45 · 正面与双侧面'),ref(vdir/'portrait.png','半身定妆'),ref(sheet,'全身定妆')]+views
 labs=read(w.parent/'card_LY40/brief.json')
 def section(name,ids):
  return dict(label=name,pictures=[ref(vdir/(i+'.png'),labs[i][0]if i in labs else {'LY31':'浅笑 · LY31','LY40':'开怀 · LY40'}[i])for i in ids if (vdir/(i+'.png')).exists()])
 seq=[section('八个角度',['A01','A02','A03','A04','A05','A06','A07','A08']),section('九种表情',['LY40','LY31','E03','E04','E05','E06','E07','E08','E09']),dict(label='全身定妆',pictures=views)]
 keep=[g for g in t['studies']['groups'] if g['label']not in ('六个角度','六种表情','全身定妆','八个角度','九种表情')]
 t['studies']=dict(title='赵灵儿 · LY45',note='按 LY45 正面与双侧面定妆。笑容参考 LY40 和 LY31。旧版转身视频只保留作原声记录。',groups=seq+keep)
def article(html,web):
 s=html.replace('_arc_v6','_arc_v7').replace('cast_v6.zip','cast_v7.zip')
 i=s.index('<article id="c34"');j=s.index('</article>',i)
 r=s[i:j]
 address=lambda f:media(f)if web else 'c34/'+f.name
 episodes=''.join(f'<a href="{host+link(n)}" target="_blank">EP{n:02}</a>'for n in range(3,11))if web else ''
 dest='http://127.0.0.1:8779/linger15/' if web else address(portrait)
 r=r.split('>')[0]+f'><section><small>C34　LY45 · 定版</small><h2>赵灵儿 <em>69 句</em></h2><nav>{episodes}</nav><nav><a href="{dest}" target="_blank">定妆卡</a><a href="{address(src)}" target="_blank">正面与双侧面</a><a href="{address(sheet)}" target="_blank">全身三视图</a><a href="{address(movie)}" target="_blank">旧版转身试镜</a></nav><a href="{address(sheet)}" target="_blank"><img style="width:100%" src="{address(sheet)}" alt="赵灵儿全身正侧背"></a><p>沿用旧版试镜原声，造型以 LY45 为准。</p></section><img style="width:100%;object-fit:contain" src="{address(portrait)}" alt="LY45 定妆">'
 return s[:i]+r+s[j:]

