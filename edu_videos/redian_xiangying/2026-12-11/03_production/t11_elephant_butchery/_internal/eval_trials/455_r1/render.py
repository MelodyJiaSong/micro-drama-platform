from pathlib import Path
import json, math, re, hashlib
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
INP=ROOT.parent/'input'
TASK=json.loads((INP/'task.json').read_text(encoding='utf-8-sig'))
if (ROOT/'FROZEN.json').exists():
    raise SystemExit('Candidate frozen. Render into a new authorized candidate directory instead.')
W,H=1080,1920
BG='#10272B'; FG='#FFF7E7'; MUT='#B8C9C6'; ACC='#F6B85C'; INK='#152C2E'
ASSETS={a['id']:a for a in TASK['inputs']['assets']}
IM={k:Image.open(v['path']).convert('RGB') for k,v in ASSETS.items()}
REG=TASK['fonts']['regular']; BOLD=TASK['fonts']['bold']
def font(n,b=False): return ImageFont.truetype(BOLD if b else REG,n)
bindings=[]; previews=[]; captions=[]; compositions=[]
for p in ['native','phone','clean_frames']: (ROOT/p).mkdir(exist_ok=True)
ops=[]
class RecordingDraw:
    def __init__(self, image): self.base=ImageDraw.Draw(image)
    def __getattr__(self, name):
        fn=getattr(self.base,name)
        if name not in ['multiline_text','polygon','line','rectangle','rounded_rectangle','ellipse']: return fn
        def call(*args,**kwargs):
            kw=dict(kwargs)
            if 'font' in kw:
                f=kw['font']; kw['font']={'path':f.path,'size':f.size}
            ops.append({'operation':name,'args':args,'kwargs':kw})
            return fn(*args,**kwargs)
        return call
def txt(x,y,s,size=40,fill=FG,b=False,anchor=None):
    d.multiline_text((x,y),s,font=font(size,b),fill=fill,spacing=12,anchor=anchor)
def line(points,fill=ACC,width=5): d.line(points,fill=fill,width=width)
def arrow(a,b,fill=ACC,width=5):
    line([a,b],fill,width); ang=math.atan2(b[1]-a[1],b[0]-a[0]); n=18
    d.polygon([b,(b[0]-n*math.cos(ang-.55),b[1]-n*math.sin(ang-.55)),(b[0]-n*math.cos(ang+.55),b[1]-n*math.sin(ang+.55))],fill=fill)
def ring(x,y,r=23): d.ellipse((x-r,y-r,x+r,y+r),outline=ACC,width=5)
def photo(src,box,crop=None,tag=None):
    a=IM[src]; crop=tuple(crop) if crop else (0,0,a.width,a.height)
    a=a.crop(crop); x,y,bw,bh=box; k=min(bw/a.width,bh/a.height)
    nw,nh=round(a.width*k),round(a.height*k); px=x+(bw-nw)//2; py=y+(bh-nh)//2
    im.paste(a.resize((nw,nh),Image.Resampling.LANCZOS),(px,py))
    ops.append({'operation':'image','source_id':src,'crop_px':crop,'placement_px':[px,py,nw,nh]})
    curr.append({'source_id':src,'source_view':tag or src,'crop_px':crop,'placement_px':[px,py,nw,nh],'uniform_scale':k})
    return lambda sx,sy:(px+(sx-crop[0])*k,py+(sy-crop[1])*k)
def header(k,title,identity='研究解释'):
    txt(64,70,('01 / 石片的锋刃' if k in ['V01','V02','V03','V04','V05','V06','V07'] else '02 / 现场的线索'),31,MUT)
    txt(64,142,title,70,FG,True)
    txt(64,250,identity,30,ACC)
def footer(credits):
    y=1730
    for c in credits: txt(64,y,c,27,MUT); y+=37
    txt(64,1852,'石头怎样取象肉  /  '+shot,25,MUT)
def subtitle(s):
    rows=s.split('\n'); assert len(rows)<=2
    for r in rows: assert d.textlength(r,font=font(96,True))<=820,(shot,r)
    hh=112*len(rows); bottom=1660; y=bottom-hh
    d.rounded_rectangle((102,y-18,978,bottom+8),radius=18,fill=BG)
    for n,r in enumerate(rows):
        tw=d.textlength(r,font=font(96,True)); txt((1080-tw)/2,y+n*112,r,96,FG,True)
def note(x,y,s): txt(x,y,s,32,MUT)
def stone(poly,fill='#9BA9A0',edge=None):
    d.polygon(poly,fill=fill)
    if edge: line(edge,ACC,13)
def principle(y=460):
    # Deliberately schematic geometry; no ancient action, texture or specimen claim.
    stone([(100,y+70),(310,y),(440,y+220),(330,y+480),(130,y+400)],'#677F7D')
    line([(180,y+90),(330,y+200),(210,y+380)],'#9EB0A9',6)
    stone([(650,y+70),(910,y+180),(860,y+430),(585,y+350)],'#A7B8AB',[(910,y+180),(860,y+430),(585,y+350)])
    arrow((455,y+240),(565,y+240))
    txt(145,y+530,'原石',44,FG,True); txt(675,y+530,'石片',44,FG,True)
    txt(620,y+650,'锋利边缘',48,ACC,True)
    arrow((775,y+638),(851,y+427))
    note(64,y+825,'原理示意 · 形状与距离不代表实物比例')

script={m.group(1):m.group(2) for m in re.finditer(r'^- (l\d+): (.+)$',(INP/'script.md').read_text(encoding='utf-8-sig'),re.M)}
# These cue boundaries preserve every supplied spoken character, including punctuation.
CUES={
'l01':['两百六十万年前，','古人类怎么靠石头，','从一头约十吨重的','象尸上取肉？'],
'l02':['十二月九日','《自然》的新研究，','分析了埃塞俄比亚','象骨旁的','数百件石器。'],
'l03':['关键是','敲下来的石片，','锋利的边缘','能割东西。'],
'l04':['这里有些石片，','至今还能','拼回原石。'],
'l05':['敲出新的刃口，','就有了','能切割的工具。'],
'l06':['再看象的肋骨：','上面有细痕，','论文作者认为','是石器切出来的。'],
'l07':['石片能切，','骨上也留下了痕迹。','下一条，','我们贴近看','这个现场。'],
'l08':['古人类怎么','用石头取象肉？','埃塞俄比亚这处','约两百六十万年前','的遗址，','留下了线索。'],
'l09':['把象的肋骨放大，','能看到几道','并排的细痕。'],
'l10':['研究者结合','这些细痕','和里面的细条纹，','判断是石器切痕。'],
'l11':['石片能拼回去，','再看石器','和象骨的位置，','研究者认为，','他们当时就在','象尸旁','敲出了利刃。'],
'l12':['石片能切肉，','骨头上也有切痕，','这些线索就对上了。'],
'l14':['但象是不是','他们杀的，','是不是一起分食，','目前还不能确定。']}
REP={
'V01':'象尸上取肉？','V02':'数百件石器。','V03':'锋利的边缘\n能割东西。',
'V04':'拼回原石。','V05':'能切割的工具。','V06':'论文作者认为\n是石器切出来的。',
'V07':'石片能切，','V08':'留下了线索。','V09':'并排的细痕。',
'V10':'判断是石器切痕。','V11':'象尸旁\n敲出了利刃。','V12':'石片能切肉，','V14':'目前还不能确定。'}

for sh in TASK['shot_intents']:
    shot=sh['key']; curr=[]; ops=[]
    im=Image.new('RGB',(W,H),BG); d=RecordingDraw(im)
    if shot=='V01':
        header(shot,'石头，怎么取象肉？','真实发掘照片 · 原图已有彩色标记')
        p=photo('M01',(0,360,1080,950),(800,0,2779,1677))
        txt(64,360,'260万年前',66,FG,True)
        txt(130,760,'石器',42,ACC,True)
        arrow((240,808),p(1510,902))
        txt(800,990,'肋骨',42,ACC,True)
        arrow((800,1040),p(2070,1140))
        d.rectangle((50,1230,1030,1370),fill=BG)
        txt(64,1242,'约10吨* 的象尸',56,ACC,True)
        note(64,1316,'*模型估重；完整肢骨未保存')
        footer(['照片 David R. Braun · CC BY-SA 4.0','研究：Braun et al., Nature 2026'])
    elif shot=='V02':
        header(shot,'发现被写进新研究','现代遗址航拍 · 源视频静帧')
        photo('M06',(0,370,1080,720))
        txt(64,1100,'2026年12月9日',66,ACC,True)
        note(64,1190,'《自然》论文发表日期')
        txt(64,1270,'埃塞俄比亚 · AT2',46,FG,True)
        footer(['航拍 David Feary · CC BY-SA 4.0','研究：Braun et al., Nature 2026'])
    elif shot=='V03':
        header(shot,'敲下石片，获得锋刃','原理示意 · 不复原本次敲击过程')
        principle(390)
        footer(['示意：本次绘制，依据输入 F03','研究：Braun et al., Nature 2026'])
    elif shot=='V04':
        header(shot,'有些石片，还能拼合','真实拼合图 · 论文面板 b')
        p=photo('M05',(36,420,1008,730),(0,0,392,246),'M05b')
        txt(64,330,'看上方已拼合部分',40,ACC,True)
        arrow((590,385),p(245,54))
        note(64,1180,'颜色与拼合关系沿用原图')
        note(64,1235,'保留原比例尺；输入未提供该尺单位')
        note(64,1290,'部分拼合 ≠ 完整复原原石')
        footer(['图：Braun et al., Nature 2026 · CC BY 4.0'])
    elif shot=='V05':
        header(shot,'新的刃口，就能切割','原理示意 · 表达石片的切割能力')
        stone([(230,475),(800,390),(930,815),(720,1145),(235,1020)],'#9AAFA4',[(930,815),(720,1145),(235,1020)])
        line([(300,550),(620,650),(720,1030)],'#637E79',7)
        txt(80,1160,'薄而锋利的边缘',52,ACC,True)
        arrow((580,1150),(730,1100))
        note(64,1320,'原理示意 · 非本次标本，不代表实物比例')
        footer(['示意：本次绘制，依据输入 F03','研究：Braun et al., Nature 2026'])
    elif shot=='V06':
        header(shot,'骨上也留下了痕迹','真实肋骨局部 · 作者解释为石器切痕')
        p=photo('M02',(30,390,1020,850))
        txt(64,1235,'原图放大框：细痕所在处',40,ACC,True)
        arrow((820,1220),p(1450,860))
        note(64,1320,'原图含 5 cm 与 2 mm 比例尺')
        footer(['照片 Jessica Thompson · CC BY-SA 4.0','研究解释针对这件肋骨，不扩至全部骨骼'])
    elif shot=='V07':
        header(shot,'石片与骨痕，接上了','研究解释 · 从能力回到本次现场')
        photo('M03',(50,360,330,970),(962,0,1200,783),'M03g')
        txt(72,1340,'肋骨标本 g',34,FG,True)
        photo('M04',(445,365,570,590))
        txt(470,320,'已拼合石器',34,FG,True)
        photo('M02',(445,960,570,400),(966,660,1855,1287),'M02inset')
        txt(470,1370,'骨痕局部',34,ACC,True)
        footer(['骨图 Braun et al., Nature 2026 · CC BY 4.0','石器 Niguss Baraki / 骨痕 J. Thompson','后两图 CC BY-SA 4.0；比例尺随原图保留'])
    elif shot=='V08':
        header(shot,'线索留在同一个现场','真实发掘照片 · 埃塞俄比亚 AT2')
        p=photo('M01',(0,360,1080,960),(900,0,2779,1677))
        txt(64,360,'约260万年前',64,FG,True)
        txt(110,780,'石器',42,ACC,True)
        arrow((230,830),p(1510,902))
        txt(800,1000,'肋骨',42,ACC,True)
        arrow((800,1050),p(2070,1140))
        d.rectangle((50,1220,1030,1380),fill=BG)
        txt(64,1245,'象骨旁，也有石器',54,ACC,True)
        note(64,1325,'源图彩色标记沿用原样')
        footer(['照片 David R. Braun · CC BY-SA 4.0','研究：Braun et al., Nature 2026'])
    elif shot=='V09':
        header(shot,'贴近看：并排的细痕','真实肋骨局部 · 原图放大框')
        photo('M02',(54,330,972,415),(0,0,1877,800),'M02overview')
        p=photo('M02',(54,740,972,650),(966,660,1855,1287),'M02inset')
        txt(64,680,'细痕',38,ACC,True)
        arrow((225,709),p(1432,870)); arrow((305,709),p(1770,875))
        footer(['照片 Jessica Thompson · CC BY-SA 4.0','原图 2 mm 尺保留；仅等比放大，无补画'])
    elif shot=='V10':
        header(shot,'为什么判断为切痕？','研究解释 · 细痕形态与内部细条纹')
        p=photo('M03',(54,400,605,700),(448,507,659,727),'M03e')
        txt(65,335,'论文 e 面板（原图）',34,FG,True)
        txt(688,400,'原理示意',35,ACC,True)
        # Diagram is in a separate, solid bordered area, never painted onto the photograph.
        d.rounded_rectangle((690,470,1020,1040),radius=20,fill='#F4EBDD')
        d.polygon([(748,510),(884,510),(964,1000),(828,1000)],fill='#7C8B84')
        for x in range(770,878,21): d.line([(x,535),(x+70,965)],fill='#273F3C',width=5)
        txt(706,1060,'沟槽内细条纹',32,ACC)
        note(64,1170,'右侧仅解释原理，不是原图新增细节')
        note(64,1220,'左图低清；内部条纹不能在手机上逐条确认')
        note(64,1270,'原图黑色比例尺保留；输入未给单位')
        footer(['图：Braun et al., Nature 2026 · CC BY 4.0','示意：本次绘制，依据输入 F05'])
    elif shot=='V11':
        header(shot,'拼合，再对应发现位置','研究解释 · 支持象尸旁现场造刃')
        p=photo('M05',(395,345,645,1040),(401,0,682,418),'M05map')
        photo('M05',(48,410,330,220),(0,0,392,246),'M05b')
        txt(55,347,'拼合图 b',37,FG,True)
        txt(48,725,'位置图 a',39,ACC,True)
        txt(48,850,'骨骼轮廓',37,FG,True)
        arrow((240,910),p(562,135))
        txt(48,1020,'拼合连线',37,ACC,True)
        arrow((240,1080),p(450,310))
        note(48,1250,'原位置图含')
        note(48,1300,'0—2 m 尺')
        footer(['图：Braun et al., Nature 2026 · CC BY 4.0','图中位置与连线沿用原图；未重排文物'])
    elif shot=='V12':
        header(shot,'线索对上了','研究解释 · 切割能力与本次骨痕相互支持')
        photo('M04',(50,350,640,660))
        txt(750,520,'石片',53,FG,True)
        txt(750,600,'能切',53,ACC,True)
        arrow((810,740),(810,870))
        p=photo('M02',(280,1020,750,375),(966,660,1855,1287),'M02inset')
        txt(55,1100,'骨上\n细痕',48,ACC,True)
        arrow((220,1140),p(1435,860))
        footer(['石器 Niguss Baraki · CC BY-SA 4.0','骨痕 Jessica Thompson · CC BY-SA 4.0','本次作者解释为切痕；不证明每件石器用途'])
    elif shot=='V14':
        header(shot,'证据的边界，也要留下','研究边界 · 不从取肉推定猎杀或共享')
        photo('M01',(0,345,1080,725),(800,100,2779,1677))
        txt(65,1120,'象是他们杀的吗？',52,FG,True)
        txt(65,1190,'未确定',54,ACC,True)
        txt(65,1280,'是不是一起分食？',52,FG,True)
        txt(680,1280,'未确定',52,ACC,True)
        footer(['照片 David R. Braun · CC BY-SA 4.0','研究边界：Braun et al., Nature 2026'])
    clean=ROOT/'clean_frames'/f'{shot}.png'; im.save(clean)
    clean_ops=list(ops)
    subtitle(REP[shot])
    native=ROOT/'native'/f'{shot}.png'; phone=ROOT/'phone'/f'{shot}.png'
    im.save(native); im.resize((360,640),Image.Resampling.LANCZOS).save(phone)
    previews.append({'shot':shot,'scene':sh['scene'],'t':sh['t'],'end':sh['end'],'image':str(native),'phone':str(phone)})
    compositions.append({'shot':shot,'canvas':[W,H],'background':BG,'clean_frame':str(clean),'layers_in_paint_order':clean_ops,'dialogue_layer_operations':ops[len(clean_ops):],'renderer':str(Path(__file__).resolve()),'notes':'Source images and fonts reside only in the authorized input. Coordinates are native pixels. Diagram geometry and annotations are separately recorded drawing operations.'})
    bs=[]
    for c in curr:
        a=ASSETS[c['source_id']]
        bs.append({'shot':shot,'source_id':c['source_id'],'source_view':c['source_view'],'crop_or_transform':{'crop_px':c['crop_px'],'placement_px':c['placement_px'],'interpolation':'Lanczos; no stretch, generative fill or detail painting','uniform_scale':c['uniform_scale']},'scale_preservation':'Source ratio preserved uniformly; source scale bars retained within stated crops. No unit inferred for unlabelled bars.','credit':a['credit']+' · '+a['license'],'source_page':a['source_page']})
    if shot=='V10': bs.append({'shot':shot,'source_id':'diagram','crop_or_transform':'Separate right-hand principle diagram [690,470,330,570]; longitudinal internal striation concept; no photograph modification','scale_preservation':'Not to scale; labelled 原理示意','credit':'本次绘制，依据输入 F05'})
    if not bs: bs=[{'shot':shot,'source_id':'diagram','crop_or_transform':'Pillow geometric principle diagram; no specimen reconstruction','scale_preservation':'Not to scale; labelled on image','credit':'本次绘制，依据输入 '+','.join(sh['fact_ids'])}]
    bindings.extend(bs)
    lid=sh['line_ids'][0]; cues=CUES[lid]; assert ''.join(cues)==script[lid],lid
    total=sum(len(c) for c in cues); t=sh['t']; out=[]
    for i,c in enumerate(cues):
        dur=(sh['end']-sh['t'])*len(c)/total
        # split into at most 2 rows, keeping 96px and <=820px width
        rows=[]; row=''
        for ch in c:
            if d.textlength(row+ch,font=font(96,True))>820: rows.append(row); row=ch
            else: row+=ch
        if row: rows.append(row)
        assert len(rows)<=2,(lid,c)
        out.append({'t':round(t,4),'end':round(sh['end'] if i==len(cues)-1 else t+dur,4),'text':c,'lines':rows}); t+=dur
    captions.append({'shot':shot,'line_id':lid,'verbatim':script[lid],'font_px':96,'max_width_px':820,'max_lines':2,'bottom_margin_px':260,'timing_basis':'proportional character allocation within fixed shot; no audio generated','representative_cue':REP[shot],'cues':out})

for name,obj in [('preview.json',previews),('source_bindings.json',bindings),('caption_plan.json',captions),('composition.json',compositions)]:
    (ROOT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'native':13,'phone':13,'source_bindings':len(bindings),'caption_shots':len(captions)},ensure_ascii=False))
