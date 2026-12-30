from axisplan import *
import axisplan as a,axisready as b
dx=aa/'porch';dx.mkdir(exist_ok=True)
a.aa=b.aa=dx
a.scopekeys=b.scopekeys=scopekeys[1:]
assert a.scopekeys==['ep1_s3_g2','ep1_s5_g2']
shutil.copy2(aa/'assets.jpg',dx/'assets.jpg') if not(dx/'assets.jpg').exists() else None
for k in a.scopekeys:
 r=read(aa/'ledger'/(k+'.json'))
 assert r['status']=='stored'and sha(root/r['path'])==r['sha']
save(dx/'reason.json',dict(reject=[dict(shot='s3g2',evidence=read(aa/'ledger/ep1_s3_g2.json')['sha'],reason='前半从外向内拍，门柱随机位换边；后半内部角度可以留。'),dict(shot='s5g2',evidence=read(aa/'ledger/ep1_s5_g2.json')['sha'],reason='拿的是有长侧嘴的茶壶，与前后瓶身冲突。')],approval=grant,stop='这两组各限一次修订，保留上一轮素材，不追加。'))
a.rows=[
'''摄影机架在一楼客栈堂内，向院子拍。前景堂内木地板，两边是敞开的大门，正后方看见明亮的室外庭院，柳树投影落在石井、竹篱和青石路上，门框里始终是日光庭院。整段坚持室内向外拍，保持同一视轴。中远双人起，展示两人的全身高度差。伙计站画左，画右门柱下老道坐地靠柱，头只到伙计腰带的高度。老道一条腿伸向左边，一膝支起，红褐小葫芦挂腰。整段老道只动上身和脚尖。
青年低头摆手拒绝，怕婶婶责骂，老道仰着脸撒赖。老道稍抬鞋尖又放下，说自己走不动。青年转身走一步，刚要走出门内这片光就听见最后一句恳求。他驻足回看画右下方。机位还在堂内，同向切到中近景，老道在右下比划一小口，青年垂眼看他，神色先松下来。保持眼神有高低差，不越轴。''',
'''摄影机在堂内向院子横移，一个流畅的双人连续镜头，背后石井、柳树、晨光。青年右手拿着一只细颈白瓷酒瓶，和图片9一致。器型就像白色釉面的梨形花瓶，细细的瓶颈直通顶端唯一一个圆口，白色小盖盖紧，左侧只有一个弯曲把手，另一侧从颈到底是光滑连续的弧线。只从瓶顶倒酒。保持这个轮廓，瓶身无侧管，无流嘴。米白店巾平铺肩峰。
中广景，青年已经下楼，沿堂内过道从画左入画，向右侧门边走，在画左听见有人嗅了一声，低头望向右边。顺着他的目光，露出画右门内木地板上坐地的灰袍老道。老道始终背靠右门柱根，一膝微屈，褐色葫芦挂腰，目光跟着青年的白瓷瓶，仰脸哀求。青年心软，走过去。镜头跟着他蹲下稳住，两人同框，左边青年蹲下与右边坐地的老道平视，右手托着白瓶底，瓶子在两人之间。''']
if __name__=='__main__':
 if 'ready'in sys.argv:
  if not (dx/'ready.json').exists():b.approve()
  assert sha(dx/'ready.json')==sha(drama/'production_checklist.json')
  import shoot
  shoot.work=dx;shoot.groups=a.scopekeys;shoot.pack=live;shoot.auth=grant;shoot.scope=read(dx/'scope.json')
  for k in a.scopekeys:
   if not shoot.ledger(k).exists():shoot.guard(k)
  print('validated revisions',flush=True)
  if 'submit'in sys.argv:shoot.main(a.scopekeys)
 else:
  assert not (dx/'blocking.json').exists()
  a.plan()
