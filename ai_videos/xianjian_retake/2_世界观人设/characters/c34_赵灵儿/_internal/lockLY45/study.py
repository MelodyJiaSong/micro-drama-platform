from boards import *
roles=li/'赵灵儿人物卡_LY40与LY31'
items=[['A02','A03','A06','A07'],['A08','E03','E04','E05'],['E06','E07','E08','E09']]
def drawstudy(j):
 k='c'+str(j);g=w/'layout'/(k+'.png')
 if not g.exists():
  fs=[roles/(z+'.png')for z in items[j]]
  args=sum([['-i',f]for f in fs],[])
  chain=';'.join(f'[{i}:v]scale=640:960,setsar=1[a{i}]'for i in range(4))+';[a0][a1][a2][a3]xstack=inputs=4:layout=0_0|640_0|0_960|640_960[out]'
  ff(*args,'-filter_complex_threads','1','-filter_complex',chain,'-map','[out]','-frames:v',1,g)
 make(k,'编辑第二张竖版2:3的四格照片。保持第二张严格等分两行两列，每格位置、头的朝向、肩部姿势、视线和表情不变，各格中线无缝拼接，无文字。只把第二张四格里演员的五官精确更新为第一张LY45的脸。'+look+'\n四格的表演和朝向从左上、右上、左下、右下依次为：'+['头向画面左斜侧、右斜侧、稍仰头看向左上、低头垂眸。','背对镜头回眸浅笑、安静聆听不笑、好奇提问、顽皮忍笑。','开口惊喜、紧张警觉、垂眸忍泪、神情坚毅。'][j],[src,g])
if __name__=='__main__':
 for j in range(3):drawstudy(j)
