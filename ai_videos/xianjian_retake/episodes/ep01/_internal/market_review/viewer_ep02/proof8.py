from spot8 import *
from PIL import Image,ImageDraw,ImageFont
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd'if b else '')+'.ttc',n)
def board(name,title,rows):
 W=1440;H=123+len(rows)*365+24
 sheet=Image.new('RGB',(W,H),'#101821'); dr=ImageDraw.Draw(sheet)
 dr.text((36,20),'EP02    /    余杭集市      +      '+title,font=font(36,1),fill='#fcf9f0')
 dr.text((38,80),'时间取自 05:07.92 审片版。各行从左向右看，标有「原片」的画面取自剪辑前的对应帧。',font=font(21),fill='#a3b8ca')
 cap=cv2.VideoCapture(str(f))
 for ri,(label,frames) in enumerate(rows):
  y=ri*365+123
  dr.line((36,y,W-36,y),fill='#2b4358',width=2)
  dr.text((36,y+10),label,font=font(27,1),fill='#faddae')
  for j,(t,desc) in enumerate(frames):
   pos=round(t*24);x=36+460*j
   if desc.startswith('原片'):
    c=max((x for x in d['edits'] if x['start']<=pos),key=lambda x:x['start']);raw=cv2.VideoCapture(str(c['source']));raw.set(1,pos-c['start']+c['frames'][0]);ok,im=raw.read();raw.release()
   else:cap.set(1,pos);ok,im=cap.read()
   assert ok;sheet.paste(Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).resize((448,252),Image.Resampling.LANCZOS),(x,y+56))
   dr.text((x,y+316),'%02d:%05.2f'%(pos//1440,pos/24%60),font=font(21,1),fill='#8edbce')
   dr.text((x+115,y+315),desc,font=font(21),fill='#e1ebf3')
 cap.release();sheet.save(r/(name+'.jpg'),quality=93,subsampling=0)
board('ep02_cut_review','剪辑与前后衔接',[
('S7  收钱和出门之间少了一段动作',[(13.46,'双手还在衣襟前'),(13.50,'已在门口，双手垂下'),(15.76,'转眼又回到灶台边')]),
('S8  同一场井边对话，三个人的位置突然变了',[(47.79,'逍遥在井边，紫衣在后面'),(47.83,'紫衣已弯腰凑到盆前'),(58.8,'逍遥在树边，紫衣已提桶')]),
('S10 → S11  丁伯的话还没说完，画面已经到了秀兰家',[(157.8,'丁伯说「你也这么大了」'),(159.3,'说到工作，逍遥已站在别处'),(161.54,'话音落在秀兰的脸上')]),
('S11  同一帧对照，镜像修正了白巾，却让两个人换边',[(167.6,'谈话时秀兰在左，逍遥在右'),(179.05,'原片，秀兰仍在左边'),(179.05,'成片，秀兰移到了右边')]),
('S14 → S16  码头左右颠倒。最后两格只差一帧，前景的逍遥消失了',[(232.44,'前面看到的河埠，房在左'),(306.04,'人还站在岸边，房在右'),(306.08,'接上近乎同构图的空镜')])
])
board('ep02_take_review','原片与表演细节',[
('S9  跳绳的孩子在逍遥身后，转眼又在他面前',[(127.5,'在树下，孩子在背后'),(127.71,'已在孩子旁边'),(133.59,'又回到树下，孩子仍在背后')]),
('S11  秀兰说到甜粥，锅和勺子直接浮现在她脑后',[(173.71,'身后是院墙'),(174.76,'背景变成冒热气的锅'),(175.38,'背景又变回院墙')]),
('S13  香兰的脸色突然变红，笑容还没出来，颜色先变了',[(219.08,'起初肤色'),(220.71,'红色覆盖眼下和鼻梁'),(225.29,'红色持续到笑出来')]),
('S15 → S16  右肩的白巾变成了打结的背带',[(267.08,'离开肉摊，白巾平搭'),(276.6,'果摊前出现粗绳结'),(290.0,'隔壁摊又变回平搭')]),
('S16  从果摊到菜摊，原片凭空多出一大袋红果，成片用裁切遮住了',[(284.3,'接过一枚红果'),(287.0,'原片，手上多出整袋水果'),(287.0,'成片，裁掉了拿袋子的手')])
])


