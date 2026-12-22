from pathlib import Path
import json, hashlib, math, re, subprocess
from PIL import Image,ImageDraw,ImageFont

REPO=Path(__file__).resolve().parents[6]
P=Path(__file__).resolve().parents[1]
R=P.parent.parent/'02_topic'/P.name
FONT=REPO/'.cache/fonts/misans'
BG='#FBFBFD';INK='#1D1D1F';SUB='#6E6E73';ACC='#C2410C';AMBER='#D97706';GRAY='#D9D9DE'
W,H=1080,1920
def font(size,bold=False):return ImageFont.truetype(str(FONT/('MiSans-Bold.ttf' if bold else 'MiSans-Regular.ttf')),size)
def write(path,data):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def text(draw,xy,value,size=52,fill=INK,bold=False,maxw=950):
    f=font(size,bold);x,y=xy
    words=value.split(' ') if ' ' in value else list(value);line='';rows=[]
    for word in words:
        test=line+(' ' if ' ' in value and line else '')+word
        if draw.textlength(test,font=f)>maxw and line:rows.append(line);line=word
        else:line=test
    if line:rows.append(line)
    for n,row in enumerate(rows):draw.text((x,y+n*int(size*1.27)),row,font=f,fill=fill)
    return len(rows)*int(size*1.27)

DATA=[
('设计定型','Design finalized',['CR450'],['CR450'],'news','新华社 · 2026-12-05 报道','Xinhua · reported Dec 5, 2026'),
('更快，改变什么','What could faster trains change?',['400 km/h','运营目标'],['400 km/h','Operating target'],'speed','CR450设计目标','CR450 design target'),
('城市之间的时间','Time between cities',['成都站','重庆北站','约292公里','约50分钟','现有最快约1小时'],['Chengdu station','Chongqing North','292 km','About 50 min','Existing fastest: about 1 hour'],'map','成渝中线：线路规划；现有与规划站点不同','Central line planning; existing services use different stations'),
('行程更好安排','More room for life',['探亲','出差','周末'],['Family','Business','Weekends'],'life','生活影响：作者展望','Everyday impact: a possibility'),
('看整段行程','The whole journey matters',['到站','候车','接驳'],['Reach station','Wait','Onward travel'],'journey','站间时间 ≠ 门到门时间','Station-to-station is not door-to-door'),
('世界运营参照','International reference points',['日本 E5','法国 TGV INOUI','320 km/h'],['Japan E5','France TGV INOUI','320 km/h'],'world','JR东日本 / SNCF：代表资料，非全球排名','JR East / SNCF: representative services, not a full ranking'),
('已运营的速度','Already in service',['中国高铁','350 km/h'],['China','350 km/h'],'china','UIC：高速铁路资料','UIC: high-speed rail project overview'),
('下一步的目标','The next operating target',['CR450','400 km/h','运营目标'],['CR450','400 km/h','Operating target'],'target','已运营与未来目标分别呈现','Established service and future target shown separately'),
('更快，也要刹住','Faster, and able to stop',['400 → 0','≤6500米','紧急制动要求'],['400 → 0','≤6,500 m','Emergency braking requirement'],'brake','原理示意：要求上限，非实测轨迹','Conceptual illustration: requirement, not measured trajectories'),
('同一个制动上限','The same distance limit',['CR400：350 → 0','CR450：400 → 0','≤6500米'],['CR400: 350 → 0','CR450: 400 → 0','≤6,500 m'],'compare','干燥、平直线路条件 · 人民日报 2026-08-19','Dry, straight, level track · People’s Daily, Aug 19, 2026'),
('提速，上限不放宽','Faster, same stopping-distance limit',['速度提高','制动上限不变'],['Higher speed','Same distance limit'],'limit','同一规定条件下的设计要求','Design requirements under the specified conditions'),
('自豪，来自做到','Pride in engineering progress',['更快','刹得住'],['Faster','Able to stop'],'engineering','试验历史资料，非定型评审现场','Archive testing, not the design-review event'),
('把时间留给生活','More time for life',['家人','生活'],['People we love','Time for life'],'close','AI配音 · 字体MiSans · 资料截至2026-12-06','AI narration · MiSans font · Sources as of Dec 6, 2026')]

def prepare():
    a=P/'assets';a.mkdir(exist_ok=True)
    for src,name in [(R/'assets/source/01_train_constraints/01_jan2025_type_test.jpg','test.jpg'),(R/'assets/source/01_train_constraints/02_feb2025_test_staff.jpg','staff.jpg')]:
        target=a/name
        if not target.exists():target.write_bytes(src.read_bytes())
    source=R/'assets/source/01_train_constraints/05_cctv_20261205.mp4'
    q=a/'cctv_33.png'
    if not q.exists():subprocess.run(['ffmpeg','-v','error','-ss','33','-i',str(source),'-frames:v','1',str(q)],check=True)

def train(d,x,y,width=260,color=AMBER):
    d.rounded_rectangle((x,y,x+width,y+92),radius=32,fill=color)
    for a in range(4):d.rounded_rectangle((x+25+a*width/5,y+18,x+55+a*width/5,y+43),radius=5,fill=BG)
    d.line((x-20,y+108,x+width+20,y+108),fill=GRAY,width=5)

def image_panel(canvas,file,y=420,height=660):
    photo=Image.open(file).convert('RGB');photo.thumbnail((960,height))
    canvas.paste(photo,((W-photo.width)//2,y+(height-photo.height)//2))

def render(index,lang):
    title=DATA[index][0 if lang=='zh' else 1];labels=DATA[index][2 if lang=='zh' else 3];mode=DATA[index][4];source=DATA[index][5 if lang=='zh' else 6]
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    text(d,(70,90),'热点相迎 / CR450' if lang=='zh' else 'IN THE NEWS / CR450',26,SUB)
    text(d,(70,177),title,66,INK,True)
    d.rectangle((70,327,155,335),fill=AMBER)
    if mode in ['news','engineering','close','speed']:
        image_panel(im,P/'assets'/('staff.jpg' if mode=='engineering' else 'cctv_33.png' if mode in ['speed','close'] else 'test.jpg'))
        for k,label in enumerate(labels):text(d,(74,1190+k*140),label,100 if mode=='speed' and k==0 else 60,ACC if k==0 else INK,True)
        if mode=='news':text(d,(74,1410),'试验历史资料' if lang=='zh' else 'Archive testing',32,SUB)
    elif mode=='map':
        d.line((170,650,860,930),fill=AMBER,width=11)
        for (x,y),label in zip([(170,650),(860,930)],labels[:2]):
            d.ellipse((x-20,y-20,x+20,y+20),fill=ACC);text(d,(90 if x<500 else 610,y-130),label,45,INK,True,maxw=380)
        text(d,(290,770),labels[2],42,SUB)
        text(d,(75,1130),labels[3],108,ACC,True)
        text(d,(75,1320),labels[4],42,INK)
        text(d,(75,1440),'规划站间时间' if lang=='zh' else 'Planned station-to-station time',32,SUB)
    elif mode in ['life','journey']:
        for k,label in enumerate(labels):
            y=490+k*290;d.rounded_rectangle((75,y,1005,y+210),radius=30,fill='#F2F2F5');train(d,105,y+60,170);text(d,(350,y+64),label,62,INK,True,maxw=590)
        if mode=='journey':d.line((200,680,200,1230),fill=AMBER,width=6)
    elif mode in ['world','china','target']:
        if mode=='world':
            for k,label in enumerate(labels[:2]):
                y=540+k*410;text(d,(75,y),label,52,INK,True);d.rounded_rectangle((75,y+115,843,y+177),radius=16,fill=GRAY);text(d,(75,y+210),labels[2],85,ACC,True)
        else:
            train(d,95,520,850)
            for k,label in enumerate(labels):text(d,(75,850+k*190),label,118 if k==1 else 56,ACC if k==1 else INK,True)
            if mode=='target':d.line((75,1465,1005,1465),fill=GRAY,width=4)
    elif mode in ['brake','compare','limit']:
        if mode=='brake':
            train(d,80,560,350);d.line((80,790,980,790),fill=GRAY,width=7);d.rectangle((963,710,975,838),fill=ACC)
            for k,label in enumerate(labels):text(d,(75,940+k*160),label,94 if k<2 else 46,ACC if k==1 else INK,True)
        elif mode=='compare':
            for k,label in enumerate(labels[:2]):
                y=520+k*360;text(d,(75,y),label,55,INK,True);d.line((85,y+200,970,y+200),fill=GRAY,width=7);train(d,90,y+75,290,AMBER if k else '#A1A1A6');d.rectangle((957,y+135,975,y+240),fill=ACC)
            text(d,(75,1300),labels[2],110,ACC,True)
        else:
            for k,label in enumerate(labels):text(d,(75,550+k*500),label,62,INK,True)
            d.line((100,760,900,760),fill=AMBER,width=14);d.polygon([(900,760),(840,725),(840,795)],fill=AMBER)
            d.line((100,1260,900,1260),fill=GRAY,width=12);d.rectangle((890,1215,905,1305),fill=ACC)
    text(d,(75,1580),source,26,SUB,maxw=920)
    d.line((75,1680,1005,1680),fill=GRAY,width=2)
    text(d,(75,1740),'字幕安全区' if lang=='zh' else 'Narration subtitle safe area',28,'#AEAEB2')
    target=P/f'_internal/design/{lang}/l{index+1:02}.png';target.parent.mkdir(parents=True,exist_ok=True);im.save(target)
    return {'line_id':f'l{index+1:02}','shot':str(target.relative_to(REPO)).replace('\\','/'),'title':title,'labels':labels,'source':source,'mode':mode,'width':1080,'height':1920,'caption_safe_y':1680}

def main():
    prepare();out={lang:[render(n,lang) for n in range(13)] for lang in ['zh','en']}
    write(P/'production/design_frames.json',out)
    shots=[]
    for n,item in enumerate(DATA):
        key=f'V{n+1:02}';line=f'l{n+1:02}';mode=item[4]
        shots.append({'key':key,'line_ids':[line],'mode':mode,'estimated_seconds':7,'frames':{lang:out[lang][n]['shot'] for lang in out},'motion':{'news':'实车新闻视频通过，保留全幅并标历史画面','speed':'实车行进，400目标随口播出现','map':'两城固定，线路从成都描到重庆，站间计时出现，非精确线路图','life':'生活目的依次出现，连到城市交通节点','journey':'起点、候车、接驳逐段点亮，整段时钟继续走','world':'代表服务条形依次出现，相同320运营上限，不竞速','china':'350已运营独立卡，列车图沿线路行进','target':'400未来目标以独立状态进入，不并列已运营排名','brake':'列车沿示意轨道减速，终点标上限；运动非实测数据','compare':'350与400两组要求同终点，干燥平直条件常驻；非车辆实际运动拟合','limit':'速度箭头延长，制动距离界标保持固定','engineering':'历史试验人员素材与实车切换，关联速度和制动要求','close':'真实列车行进接城市节点，家人生活词简短收束'}[mode],'source_role':'news_or_archive' if mode in ['news','speed','engineering','close'] else 'authored_schematic','actual_video_reviewed':False})
    write(P/'storyboard.json',{'schema_version':1,'format':{'width':1080,'height':1920},'shots':shots,'design_scope':'static frames and motion plan; not rendered video','source_video_candidates':{'M05':[[30,38],[105,114]],'status':'not_continuously_reviewed'}})
    files=[P/'storyboard.json',Path(__file__)]+[REPO/x['shot'] for lang in out for x in out[lang]]+[P/'assets/test.jpg',P/'assets/staff.jpg',P/'assets/cctv_33.png',R/'assets/source/01_train_constraints/05_cctv_20261205.mp4']
    write(P/'production/design_references.json',{'files':[{'path':q.relative_to(REPO).as_posix(),'sha256':sha(q)} for q in files]})
    print('26 bilingual design frames; storyboard and references created')
if __name__=='__main__':main()
