from see_cast import *
import shutil
screen=w/'screen';screen.mkdir(exist_ok=True)
lines={4:'好饿！怎么还不送吃的过来？',5:'这房间看起来蛮舒服的。',6:'我不是要钱，我只想讨些酒喝。',41:'公子，您放了小姐吧！',42:'马儿快跑，马儿快跑！',43:'哥哥都不跟我玩。',44:'要看精彩的表演赶紧来！',45:'他真的把剑吞到肚子里面吗？',46:'我派了好多人去找……',47:'饭做好了没，老伴？',48:'快好啦！就只会催。',49:'肚子好饿……',50:'买糖葫芦吗？',51:'上个月林家才办过绣球选亲。',52:'谁打得过林家大小姐？',53:'已经第五次了！',54:'两斤猪肉，四两葱花。',55:'算你四百文就行啦！',56:'比武招亲报名啊！',57:'菩萨保佑，保佑我女儿。',58:'西边的村子闹蛇妖。',59:'借我钱翻本好不好？',60:'唉，你被骗了！',61:'我又没钱配药……',62:'这次我是势在必得啊！',63:'少盖了，上次是谁啊？',64:'我乃太湖巨鲸帮少帮主赵海！',65:'癞蛤蟆想吃天鹅肉！',66:'铁口直断，不灵免钱。',67:'别挤啊！',68:'小姐加油！啊……不对。',69:'场上这男的下盘不稳。',70:'姑爷好！',71:'小姐在后花园赏月。'}
def extract(i):
 from tools.character_sheet import compose
 c=actor(i);master=raw(i);folder=c/'views'
 if i<=40:return
 folder.mkdir(exist_ok=True)
 W,H=Image.open(master).size
 assert W%3==0
 if not views(i).exists():
  args=[]
  for k,role in enumerate(['front','side','back']):
   args+=['-map','0:v','-vf',f'crop={W//3}:{H}:{k*(W//3)}:0','-frames:v',1,'-threads',1,folder/f'{c.name}_{role}.png']
  ff('-i',master,*args)
  compose(folder,c.name)
  shutil.copyfile(folder/f'{c.name}_front.png',c/(c.name+'.png'))
def prep(i):
 if not raw(i).exists():return
 extract(i)
 c=actor(i);nm=c.name.split('_',1)[1]
 f=c/'views'/(c.name+'_front.png')
 out=screen/f'c{i}.json'
 traits=roster[i][2] if i>40 else (c/(c.name+'.md')).read_text('utf8')[:470]
 demo=lines[i]
 prompt=f'古装武侠电影演员单人定妆试镜。以@图片1为人物面容、体态、衣着和发饰的唯一标准。干净浅灰无缝摄影棚，明亮柔光。竖幅，固定平视全身远景，头顶和鞋底一直留出空隙。只出现这一个人。前两秒自然看向镜头，以符合本人年龄气质的普通话说一句「{demo}」。随后原地自然向右转身，完整展示侧面，继续转至正背面，最后站稳。保留清晰自然的人声，整句只说一次，环境安静。无字幕，无文字，无音乐，无镜头移动，无切镜，不加道具和其他人。'
 data=dict(id=i,name=nm,prompt=prompt,line=demo,duration=5,ratio='9:16',model='seedance2.5',resolution='720p',source=f.relative_to(root).as_posix(),sha=sha(f),views=views(i).relative_to(root).as_posix(),sheet=sha(views(i)),stage='只为说话人物单人定妆并取得本人的声样，不制作剧集镜头。',scenes=read(w/'people.json')[str(i)],design=traits)
 if not out.exists():save(out,data)
 if i>40 and not (c/(c.name+'.md')).exists():
  (c/(c.name+'.md')).write_text(f'# {nm}\n\n{traits}。\n\n[正面](views/{c.name}_front.png) · [侧面](views/{c.name}_side.png) · [背面](views/{c.name}_back.png) · [三视图](views/{c.name}_views.png)\n\n试镜句　{demo}\n',encoding='utf8')
if __name__=='__main__':
 for i in lines:prep(i)
 print('prepared',len(list(screen.glob('c*.json'))))
