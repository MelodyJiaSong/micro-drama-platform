from prep import *
from tools import reference_use
import copy
swordpic=z/'stage_prop.png'
story=ep/'story.json'
md=ep/'木头剑.md'
sd,fd,pd,bd,policy=[origin_doc(x) for x in [story,filming,pp,bp,reg]]
s=pd['content']['scenes'][0];fs=fd['content']['scenes'][0]
d={j['id'].split('_')[-1]:j for j in s['groups']+s['shots']}
a='逍遥在松林尽头蹬地一跃。长剑从身后追到脚下。他前脚落上剑脊，后脚踩实，两膝一弯，剑载着他冲出悬崖。'
b='山谷里忽然传来一声尖笑。他拧肩回望。银发鬼婆俯身凌空追来，鬓边歪着婶婶那根旧簪。她抬袖一甩。他双脚压剑，一道劲风擦着靴底掠过。鬼婆还在后方，第二掌已越过他头顶，削断前方的岩檐。岩石封住山口，只有水帘后还透着光。他沉肩俯冲，钻进瀑布。'
c='水珠顺着额发淌下来。脚下数十丈，瀑布在深谷里散成雾。他压弯避过第一根石柱，换边掠过第二根，再反打绕过第三根。石牙直指额头，他缩肩贴剑，钻过后拉升。一块巨石突然砸下。他侧身让开，双肩急扳回来，剑尖却已擦上斜壁。几点火星，剑卡在石缝里。他被甩上旁边的岩台，一掌撑住地面。回身一看，青穗还在晃。他踮脚够那剑柄，指尖还差一寸。'
lock='床脚外侧一整根素木，床沿内侧藏着木舌，镜头看不见开关。平时暗板与旧地板等高、同色，顺着地板木纹拼合。'
hole='一片薄木地板向窗边上翻，露出方形暗口。四边与屋内地面齐平。靠内左侧仅有一根光滑的深色竖直圆木杆，杆顶略低于地面，一直垂到楼下暗处。四周空无一物。'
click='他还怕她不信，伸手又按了一下。床沿微微一沉，木头吱呀一声。'
start='他等楼下脚步远去，反手摸向床尾内沿。指腹在阴影里轻轻一压，地板的一角松了。他顺着缝隙掀起暗板，下面只有一根直通柴房的圆木杆。'
stop='他刚要探身，楼下一声“李大侠”，他肩头一缩，回头望向红门。双脚还在卧房里。'
end='他应声退回来，托着暗板慢慢放平。板下轻轻一响，木纹又连成一片。他再按了按床沿，这回不晃了。'
flight='整段只有一把长剑，墨青交叉缠柄，旧铜云纹剑格，青色短穗，青钢剑脊反光随角度变化。前后两只黑靴持续压在同一剑身上，以脚踝、膝和腰带动转弯。'
chase='只有青年踩剑。年老鬼婆自己飞，躯干前俯，双腿在袍下向后飘，脚下空空。她只在后方，只有掌风能超越青年。'
slalom='从水帘后同向穿出。峡谷中段悬空飞行，脚底到谷底落差六十米。落石先入画，回扳迟于侧让，剑斜擦侧壁才停。'
beats={'st1':('剑赶上来','他奔至松林尽头，剑从身后赶上来。','鞋底蹬起碎屑，剑尖在身后。','低位侧跟。',1.5),'st23':('双脚落稳',a,flight,'低位跟起，越崖后稍稍落后。',4.92),'st24':('身后两掌',b,chase,'顺回望找到鬼婆，跟着飞出的风压回到逍遥，随人钻进水帘。',13.08),'st25':('躲开巨石，收不住剑',c,slalom,'背后跟飞，遇巨石升高，剑停人不停，最终推近够空的手。',14.9583),'st6':('床沿响了',click,lock,'视线随他指尖向下，只见普通木头。',3.45),'st19':('摸到暗扣',start,lock+hole,'俯斜看清人的手、地板和杆子。',6.33),'st20':('才想溜就被喊住',stop,hole,'由洞中独杆移回他的脸。',2.79),'st21':('把暗板放平',end,lock,'看着地板归位，再移回床沿。',4.37)}
def storyfix(txt):
 patterns={'天刚亮，逍遥一跃':a,'罗刹鬼婆是梦里':b,'他从半空飞出水幕':c,'他还怕她不信':click,'他听楼下脚步远去':start,'他应声退回来':end}
 for h,r in patterns.items():
  oldline=next(line for line in txt.splitlines() if line.startswith(h))
  txt=txt.replace(oldline,r,1)
 return txt
def apply():
 sd['content']['text']=storyfix(sd['content']['text'])
 for sc in [fs,bd['scenes'][0]]:
  for j in sc['shots']:
   k=j['id']
   if k in beats:
    pt,t,bl,cam,dur=beats[k]
    j.update(point=pt,action=t,beats=t,blocking=bl,camera=cam,duration=dur)
    if 'adaptation' in j:j['adaptation']=pt
   if k in ['st1','st23','st24','st25']:j['props']=['p26']
   if k in ['st5','st6','st19','st20','st21']:
    j['props']=[a for a in j['props']if a!='p3']
    for ref in j.get('sourceLinks',[]):
     if 'wedge'in ref.get('url',''):ref['label']='床尾内藏暗扣'
  if 'total'in sc:sc['total']=round(sum(x['duration']for x in sc['shots']),4)
 fs['groups'][0]['shots']+=fs['groups'][1]['shots'];fs['groups'].pop(1)
 s['groups'][0]['shots']+=s['groups'][1]['shots'];s['groups'].pop(1)
 repo={r['key'].split('_')[0]:r for j in d.values() for r in j['refs'] if r['kind']=='image'}
 def still(idx,name,path,role,use):
  q=z/'proxy'/idx;(q/'upload').mkdir(parents=True,exist_ok=True)
  shutil.copyfile(path,q/path.name)
  digest=sha(q/shot_pack.upload_copy(q,dict(file=path.name,kind='image',tag='@图片1')))
  key=idx+'_'+name
  assert sha(path)not in policy['review']
  policy['allowed'][sha(path)]=[use]
  policy['assets'][rel(path)]=dict(sha256=sha(path),upload=digest,use=use,bindings=[[key,role]])
  repo[idx]=dict(key=key,path=rel(path),role=role,kind='image')
 still('p26','梦中飞剑',swordpic,'道具定型','prop')
 still('p4','齐平地板',closed,'道具定型','prop')
 still('bg3','暗门独杆',opened,'场景净景','plate')
 still('bg90','真实天坑',rock,'场景净景','plate')
 for idx,name,f in [('m1','崖顶至出掌',z/'chase0.mp4'),('m2','追击至水帘',z/'chase1.mp4'),('m3','洞中避险',white/'B.mp4')]:
  repo[idx]=dict(key=idx+'_'+name,path=rel(f),role='导演确认的白模动作和机位',kind='video')
 quiet='只收现场声音，无对白、配乐、文字、字幕或水印。'
 def change(key,ids,body,aud=None,dur=None):
  j=d[key];refs=[repo[u] for u in ids.split()]
  if aud is None:
   refs.extend([r for r in j['refs']if r['kind']=='audio'])
   aud=j['text'].split('\n声音：')[-1]
  j['duration']=dur or j['duration'];j['refs']=refs
  j['text']=j['id']+'\n时长：'+str(j['duration'])+'秒\n比例：16:9\n参考：'+'、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in refs)+'\n'+body+'\n声音：'+aud
  assert not shot_pack.model_problems(j,'seedance2.5')
 real='真人古装院线电影外景长镜头，真实演员在自然光下实拍的质感。24帧，180度快门的方向性运动模糊，摄影机有起步、惯性和收势。保留汗毛、毛孔、亚麻经纬、磨损皮革、潮湿岩壁，反光短而不均。青灰阴影和暖色皮肤，亮部自然过渡。先让动作影响环境，再看见法术。不要三维动画、游戏过场、塑料皮肤、发光轮廓、漂浮跟随视角或慢放。'
 who='青年长相严格按第二张近照，第一张仅定身形、交领米白粗布衣、黑靴、马尾和浅色发带。第三张是整把同款飞剑。'
 link='运动参考只给动作起落、空间、速度和机位。画面从首帧起全程是真人、真景和实物。彻底抛掉预演里的几何形体、人物颜色、线条、材质、卡通五官和特效造型。保持一次连续摄影。'
 ap=real+who+'第四张定山谷晨光，第五张是银发鬼婆的真人老年妆。第一个视频和第二个视频按顺序无缝接成一条连续动作，从第一段最后的出掌接到第二段掌风追上剑，绝不重新起跑。'+link+flight+chase+'\n表演：'+a+b+'崖边松针先扬起，鞋底压实后两层衣摆才兜风。远山在清晨薄雾里缓慢错动；鬼婆颊边皮肤随咬牙颤动，松动的白发被风扯起。风刃由水汽和风压显形，掠过衣角再传到崖壁，碎石尘土有远近。镜头最后没入水帘。'
 change('g1','c1 c1B p26 bg89 c40 m1 m2',ap,'鞋底蹬砂，布料急振，远处老妪一声尖笑，掌风两次，山石碎裂，瀑声逼近。'+quiet,20)
 bp2=real+who+'第四张是实景天坑。视频完整覆盖本镜，开头镜头穿水，袖口、发丝先湿，水珠从镜头前掠过，背光从洞口照在肩头。'+link+flight+slalom+'\n表演：'+c+'最后一次撞击前两只靴子始终站稳；剑尖咬进侧壁后双脚才脱离。让手掌承重，身体有回弹。画内只此一人，最后一声女声从梦外传来，手还停在空中。'
 change('g3','c1 c1B p26 bg90 m3',bp2,None,15)
 for k in ['st1','st23','st24','st25']:
  ids='c1 c1B p26 '+('bg90' if k=='st25' else 'bg89 c40' if k=='st24' else 'bg88')
  change(k,ids,real+who+('' if k=='st1' else flight)+(chase if k=='st24'else slalom if k=='st25'else '')+'\n表演：'+beats[k][1],None if k=='st25'else quiet,15 if k=='st25'else None)
 for k in ['st5','st6','g4']:
  j=d[k];txt=j['text'].split('\n声音：')[0].split('\n',4)[4]
  txt=txt.replace('床脚插销上的铜钮在铁箍里轻轻一跳','床沿微沉，木头轻轻响了一声')
  if k=='st6':txt=txt.split('表演：')[0]+'表演：'+click
  change(k,' '.join(r['key'].split('_')[0]for r in j['refs']if r['kind']=='image'and not r['key'].startswith('p3_')),txt+lock)
 face=d['g8']['text'].splitlines()[4]
 setting='写实古装电影，老客栈二层卧房。右侧木窗晨光，床尾木柱在画左，桌在画右，暗板在二者之间。'+lock+hole+'没有梯子、横档、台阶、金属扣、铜钮、拉环、凸台、额外木块和现代五金。'
 change('g8','c1 c1B p4 bg3 bg28 p5',face+setting+'第三张是地面合拢，第四张是掀开同一块地板，末张白布巾。只有青年在屋内，婶婶在楼下画外。\n表演：'+start+'他俯身压低声音，脸上悄悄露出笑意。'+stop+'听到喊声立即应声，口型清楚。'+end+'顺手把白色店巾搭在肩上，朝红门走去。')
 change('st19','p4 bg3',setting+'第一张是初态，第二张是终态。一个俯斜近景。先停在素木床脚一秒，接着仅有一只米白窄袖的右手从左上入画，指腹伸向床沿背面轻压一下。木板一角弹起一指，他顺势从边缘掀开，露出暗口内唯一竖杆，杆顶停在地面以下。','轻微木头吱呀，手指擦过木板。'+quiet,6)
 change('st20','c1 c1B bg3',face+setting+'画内只有青年一人，门板已掀开，婶婶来自画外。'+stop)
 change('st21','bg3 p4',setting+'以第一张的敞口开始，结束于第二张的齐平地板。只见一只米白窄袖的青年右手扶着板边轻轻向下放回。竖杆一直在洞内不动，直到盖板遮住它。手掌最后顺地板抚过一道极细的木缝，抽离画面。','木板轻落，发出干净短促的闷响。'+quiet,5)
 fd['source_revision']=shot_pack.fingerprint({'content':sd['content'],'source_revision':sd['source_revision']})
 for ps in pd['content']['scenes']:ps['source']=shot_pack.scene_revision(next(x for x in fd['content']['scenes']if x['id']==ps['id']),fd['source_revision'])
 pd['source_revision']=shot_pack.fingerprint({'content':fd['content'],'source_revision':fd['source_revision']})
 for p,doc in [(story,sd),(filming,fd),(pp,pd),(reg,policy)]:
  assert sha(p)==sha(snap(p)) or read(p)==doc
  if read(p)!=doc:save(p,doc)
 md.write_text(storyfix(snap(md).read_text('utf8')),'utf8')
 compact(z/'board.json',bd)
 print('Prepared',stamp())
if __name__=='__main__':apply()

