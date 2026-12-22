from pathlib import Path
import json,hashlib,importlib.util
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
P=Path(__file__).resolve().parents[1];REPO=P.parents[4];A=P/'assets/visual_r4';D=P/'_internal/design_r6'
spec=importlib.util.spec_from_file_location('previous_design',P/'scenes/render_design.py');previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
W,H=1080,1920;WHITE='#FFFFFF';AMBER='#FFCC79'
def font(size,bold=False):return previous.font(size,bold)
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def dump(q,x):q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def full_photo(path,focus=(.5,.5),size=(W,H)):
    im=Image.open(path).convert('RGB');tw,th=size;ratio=tw/th
    if im.width/im.height>ratio:
        width=round(im.height*ratio);left=max(0,min(im.width-width,round(im.width*focus[0]-width/2)));im=im.crop((left,0,left+width,im.height))
    else:
        height=round(im.width/ratio);top=max(0,min(im.height-height,round(im.height*focus[1]-height/2)));im=im.crop((0,top,im.width,top+height))
    return im.resize(size,Image.Resampling.LANCZOS)
def shade(im):
    layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer)
    for y in range(H):
        top=max(0,1-y/480)*150;bottom=max(0,(y-1230)/690)*225;d.line((0,y,W,y),fill=(8,17,25,round(max(top,bottom))))
    return Image.alpha_composite(im.convert('RGBA'),layer)
def wrapped(d,xy,s,size=54,fill=WHITE,bold=False,maxw=940):
    f=font(size,bold);words=s.split(' ') if ' ' in s else list(s);line='';rows=[]
    for word in words:
        test=line+(' ' if ' ' in s and line else '')+word
        if d.textlength(test,font=f)>maxw and line:rows.append(line);line=word
        else:line=test
    if line:rows.append(line)
    for n,v in enumerate(rows):d.text((xy[0],xy[1]+n*int(size*1.25)),v,font=f,fill=fill,stroke_width=1,stroke_fill=(10,17,24,140))
    return len(rows)*int(size*1.25)

def rulers(d):
    # Post-production optical rulers, not a recording of actual stopping trials.
    for y,color in [(740,(116,224,255,255)),(1040,(255,204,121,255))]:
        for off in [-17,17]:
            d.line((100,y+off,955,y+off),fill=(5,15,23,210),width=18)
            d.line((100,y+off,955,y+off),fill=color,width=6)
        for x in range(100,956,142):
            d.line((x,y-27,x,y+27),fill=color,width=3)
        d.line((100,y-55,100,y+55),fill=(255,255,255,230),width=8)
    d.line((955,650,955,1130),fill=(3,10,20,230),width=22)
    d.line((955,650,955,1130),fill=(255,245,220,255),width=8)
    for y in [740,1040]:d.ellipse((941,y-14,969,y+14),fill=(255,245,220,255))

def scene(n,lang):
    old=previous.DATA[n];mode=old[4];title=old[0 if lang=='zh' else 1]
    if n==9 and lang=='en':title='Same braking limit'
    if n==10:title='速度更高，上限不变' if lang=='zh' else 'Faster, same braking limit'
    files={0:Path('_internal/visual_r4/video_frames/cns_008.jpg'),1:Path('assets/visual_r4/fx01_keyframe_v1.png'),2:Path('assets/visual_r4/fx02_keyframe_v1.png'),3:Path('assets/visual_r4/fx02_keyframe_v1.png'),4:Path('_internal/visual_r4/video_frames/cns_020.jpg'),6:Path('assets/visual_r4/cr400_vertical.jpg'),7:Path('_internal/visual_r4/video_frames/cns_004.jpg'),8:Path('assets/visual_r4/fx04_keyframe_v1.png'),9:Path('assets/visual_r4/fx04_keyframe_v1.png'),10:Path('assets/visual_r4/fx04_keyframe_v1.png'),11:Path('assets/staff.jpg'),12:Path('assets/visual_r4/fx01_keyframe_v1.png')}
    focus={0:(.5,.5),4:(.55,.5),6:(.45,.72),7:(.52,.5),11:(.55,.5)}.get(n,(.5,.5))
    if n==5:
        im=Image.new('RGB',(W,H));im.paste(full_photo(A/'e5_correct.jpg',focus=(.65,.5),size=(W,960)),(0,0));im.paste(full_photo(A/'tgv.jpg',focus=(.25,.5),size=(W,960)),(0,960));media=[A/'e5_correct.jpg',A/'tgv.jpg']
    else:im=full_photo(P/files[n],focus);media=[P/files[n]]
    im=shade(im);d=ImageDraw.Draw(im);blocks=[]
    def t(x,y,s,size=54,color=WHITE,bold=False,role='body'):
        wrapped(d,(x,y),s,size,color,bold);blocks.append({'text':s,'px':size,'x':x,'y':y,'cls':role})
    t(65,75,'CR450 / 热点相迎' if lang=='zh' else 'CR450 / IN THE NEWS',26,role='eyebrow')
    t(65,153,title,66,bold=True,role='h1')
    if n==0:
        t(65,1310,'CR450',128,AMBER,True);t(65,1480,'样车历史资料' if lang=='zh' else 'Prototype archive footage',38)
        source='参考：中新视频 2025-01-03；定型消息：新华社 12-05' if lang=='zh' else 'CNS archive Jan 3, 2025 / Xinhua report Dec 5'
    elif n==1:
        t(65,1320,'400 km/h',126,AMBER,True);t(65,1480,'运营目标' if lang=='zh' else 'Operating target',46);source='AI示意 · 特效关键帧' if lang=='zh' else 'AI illustration / effect keyframe'
    elif n==2:
        t(65,460,'成都  →  重庆' if lang=='zh' else 'Chengdu → Chongqing',48);t(65,1290,'约50分钟' if lang=='zh' else 'About 50 min',104,AMBER,True);t(65,1435,'约292公里 · 线路规划' if lang=='zh' else '292 km / Line-planning estimate',40);source='AI空间示意；规划资料：发改委所载项目报道' if lang=='zh' else 'AI spatial illustration / NDRC planning source'
    elif n==3:
        t(65,1310,'探亲 · 出差 · 周末' if lang=='zh' else 'Family / Business / Weekends',60,AMBER,True);source='AI空间示意 · 生活影响为作者展望' if lang=='zh' else 'AI spatial illustration / possible everyday impact'
    elif n==4:
        t(65,1150,'到站 → 候车 → 接驳' if lang=='zh' else 'Reach station → Wait → Transfer',48,AMBER,True);t(65,1410,'站间时间 ≠ 门到门' if lang=='zh' else 'Station-to-station ≠ Door-to-door',38);source='参考：中新视频 · 历史样车资料' if lang=='zh' else 'CNS reference / prototype archive'
    elif n==5:
        t(65,540,'日本 E5' if lang=='zh' else 'Japan E5',48);t(65,660,'320 km/h',88,AMBER,True)
        t(65,1150,'法国 TGV INOUI' if lang=='zh' else 'France TGV INOUI',48);t(65,1270,'320 km/h',88,AMBER,True)
        t(65,1470,'代表运营资料' if lang=='zh' else 'Representative services',34);source='Lodaï / Robot8A · CC BY-SA 4.0 · 裁切' if lang=='zh' else 'Lodaï / Robot8A · CC BY-SA 4.0 · cropped'
    elif n==6:
        t(65,1260,'350 km/h',126,AMBER,True);t(65,1430,'CR400 · 已运营' if lang=='zh' else 'CR400 / In service',44);source='N509FZ · CC BY-SA 4.0 · 裁切' if lang=='zh' else 'N509FZ · CC BY-SA 4.0 · cropped'
    elif n==7:
        t(65,1150,'400 km/h',126,AMBER,True);t(65,1310,'CR450 · 运营目标' if lang=='zh' else 'CR450 / Operating target',44);source='参考：中新视频 · 历史样车资料' if lang=='zh' else 'CNS reference / prototype archive'
    elif n==8:
        t(65,400,'400 → 0 km/h',56)
        t(65,1150,'≤6500米' if lang=='zh' else '≤6,500 m',112,AMBER,True)
        t(65,1320,'干燥平直 · AI示意，非实测' if lang=='zh' else 'Dry/straight/level · AI illustration, not measured',40)
        source='资料：人民日报 2026-08-19' if lang=='zh' else 'Source: People’s Daily, Aug 19, 2026'
    elif n in [9,10]:
        rulers(d)
        wrapped(d,(65,570),'CR400: 350 → 0',48)
        wrapped(d,(65,875),'CR450: 400 → 0',48)
        wrapped(d,(770,1080),'km/h',40)
        bound='≤6500米' if lang=='zh' else '≤6,500 m'
        wrapped(d,(65,1150),bound,112,AMBER,True)
        d.line((955,1130,955,1255,610,1255),fill=(255,245,220,255),width=6)
        blocks.append({'text':'CR400 350 → 0 / CR450 400 → 0 / '+bound+' / km/h','px':48,'x':65,'y':570,'cls':'diagram','members':['CR400 speed ruler','CR450 speed ruler','shared unit','shared upper bound'],'note':'one connected graphic with common bound; not actual stopping trajectories'})
        if n==10:
            d.line((885,420,885,330),fill=AMBER,width=10)
            d.polygon([(865,350),(885,320),(905,350)],fill=AMBER)
        t(65,1310,'紧急制动 · 干燥平直' if lang=='zh' else 'Emergency braking · Dry, straight, level',40)
        t(65,1380,'AI示意，非实测' if lang=='zh' else 'Schematic, not measured',40)
        source='资料：人民日报 2026-08-19' if lang=='zh' else 'Source: People’s Daily, Aug 19, 2026'
    elif n==11:
        t(65,1330,'工程进步' if lang=='zh' else 'Engineering progress',72,AMBER,True);source='新华社 · 历史试验资料' if lang=='zh' else 'Xinhua / archive testing'
    else:
        t(65,1310,'把时间留给生活' if lang=='zh' else 'More time for life',76,AMBER,True);source='AI示意 · 特效关键帧' if lang=='zh' else 'AI illustration / effect keyframe'
    t(65,1450 if n in [8,9,10] else 1575,source,28,role='source')
    # Source footage is the full frame; the caption band is translucent over it.
    q=D/lang/f'l{n+1:02}.png';q.parent.mkdir(parents=True,exist_ok=True);im.convert('RGB').save(q)
    return {'line_id':f'l{n+1:02}','shot':q.relative_to(REPO).as_posix(),'blocks':blocks,'source_media':[{'path':z.relative_to(REPO).as_posix(),'sha256':sha(z)} for z in media],'source_rect':[0,0,W,H],'canvas_coverage':1.0,'media_role':'AI_effect_keyframe' if n in [1,2,3,8,9,10,12] else 'reference_real_image','status':'design_only_not_generated_video'}

def main():
    out=json.loads((P/'production/design_frames_r4.json').read_text(encoding='utf-8'))
    for lang in ['zh','en']:
        for n in [8,9,10]:out[lang][n]=scene(n,lang)
    dump(P/'production/design_frames_r6.json',out)
    canvas=Image.new('RGB',(1080*4,1920*2),'#202831')
    for n,key in enumerate([1,2,5,6,8,9,11,12]):canvas.paste(Image.open(REPO/out['zh'][key]['shot']),((n%4)*1080,(n//4)*1920))
    canvas.resize((1620,1440),Image.Resampling.LANCZOS).save(D/'contact.jpg')
    print('6 repaired stills created; other20 R4 stills preserved')
if __name__=='__main__':main()
