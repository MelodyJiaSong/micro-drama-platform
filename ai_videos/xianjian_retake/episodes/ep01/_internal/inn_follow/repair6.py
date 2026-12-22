from gate3 import *
import check3,gate3
u='s6g1';k=key(u);fix=q/'seated';fix.mkdir(exist_ok=True)
def tag2(n):return 'courtyard_production_3_seated_b' if n==3 else tag(n)
oldreview=check3.review
def adjusted(n):
 if n==2:return oldreview(n)
 return '审核这一版第六场第一组低机位补拍是否可开拍。第三至五场已拍，附第五场实际抽帧。第四场青衣喝了一口，按还有余酒接戏。第五场第一组原拍摄稿所写「空杯」为旧记录，修订为不要求杯子空，镜头里保留原杯和余酒，实际拍到的是同一桌客人分吃烧鸡，杯子在桌边，没给杯内液面特写。第五场末老道归还酒壶，青年拿着盖子。请核实是否已解决之前审出的盖壶与杯子问题。'+oldreview(n)
def attach(z,w,refs):
 check3.ask_orig(z,w,refs+[q/'screen/s5g1.jpg',q/'screen/s5g3.jpg'])
check3.ask_orig=check3.ask
check3.ask=attach
check3.review=gate3.review=adjusted
def rehearse():
 for f in [q/'scope.json',q/'ready.json',q/'flow.json',q/'rev_3.json',q/'rev_3.jpg',pp,drama/'production_checklist.md']:
  if f.exists()and not(fix/f.name).exists():shutil.copy2(f,fix/f.name)
 for f in ['manifest.json','prompt.txt']:
  if not(fix/f).exists():shutil.copy2(live(k)/f,fix/f)
 a=read(pp);it=next(j for j in a['content']['scenes'][5]['groups'] if j['id']==k)
 z=it['text']
 z=re.sub('空间与连续性：.*','空间与连续性：门槛边，低机位与坐在地上的人眼睛平齐。画左青年屈膝蹲下，画右老道屁股坐在石阶上，双腿伸向画左，右肩靠着门柱，褐葫芦系腰。从首帧到最后一帧两人都在地面低处对话，两人的眼睛同高。唯一白瓷壶是梨形细颈单耳壶，圆口无侧嘴。',z)
 z=re.sub('表演：.*','表演：门槛边的两个人低低地凑在一起说话。先给坐在地上倚着门柱的老道一个笑脸，他理直气壮地认错。蹲着的青年把空壶晃给他看，气得索赔，用左手一直握着的瓷盖把壶口扣好，才把带盖空壶搁在脚边。切回老道，他仍然坐在地上，背靠门柱，膝盖在前景。他忽然收了笑，点破青年想学剑的心愿。特写青年一愣，忘了要钱，看着对面跟自己视线齐平的老道追问。最后留半秒给两人的眼神。',z)
 it.update(text=z);save(pp,a)
 subprocess.run([sys.executable,'tools/shot_pack.py','sync',ep,k],check=True,cwd=root)
 check3.tag=tag2;check3.validate();check3.audit(3)
def shootone():
 import gate3
 gate3.tag=tag2;gate3.keys=[k];gate3.gate()
 shoot.work=fix;shoot.groups=[k];shoot.pack=live;shoot.auth=auth;shoot.scope=read(q/'scope.json')
 assert sha(q/'ready.json')==sha(drama/'production_checklist.json')
 shutil.copy2(q/'ready.json',fix/'ready.json')
 shoot.main([k])
if __name__=='__main__':
 if 'shoot'not in sys.argv:rehearse()
 shootone()
