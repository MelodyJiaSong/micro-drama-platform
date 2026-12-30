from ovalstory import *
from copy import deepcopy
import numpy as np
F=U/'open42';T=U/'single_wide'
beats=[
(0,'先看脚下','路边一丛叶子低下来。青年放轻脚步，注意力都在眼前。'),
(2.06,'第二双眼睛','石头上又露出一只，青年抬眼，把刀提到身前。'),
(3.25,'第一只先到','先看它跑过空地，快到胸口时才横刀。右臂回收，后脚接住冲力。'),
(5.84,'另一只从高处下来','刚挡开第一只，高处那只沿斜线追来。退路只剩左边。'),
(7.77,'借树闪过一次','向侧后方闪一步，树干隔开扑击。马上离树，回到路中央。'),
(9.29,'抢回空地','趁第二只还没落稳，青年跨回路中，把身体转向第一只。'),
(10.67,'迎扑再挡','前脚落地，刀横过胸前。把扑来的叶妖挡到能追上的距离。'),
(11.89,'追上第一只','跟上落点，先转腰，右肩带刀落下。叶妖散作一堆碎叶。'),
(13.47,'低扑从哪边来','第二只绕开碎叶抢进。青年让开它扑来的直线，移到路的前沿。'),
(15.52,'错身后转回来','它贴地掠过，刚掉头就被截住。让两只脚先站稳，再下刀。'),
(17.47,'再试着往前走','看过地上的两堆叶子，刀放低，试着往右走出几步。'),
(20.68,'裂岩旁的卷角','两只小妖都已倒下，大妖这时才从右边露面。人后撤一步，留出距离。'),
(23.75,'先看清藤鞭有多长','大妖留在远端，第一鞭跨过空地。刀身受力，手肘顺势弯曲。'),
(25.96,'风从远处起来','卷叶先在大妖脚边起旋，再沿路向人逼近。两者都留在画面里。'),
(28.56,'风压打退一次','连续退步，前脚跟上，腰背低下来稳住。没有倒树。'),
(30.74,'重新抬刀','等风过去，支撑脚踩实，眼睛重新盯住大妖。'),
(32.13,'大妖跃过空地','等大妖扑到身前再横刀，挡开后它落回右侧。'),
(34.12,'第二鞭露出破绽','藤梢擦过刀身。叶甲抬起，露出支撑身体的主根。'),
(35.86,'跑完这段距离','大妖还在远处。青年紧接着抢进，跑到一刀够得着的地方才转腰。'),
(37.48,'斩断主根','前脚停稳，落刀后收住，叶甲朝路边倾倒。'),
(39.35,'走出包围','慢慢呼气，确认路已经通了，持刀绕过倒下的叶甲。')]
def publish():
 rim='rim' in sys.argv
 p=Z/'audio_preview.json';sh=sha(p);q=rd(p);d=rd(U/'selection.json')
 assert sh==d['board']and d['revision']==('glade42'if rim else 'clay') and (T/'sent.json').exists()
 assert len(rd(F/'positions.json'))==1008
 h=rd(F/'verified.json');assert h['frames']==1008 and h['lowest_blade_z']>0.07 and not h['non_gray'] and h['highest_support']<.008 and h['long_bone_error_m']<1e-5
 prefix='early_'if rim else 'before_'
 for x in ['selection.json','tested.json','viewcheck.json']:shutil.copyfile(U/x,F/(prefix+x))
 shutil.copyfile(p,F/(prefix+'sheet.json'))
 if rim:
  picks=rd(T/'trial.json')['refs'];used=[z['source']for z in picks]
  assert len(used)==5 and all(sha(R/z['upload'])==z['sha256']==sha(R/z['source'])for z in picks)
  assert used==[c['image']for c in q['items']if c.get('referencePacks')]
  q['tagline']='K01、K04、K09、K11、K14 已用于五图试拍。其余 11 张只供审看。白模单独演示动作。'
  q['notes'][0]['items'][1]='本次试拍仅上传这五张远景位置图。K11 和 K12 之间由大妖施放一次风咒。'
  for c in q['items']:
   if c['image']in used:
    c['badge']='试拍已用'
    for y in c['referencePacks']:y['label']='试拍已用 · 位置图'
 study=q['motionStudy'];study.update(approved=False,title='林中突围 · 林间空地',description='42 秒 · 一次借树闪避，其余攻防在空地上完成。两版共用同一套动作，可在下方按节点逐帧审看。该视频仅供看动作，不作为模型参考。')
 ixs=[dict(t=round(t*24)/24,end=round(beats[j+1][0]*24)/24 if j+1<len(beats)else 42,title=name,detail=detail)for j,(t,name,detail)in enumerate(beats)]
 clips=[]
 for n,l,note in [('motion','林间空地','看树的位置、风的来路和最后冲刺的距离。'),('solo','单人侧拍','不切镜头，横向跟随。看落脚、屈肘和出刀时机。')]:
  fname='rim_motion'if rim and n=='motion'else n
  v=F/(fname+'.mp4');assert rd(F/(fname+'_decoded.json'))['sha']==sha(v)
  a=Z/('open_'+n+'_'+sha(v)[:12]+'.mp4');shutil.copyfile(v,a);assert sha(v)==sha(a)
  clips.append(dict(label=l,note=note,video=rel(a),duration=42,items=ixs))
  d[n+'Sha']=sha(v)
 study['clips']=clips
 licenseInfo=(U/'clay/README.txt').read_text('utf-8-sig').split('动作节选并改编自')[-1]
 info='''林中突围 · 林间空地
Blender 5.2.3 LTS，24 帧每秒，1 至 1008 帧，共 42 秒。
Study.blend 为林间机位，Solo.blend 为无遮挡侧拍。两者的骨骼动作完全相同。对应的 motion.mp4 和 solo.mp4 带游戏音乐与音效，工程内不含混音。只审动作，不用于本轮五图试拍。
'''+'\n'.join(f'{t:.2f} 秒  {name}  {detail}'for t,name,detail in beats)+'\n\n动作节选并改编自'+licenseInfo
 (F/'README.txt').write_text(info,'utf-8-sig')
 arc=Z/('blender_glade_42s_r2.zip'if rim else 'blender_glade_42s.zip')
 package={'motion.mp4':'rim_motion.mp4','Study.blend':'StudyRim.blend'}if rim else {}
 with zipfile.ZipFile(arc,'w')as z:
  for x in ['Study.blend','Solo.blend','motion.mp4','solo.mp4','README.txt']:z.write(F/package.get(x,x),x)
 with zipfile.ZipFile(arc)as z:assert z.testzip()==None
 q['downloads'][1].update(label='下载 42 秒双机位工程与视频',file=arc.name)
 d.update(archiveSha=sha(arc),blendSha=sha(F/package.get('Study.blend','Study.blend')),soloBlendSha=sha(F/'Solo.blend'),revision='glade42_r2'if rim else 'glade42')
 rev=hashlib.sha256((d['archiveSha']+d['motionSha']).encode()).hexdigest()[:12];q['editVersion']=rev
 for k in ('main','refs','motion'):d[k]=d[k].split('&v=')[0]+'&v='+rev
 tmp=p.with_suffix('.stage');wr(tmp,q);assert sha(p)==sh;tmp.replace(p)
 d['board']=sha(p);wr(U/'selection.json',d)
 print(d['motion'],arc.stat().st_size)
if __name__=='__main__':publish()
