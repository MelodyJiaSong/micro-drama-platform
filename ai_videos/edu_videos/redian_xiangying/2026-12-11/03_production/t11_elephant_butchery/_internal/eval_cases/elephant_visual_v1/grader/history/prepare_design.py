"""生成本期静帧设计和制作输入；不渲染动态视频。"""
from pathlib import Path
import datetime
import hashlib
import json
import re
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[6]
FILM=Path(__file__).resolve().parents[1]
TOPIC=FILM.parent.parent/'02_topic'/FILM.name
def rel(p):return p.resolve().relative_to(ROOT).as_posix()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
ZH=[
 '两百六十万年前，古人类怎么靠石头，从一头约十吨重的象尸上取肉？',
 '十二月九日《自然》的新研究，分析了埃塞俄比亚象骨旁的数百件石器。',
 '关键是敲下来的石片，锋利的边缘能割东西。',
 '这里有些石片，至今还能拼回原石。',
 '敲出新的刃口，就有了能切割的工具。',
 '再看象的肋骨：上面有细痕，论文作者认为是石器切出来的。',
 '石片能切，骨上也留下了痕迹。下一条，我们贴近看这个现场。',
 '古人类怎么用石头取象肉？埃塞俄比亚这处约两百六十万年前的遗址，留下了线索。',
 '把象的肋骨放大，能看到几道并排的细痕。',
 '研究者结合这些细痕和里面的细条纹，判断是石器切痕。',
 '石片能拼回去，再看石器和象骨的位置，研究者认为，他们当时就在象尸旁敲出了利刃。',
 '石片能切肉，骨头上也有切痕，这些线索就对上了。',
 '锋利的石片让切肉成为可能，这个现场又留下了使用和造刃的证据。',
 '但象是不是他们杀的，是不是一起分食，目前还不能确定。'
]
EN=[
 'How could early humans get meat off a roughly ten-ton elephant carcass—with stone, 2.6 million years ago?',
 "A December ninth Nature study examines hundreds of stone tools beside elephant bones in Ethiopia.",
 'The cutting edge came from a sharp flake knocked off a rock.',
 'Some flakes still fit back onto the same original stone.',
 'Knocking off a fresh edge gives you a cutting tool.',
 'And the actual rib has tiny marks researchers interpret as stone-tool cuts.',
 "Sharp flakes made cutting possible. Next, let’s look closer at this particular site.",
 'How did early humans get elephant meat with stone? This 2.6-million-year-old site in Ethiopia holds clues.',
 'The rib has a group of tiny, parallel grooves.',
 'Those grooves and finer lines inside helped researchers identify them as stone-tool cuts.',
 'Some flakes fit back together. Where they were found among the bones suggests people were making stone tools right beside the carcass.',
 'That’s why researchers think people were making stone tools and cutting meat from this elephant at the same site.',
 'Sharp flakes made cutting possible. Here, bone marks and refits connect that ability to the carcass.',
 "But we can’t tell whether they hunted it, worked together, or shared the meat."
]
TITLES_ZH=['石头怎样取象肉','埃塞俄比亚 AT2','锋利的石片','还能拼回原石','切割靠刃缘','肋骨上的切痕','回到这次现场','同一个取肉现场','放大骨面细痕','研究者的判断','拼合与发现位置','在象尸现场造刃','能力与现场证据','仍然未知的事']
TITLES_EN=['Stone tools. Elephant meat.','Ethiopia · AT2','A sharp flake','Pieces that fit','A fresh cutting edge','Marks on the rib','Back to this site','One carcass, more clues','Look closer at the rib','The researchers’ interpretation','Refits and find locations','Making tools at the carcass','Ability meets site evidence','What remains unknown']
SUB_ZH=['约十吨 · 体重估算','12月9日 · 论文发表','原理示意','论文拼合图局部','原理示意','研究者解释为石器切痕','第一集 · 石片与骨痕','第二集 · 骨痕与拼合','原图局部 · 保留比例尺','论文显微图局部','原图分面板呈现','位置关系支持现场造刃','两项证据 · 同一具象尸','猎杀、合作、共享未证实']
SUB_EN=['Roughly ten tons · estimated','December 9 · study published','Principle diagram','Detail from the paper','Principle diagram','Interpreted as stone-tool cuts','Part 1 · flakes and bone marks','Part 2 · marks and refits','Source detail · scale preserved','Micrograph from the paper','Separate panels from the paper','Spatial evidence for tool-making','Two lines of evidence','Hunting and sharing unproven']
ASSETS=['M01','M06','diagram','M05b','diagram','M02','M03g','M01','M02inset','M03e','M05map','M04','M04','M01']
DESIGN_VERSION='design_v2'
CUES_ZH={
 0:['两百六十万年前，','古人类怎么\n靠石头，','从一头约十吨重的\n象尸上取肉？'],
 1:['十二月九日\n《自然》','的新研究，\n分析了埃塞俄比亚','象骨旁的\n数百件石器。'],
 2:['关键是\n敲下来的石片，','锋利的边缘\n能割东西。'],
 3:['这里有些石片，','至今还能\n拼回原石。'],
 4:['敲出新的刃口，','就有了能切割的\n工具。'],
 5:['再看象的肋骨：\n上面有细痕，','论文作者认为\n是石器切出来的。'],
 6:['石片能切，','骨上也留下了\n痕迹。','下一条，','我们贴近看\n这个现场。'],
 7:['古人类怎么用\n石头取象肉？','埃塞俄比亚这处\n约两百六十万年前','的遗址，\n留下了线索。'],
 8:['把象的肋骨放大，','能看到几道\n并排的细痕。'],
 9:['研究者结合\n这些细痕','和里面的细条纹，','判断是石器切痕。'],
 10:['石片能拼回去，','再看石器和\n象骨的位置，','研究者认为，','他们当时就在\n象尸旁','敲出了利刃。'],
 11:['石片能切肉，\n骨头上也有切痕，','这些线索\n就对上了。'],
 13:['但象是不是\n他们杀的，','是不是一起分食，','目前还不能确定。']
}
FACTS=[['F01','F02'],['F01','F03'],['F03'],['F06'],['F03'],['F05'],['F05','F06'],['F01'],['F05'],['F05'],['F06'],['F06'],['F05','F06'],['F10']]
POINTS=['P1']*7+['P1','P1','P1','P2','P2','P2','P2']
ledger=load(TOPIC/'_internal/media_ledger.json')
media={a['id']:a for a in ledger}
fonts=ROOT/'.cache/fonts'
FONT_ZH=fonts/'misans/MiSans-Regular.ttf'
FONT_ZHB=fonts/'misans/MiSans-Bold.ttf'
FONT_EN=fonts/'inter/Inter-400.ttf'
FONT_ENB=fonts/'inter/Inter-700.ttf'
STYLE=load(ROOT/'.agents/references/project/subtitle_style.json')
BG='#FBFBFD';INK='#1D1D1F';AMBER='#C2410C';MUTED='#6E6E73'

def font(lang,size,bold=False):
    return ImageFont.truetype(str((FONT_ZHB if bold else FONT_ZH) if lang=='zh' else (FONT_ENB if bold else FONT_EN)),size)
def wrap(text,f,width,lang):
    words=list(text) if lang=='zh' else text.split()
    rows=[];row=''
    for word in words:
        if lang=='en' and f.getlength(word)>width:
            if row:rows.append(row);row=''
            while f.getlength(word)>width:
                breaks=[m.end() for m in re.finditer('-',word) if f.getlength(word[:m.end()])<=width]
                if not breaks:raise ValueError('Unbreakable subtitle token: '+word)
                cut=max(breaks);rows.append(word[:cut]);word=word[cut:]
            row=word
            continue
        candidate=(row+word) if lang=='zh' else (row+' '+word).strip()
        if row and f.getlength(candidate)>width:rows.append(row);row=word
        else:row=candidate
    if row:rows.append(row)
    return rows
def photo(asset):
    aid=asset[:3]
    p=TOPIC/media[aid]['local_path']
    if aid=='M06':
        target=FILM/'_internal/design_sources/M06_frame_5s.png'
        if not target.exists():
            target.parent.mkdir(parents=True,exist_ok=True)
            subprocess.run(['ffmpeg','-v','error','-ss','5','-i',str(p),'-frames:v','1',str(target)],check=True)
        return Image.open(target).convert('RGB')
    im=Image.open(p).convert('RGB')
    boxes={'M05b':(0,0,395,247),'M05map':(398,0,680,418),'M03g':(965,0,1200,783),'M03e':(445,490,660,730),'M02inset':(967,652,1877,1287)}
    if asset in boxes:im=im.crop(boxes[asset])
    return im
def diagram(canvas,d,lang):
    # The shapes explain an edge; they do not claim to reconstruct the AT2 sequence.
    d.polygon([(125,550),(405,440),(595,620),(450,1040),(150,1040),(85,805)],fill='#C9C1B4')
    d.polygon([(630,520),(940,640),(715,1060)],fill='#D9D1C4')
    d.line([(630,520),(940,640)],fill=AMBER,width=14)
    labels=['原石','剥下的石片','锋利边缘'] if lang=='zh' else ['Stone','Detached flake','Sharp edge']
    for x,y,text in [(165,1120,labels[0]),(635,1120,labels[1]),(700,430,labels[2])]:
        d.text((x,y),text,font=font(lang,42),fill=INK)
    d.line([(780,490),(780,560)],fill=AMBER,width=5)
def frame(index,lang):
    canvas=Image.new('RGB',(1080,1920),BG);d=ImageDraw.Draw(canvas)
    ep=1 if index<7 else 2
    d.text((76,70),('热点相迎' if lang=='zh' else 'IN THE NEWS')+f'  /  {ep:02d}',font=font(lang,30,True),fill=AMBER)
    title=(TITLES_ZH if lang=='zh' else TITLES_EN)[index]
    for n,row in enumerate(wrap(title,font(lang,68,True),920,lang)):
        d.text((76,150+n*84),row,font=font(lang,68,True),fill=INK)
    label=(SUB_ZH if lang=='zh' else SUB_EN)[index]
    d.text((76,326),label,font=font(lang,31),fill=MUTED)
    a=ASSETS[index]
    if a=='diagram':diagram(canvas,d,lang);credit='原理示意 · 非古代过程实录' if lang=='zh' else 'Principle diagram · not a reconstruction'
    else:
        im=photo(a)
        scale=min(928/im.width,(780 if a in {'M05map','M05b','M03g','M03e'} else 890)/im.height)
        im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
        canvas.paste(im,((1080-im.width)//2,420 if a=='M05map' else 420+(890-im.height)//2))
        if a=='M05map':
            label='灰色：骨骼｜红蓝绿线：拼合' if lang=='zh' else 'Grey: bones · Red/blue/green: matching pieces'
            boundary='紫色虚线：地层露出边界' if lang=='zh' else 'Purple: exposed layer boundary'
            d.text((76,1235),label,font=font(lang,30),fill=INK)
            d.text((76,1275),boundary,font=font(lang,30),fill=INK)
        scales={'M05b':'1 cm','M03g':'5 cm','M03e':'1 mm'}
        if a in scales:
            label=('原图黑色比例尺：' if lang=='zh' else 'Original black scale bar: ')+scales[a]
            d.text((76,1264),label,font=font(lang,31),fill=INK)
        m=media[a[:3]]
        credit=('来源 ' if lang=='zh' else 'Source: ')+m['credit']
    for n,row in enumerate(wrap(credit,font(lang,27),920,lang)):
        d.text((76,1330+n*36),row,font=font(lang,27),fill=MUTED)
    # A short sample cue proves the configured size and safe zone, not the full subtitle timing.
    cue=(ZH if lang=='zh' else EN)[index]
    if lang=='zh':
        cues=CUES_ZH[index]
        assert ''.join(cues).replace('\n','')==cue,(index,'caption source mismatch')
        chunks=[row for block in cues for row in block.split('\n')]
        sample=cues[0].split('\n')
    else:
        chunks=wrap(cue,font(lang,STYLE['font_px'][lang]),STYLE['max_width_px'],lang)
        sample=chunks[:2]
    assert all(font(lang,STYLE['font_px'][lang]).getlength(row)<=STYLE['max_width_px'] for row in chunks),(index,lang,'caption width')
    for n,row in enumerate(sample):
        f=font(lang,STYLE['font_px'][lang]);w=f.getlength(row)
        d.text(((1080-w)/2,STYLE['reference_short_edge']*0+1430+n*112),row,font=f,fill=INK)
    d.text((76,1795),'设计静帧 · 非动态成片' if lang=='zh' else 'Design still · not a finished cut',font=font(lang,27),fill=MUTED)
    out=FILM/f'_internal/{DESIGN_VERSION}/{lang}/l{index+1:02d}.png';out.parent.mkdir(parents=True,exist_ok=True);canvas.save(out)
    return out,{'line':f'l{index+1:02d}','language':lang,'subtitle_font_px':STYLE['font_px'][lang],'sample_lines':sample,'full_line_chunks':chunks,'caption_sample_only':True,'title_lines':len(wrap(title,font(lang,68,True),920,lang))}

def main():
    # Module2 completion is checked by the coordinator before adopting formal scripts.
    state=load(TOPIC/'_internal/state.json')
    if state.get('status')!='complete':raise RuntimeError('module2 current reviews incomplete; not adopting formal scripts')
    current_reviews=FILM/'production/audience_reviews.json'
    if current_reviews.exists() and load(current_reviews).get('reviews'):
        raise RuntimeError('Reviewed materials already exist; archive the affected revision before rebuilding')
    for lang,lines in [('zh',ZH),('en',EN)]:
        text='# '+('大象取肉｜两集口播' if lang=='zh' else 'Stone tools and elephant meat | Two parts')+'\n'
        for ep in range(2):
            text+=f'\n## s{ep+1}\n\n'
            text+='\n'.join(f'- l{i+1:02d}: {lines[i]}' for i in range(ep*7,(ep+1)*7) if i!=12)+'\n'
        (FILM/('script.md' if lang=='zh' else 'script.en.md')).write_text(text,encoding='utf-8')
    write(FILM/'_internal/writing/adoption.json',{'sources':['spoken.zh.md','spoken.en.md'],'method':'独立讲解员先按意义节拍口述，作者删重复和核事实；不是中稿直译','changes':['删去无真实截面图可对应的V形口述','保留第一集本次切痕兑现','第二集同时保留猎杀及共享未知'],'status':'pending independent script reviews'})
    shots=[];files=[];layout=[]
    for i in range(14):
        if i==12:continue
        frames={}
        for lang in ['zh','en']:
            out,check=frame(i,lang);frames[lang]=rel(out);files.append({'path':rel(out),'sha256':sha(out)});layout.append(check)
        aid=ASSETS[i];real_ids=[] if aid=='diagram' else [aid[:3]]
        shots.append({'key':f'V{i+1:02d}','scene':f's{1 if i<7 else 2}','episode':f'ep{1 if i<7 else 2:02d}','line_ids':[f'l{i+1:02d}'],
            'title':{'zh':TITLES_ZH[i],'en':TITLES_EN[i]},'estimated_duration_seconds':max(4,round(len(ZH[i])/4.5,1)),
            'asset_ids':real_ids,'source_view':aid,'identity':'principle_diagram' if aid=='diagram' else 'real_source',
            'image':frames['zh'],'images':frames,'motion_plan':'真实材料缓推/对应面板切换；不虚构石片敲击或切肉动作' if aid!='diagram' else '原石与石片分开展示，刃缘高亮；标原理示意',
            'fact_ids':FACTS[i],'point_id':POINTS[i]})
    write(FILM/'storyboard.json',{'revision':1,'status':'static_design_pending_review','width':1080,'height':1920,'shots':shots})
    for item in ledger:
        p=TOPIC/item['local_path'];files.append({'path':rel(p),'sha256':sha(p)})
    errata=FILM/'production/source_errata.json';files.append({'path':rel(errata),'sha256':sha(errata)})
    write(FILM/'production/design_references.json',{'files':files})
    write(FILM/'_internal/design_v1/layout_check.json',{'status':'sample_frame_layout_only','checks':layout,'subtitle_timing':'pending actual audio','dynamic':'not_rendered'})
    contract=load(TOPIC/'_internal/event_contract.json')
    write(FILM/'production/event_map.json',{'event_id':contract['event_id'],'mappings':[{'point_id':POINTS[i],'fact_ids':FACTS[i], 'line_ids':[f'l{i+1:02d}'],'shot_ids':[f'V{i+1:02d}'],'role':'current_study_evidence' if ASSETS[i]!='diagram' else 'principle_for_current_event'} for i in range(14) if i!=12]})
    approval=load(TOPIC/'_internal/creative_plan.json')['final_plan']
    inputs={'script_zh':rel(FILM/'script.md'),'script_en':rel(FILM/'script.en.md'),'event_contract':rel(TOPIC/'_internal/event_contract.json'),'selling_points':rel(TOPIC/'_internal/research/selling_points.md'),'event_map':rel(FILM/'production/event_map.json'),'storyboard':rel(FILM/'storyboard.json'),'references':rel(FILM/'production/design_references.json'),'creative_plan':approval['path']}
    write(FILM/'production/audience_reviews.json',{'schema_version':1,'mechanism_version':2,'author':'/root','runtime':'codex','inputs':inputs,'reviews':{}})
    for lang,lines in [('zh',ZH),('en',EN)]:
        scenes=[]
        for ep in range(2):
            scenes.append({'id':f's{ep+1}','title':f'Part {ep+1}','shots':[{'id':f'V{i+1:02d}','title':(TITLES_ZH if lang=='zh' else TITLES_EN)[i],'image':next(s for s in shots if s['key']==f'V{i+1:02d}')['images'][lang], 'lines':[{'id':f'l{i+1:02d}','speaker':'narrator','text':lines[i]}]} for i in range(ep*7,(ep+1)*7) if i!=12]})
        spec={'path':rel(FILM),'lang':lang,'audio_version':'v1','title':'石头怎样取象肉｜两集试听' if lang=='zh' else 'Stone tools and elephant meat | Two-part audio preview',
            'voices':{'narrator':load(ROOT/'ai_videos/edu_videos/_shared/voice.json')},'defaults':{'lead':0.12,'gap':0.15,'tail':0.15,'min':2,'max':30},'scenes':scenes}
        write(FILM/f'_internal/audio_manifest.{lang}.json',spec)
    write(FILM/'learning.json',{'goal':'用石片锋刃、骨痕与现场拼合关系，解释本次象尸处理推断及边界','transfer_question':'有石器和骨头出现在一起，就能证明古人类猎杀并共享吗？还需要哪些证据？','expected':'不能；区分工具能力、使用痕迹、制造位置和社会行为推断','misconceptions':['完整操作过程已复原','十吨为实测','发现多件石器就能数人数']})
    write(FILM/'package.json',{'title':{'zh':'石头怎样取象肉','en':'Stone tools and elephant meat'},'format':'two_part_short','aspect':'9:16','languages':['zh','en'],'status':'production','credits':['AI 配音 / AI narration','真实素材署名见逐镜来源'],'published':False})
    write(FILM/'pronunciation.json',{'terms':[{'display':'AT2','spoken':{'zh':'埃塞俄比亚这处遗址','en':'this site in Ethiopia'},'note':'代号仅屏幕与来源显示，不额外插入配音'},{'display':'Nature','spoken':{'zh':'自然','en':'Nature'}}],'actual_audio_checked':False})
    shutil.copyfile(ROOT/'ai_videos/edu_videos/_shared/voice.json',FILM/'voice.json')
    write(FILM/'claims.json',load(TOPIC/'_internal/claims.json'))
    write(FILM/'_internal/media_ledger.json',{'source':rel(TOPIC/'_internal/media_ledger.json'),'items':[a|{'local_path':rel(TOPIC/a['local_path']),'actual_use':[],'planned_shots':[s['key'] for s in shots if a['id'] in s['asset_ids']]} for a in ledger]})
    state=load(FILM/'production/state.json');state.update(stage='scripts_and_static_design_pending_reviews',blockers=['current bilingual concept, language and visual-design reviews pending']);write(FILM/'production/state.json',state)
    print(json.dumps({'shots':len(shots),'static_frames':len(shots)*2,'scripts':'adopted for independent review','videos_rendered':0},ensure_ascii=False))

if __name__=='__main__':main()
