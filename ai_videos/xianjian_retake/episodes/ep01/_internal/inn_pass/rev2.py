from innbase import *
defs=s1list['groups'][0]['refs'][:2]
def fix():
 pd=read(park(pp));policy=read(reg)
 for j in pd['content']['scenes'][1]['groups']+pd['content']['scenes'][1]['shots']:
  k=j['id'].split('_')[-1]
  if any(i['key']==defs[0]['key']for i in j['refs']):
   pos=next(i for i,r in enumerate(j['refs'])if r['key']==defs[0]['key'])
   j['refs'][pos:pos+1]=copy.deepcopy(defs)
   a=chr(96)
   rr='、'.join(a+v['key']+'=>@'+a for v in j['refs'])
   j['text']=re.sub('参考：[^\n]+','参考：'+rr,j['text'])
   add='逍遥以近照定脸，衣服按全身照，右肩搭同一块米白店巾，前后长度自然。只在出镜时出现。'
   j['text']=j['text'].replace('\n表演：','\n'+add+'\n表演：')
  if k.startswith('g'):
   detail={
    'g1':'先拍客栈旁院里三个孩子跳绳，笑声提前接到客栈内，切到二楼的青年从房里跨出、沿栏杆前行。两处空间分镜交代，不让孩子进入客栈。镜头轻快随行。',
    'g2':'二楼长廊，栏杆在画左，客房在右。黑衣领头站在门外，蓝头巾与青衣两人随后。老板娘走到伙计身边低声催他，立刻转身笑迎三客，侧身让路。她吩咐伙计后独自转向楼梯，下楼去备酒。领头留在房门外。镜头顺着让路的动作转到两人的脸。',
    'g3':'仍在同一条廊上。两位随从先后进房，黑衣领头独自停在右侧门边，左边是栏杆旁的年轻伙计。领头低声交代包店，目光转到梯口。拍年轻人开口说客官，再切领头沉下来的眼神，接回年轻人改口称大爷。领头朝梯口示意，年轻人赶紧点头。结尾领头伸手入怀，钱袋尚未拿出来。',
    'g4':'承接上镜，黑衣领头取出唯一的红绳钱袋。先见他拎着绳结，再见袋底压入伙计手掌，钱袋沉甸甸的。领头松开红绳收手。伙计捧在胸前行礼。领头进屋关门。伙计这才偷看袋里的铜钱，小声算数，往衣襟里一塞，只剩短短一截红绳。',
    'g5':'年轻人沿楼梯下到大堂。柜台旁的老板娘喊住他，朝门口偏头示意。顺他视线切门口，灰衣老道始终靠右门柱坐地，一腿伸过门槛，褐色葫芦系在腰间。回到门内左侧的伙计，他把衣襟里露出的一小截红绳塞好，往门口走两步，仍与醉汉隔着一段距离。'
   }[k]
   j['text']=re.sub('表演：[^\n]+','表演：'+detail,j['text'])
   j['text']=j['text'].replace('首领在客房门边，伙计靠栏杆。红绳钱袋从首领手里落到逍遥掌中，收进衣襟。二楼廊道，首领在客房门边，伙计靠栏杆。','首领在客房门边，伙计靠栏杆。交接只发生一次。')
   j['text']=j['text'].replace('真人电影。','古装真人电影。手、表情和细微动作随表演自然发挥，切镜时保持视线、手和物品的位置。')
   num={'g1':7,'g2':11,'g3':22,'g4':15,'g5':12}[k]
   j['duration']=num;j['text']=re.sub('时长：\\d+秒','时长：'+str(num)+'秒',j['text'])
  j['text']=j['text'].replace('客人刚转身，压低嗓音','房门关上、偷看钱袋后，压低嗓音')
  assert not shot_pack.model_problems(j,'seedance2.5'),j['id']
 assert read(pp)in [read(park(pp)),pd]
 save(pp,pd)
if __name__=='__main__':fix()

