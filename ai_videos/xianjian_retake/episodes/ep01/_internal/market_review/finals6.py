from pass6 import *
from common_s import invoke,old as old720
from viewer import ask
from tools import reference_use,shot_take,shot_pack
from tools.production_checklist import ProductionChecklist
import shoot
auth6='帮我把他ep1的问题修复，错误的镜头最多允许你出片一次，剪辑好了给我正片看。 还有ep2 可以出片了，也是剪辑好了给我正片看，同时你继续做ep3,ep4,ep5 的preview，别忘了自己validate，修正错误'
w6=ep/'_internal/threshold_fixes'
w7=ep/'_internal/market_720'
retakes=['ep1_s4_g1','ep1_s6_g3']
def back6(w,f):
 t=w/'before'/f.relative_to(drama)
 if not t.exists():t.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,t)
 return t
def promptmap():
 return {g['id']:g for sc in read(pp)['content']['scenes']for g in sc.get('groups',[])}
def pack6(k):
 _,s,k2=k.split('_');return ep/'scenes'/s/('groups'if k2.startswith('g')else'shots')/k2/'资料包'
def getmodel(w):
 w.mkdir(exist_ok=True)
 if not(w/'models.json').exists():save(w/'models.json',invoke('GET /v1/models',dict(purpose=auth6),lambda:MediaClient().request('GET','/v1/models',timeout=21)))
 assert next(m for m in read(w/'models.json')['models']if m['id']=='jimeng_video')['available']
def prep1():
 getmodel(w6)
 for p in [pp,cc,nav,reg,bp,ep/'filming.json',drama/'production_checklist.json',drama/'production_checklist.md']:back6(w6,p)
 data=read(pp)
 for n,k,stage in [(4,1,'二楼封闭的西客房。摄影机固定在房内，桌子贴着后墙花格窗，床帘在右。始终看不到室外。青衣坐画左，蓝巾坐画右。桌面只摆一个白瓷小空酒杯，靠青衣随从手边，桌子其余地方保持干净，饭菜还没送来。\n表演：室内双人中景，先让观众看到桌边空杯。画左青衣客对画右同伴舒展肩背，轻轻舒一口气，放松地说第一句。蓝巾坐稳，瞥一眼空桌，肚子咕噜一声，手指敲两下桌沿。收近蓝巾，他向画右墙面那扇画外的门偏头，大声催跑堂上菜。青衣无奈一笑。镜头留在室内人物的反应上，声音向外传，门和走廊不入画。'),(6,3,'全程只有米白衣伙计一人在画面里。门外是白天明亮的柳树和石井，门内是光线较暗的大堂、桌椅与柜台。道士已经走出客栈了，远处传来他说话的声音。掌柜在身后屋里喊。\n表演：先从室内拍青年背影，白巾在右肩，他追到门槛停住，背对镜头望向门外。摄影机从他肩头往外看，空门柱外的院子空无一人，井旁柳丝晃动，画外男声把约定说完。切到院里往堂里拍的反打，青年仍在门槛上朝院外找人，背景只有昏暗的木柜台和方桌、木柱，绝对看不到树、井或天空。青年扫视前方两侧，发觉老人不见了，轻声自问。身后堂里响起中年女声，他回头朝室内柜台看，脚还停在门槛边。')]:
  g=next(i for i in data['content']['scenes'][n-1]['groups']if i['id']==f'ep1_s{n}_g{k}')
  g['refs']=[x for x in g['refs']if not x['key'].startswith(('bg32_','p27_'))]
  z=g['text'];z=z[:z.index('光色基准：')]+'光色基准：余杭清晨，浅金窗光，低饱和旧木色，阴影有层次。\n空间与连续性：'+stage+'\n声音：'+z.split('声音：',1)[1]
  z=re.sub('参考：.*','参考：'+'、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in g['refs']),z)
  g['text']=z
 save(pp,data)
 for k in retakes:assert shot_pack.run(ep,k,True,False)==0
 save(w6/'keys.json',retakes)
def cold(w):
 keys=read(w/'keys.json');g=promptmap();images={};text=[];packs={}
 for k in keys:
  j=g[k];p=pack6(k);m=read(p/'manifest.json')
  assert shot_pack.state(p,j)=='ok'and not shot_pack.model_problems(j,'seedance2.5'),k
  r=reference_use.inspect_pack(root,ep,p,m);assert not r,(k,r)
  packs[k]=sha(p/'manifest.json')
  for x in m['refs']:
   if x['kind']=='image':images.setdefault(sha(p/x['upload']),(x['key'].split('_')[0],p/x['upload']))
  text.append((p/'prompt.txt').read_text('utf8'))
 note='第1集只补两组。中间原片里伙计端烧鸡与白瓷酒壶进屋，青衣手边原本就有一只白杯。原先的侧菜通过剪辑裁掉。上一镜老道已从门柱下起身向院外跨出。第1场指床脚改成只指床、拿掉地板空镜。核对客房、空杯、门槛视线空间与画外音。'if w==w6 else '第二集，上一场刚与道士约好学剑却听到婶婶喊人。验证沿途传闻、送粥邀约、买虾没买到、河口的承诺，检查站位、视线、道具转场、对手及因果。'
 brief='你是本轮唯一独立观众。只审以下拍摄稿、对白和对应实传图片，明确通过或不通过，列出确证的必改项及依据，是否能懂且愿意往下看。只审已有内容，不调用工具、不查目录，不声称看过成片。限280字。'+note+'\n'+'\n'.join(text)
 h=hashlib.sha256(brief.encode()).hexdigest()[:12];pics=panel(list(images.values()),w/('qc_'+h+'_'),243,158,5,25)
 tag=w.name+'_'+h;ask(tag,brief,pics);r=read(work/(tag+'.json'));assert sha(root/r['evidence'])==r['source']
 save(w/'cold.json',dict(packs=packs,report=r,brief=h,images=[rel(f)for f in pics]))
if __name__=='__main__':prep1();cold(w6)
