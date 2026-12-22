from pathlib import Path
p=Path(__file__).resolve().parent
for s in ['deliver','review','listen','publish','boundaries','web','nav']:
 old=(p/(s+'15.py')).read_text('utf-8-sig')
 x=old.replace('from cut15 import *','from research16 import *').replace("parent/'final15'","parent/'flow16'").replace('final15/','flow16/').replace('ep02_river_final','ep02_river_flow').replace("screen15_","screen16_")
 if s=='publish':
  x=x.replace('ep02_river_mix','ep02_river_final').replace('对照听审版','对照上一剪').replace('九场连播，保留原场号与镜号方便对照。','从井边到菜市，先听见小虎叫人再看见他。鱼市和码头顺着逍遥的目光走。').replace('整集精剪','衔接修订')
 if s=='review':
  x=x.replace('请重点判断码头三人的接话、站位，','请重点审看画面切换是否自然、井边到小虎再到摊主的空间和动机、从摊位到鱼市的视线、码头三人的接话和站位，')
  x=x.replace('pairs.sort();pics=[]',"""for f0 in [23,405,526,1023,1052,1690,2067,2316,2351,2527,2567,2644,3031,3058,3275,3323,3356,3523,3582,3927,3968,4046,4084,4184,4280,4619,4657,4855,5215,5560]:
 for t in (f0-3,f0+3):
  if not any(abs(t-k)<4 for k,_ in pairs):pairs.append((t,'%.2f'%(t/24)))
pairs.sort();pics=[]""")
 if s=='listen':x=x.replace('用户确认第二集整集出片后剪辑交付，校对包括码头和报急在内的完整成片。','用户要求第二集修正不顺的转场，核对衔接修订版整集人声是否保留。')
 (p/(s+'16.py')).write_text(x,'utf8')
