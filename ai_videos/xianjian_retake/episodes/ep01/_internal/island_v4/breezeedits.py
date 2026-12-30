from breezecut import *
def tune():
 c={}
 def edit(k,**kw):
  c['ep1_s'+k]=kw
 edit("27_st9",ranges=[[0,19],[40,52],[73,96]])
 edit("31_st2",**{'in':0})
 edit("31_st5",**{'in':13})
 # Only one pickup, from the pod. Cut on the hand's lift to the matching bag insert.
 edit('34_g3',**{'in':0})
 edit('34_g4',**{'in':14},covers=[[0,30,'34_g3',378,'crop=976:550:250:100'],[30,66,'35_g1',40,'crop=688:386:6:16']])
 # Recall the same bed and wrap that the audience just saw in the inn.
 edit('36_g2',**{'in':24},covers=[[0,23,'36_g2',56,'crop=960:540:240:70'],[23,71,'sickbed',25,'crop=1120:630:76:54']])
 edit('38_g1',**{'in':18},covers=[[67,88,'38_g1',85,'crop=692:390:586:124']])
 edit('38_g3',**{'in':33},covers=[[180,25,'past39_g1',412,'crop=1008:568:0:20'],[205,45,'38_g3',215,'crop=656:370:0:8'],[250,50,'38_g2',50,'crop=790:444:18:276'],[300,74,'38_g3',333,'crop=1088:612:0:0']])
 # Keep his hands, the reverse and her question. Remove mismatched over-the-shoulder blocking.
 edit('39_g1',covers=[[0,35,'38_g2',104,'crop=776:436:0:278'],[86,83,'past39_g1',480,'crop=996:560:0:0'],[169,40,'39_g1',169,'crop=664:374:68:120'],[328,37,'39_g1',328,'crop=836:470:0:0']])
 edit('39_g2',covers=[[107,61,'39_g2',107,'crop=700:394:66:2']])
 edit('37_g1',covers=[[328,167,'37_g1',335,'crop=872:490:16:216']])
 edit('37_g2',covers=[[0,144,'37_g2',4,'crop=638:360:344:42'],[231,86,'37_g2',235,'crop=704:396:370:0'],[338,91,'37_g2',342,'crop=690:388:399:38']])
 edit('37_g3',covers=[[107,109,'37_g3',111,'crop=614:346:152:350'],[216,147,'37_g3',220,'crop=756:426:314:294'],[490,95,'37_g3',374,'crop=816:460:286:224']])
 edit('37_g4',covers=[[0,120,'37_g4',9,'crop=808:454:292:266'],[120,147,'37_g4',129,'crop=1040:586:166:134'],[267,49,'37_g4',276,'crop=752:424:342:82']])
 edit('37_g5',covers=[[0,160,'37_g5',8,'crop=944:532:0:188']])
 edit('40_g1',covers=[[154,23,'forks',0,'']])
 save(cut/'decisions.json',c)
 for k in c:window(k)
 print('edit decisions',len(c))
if __name__=='__main__':tune()

