"""Compile an episode from a continuous performance plan. The staging art never becomes input media."""
from shared import *
import compile_blocks as cb
cb.work=work
cb.NEXT=dest
frames=read(work/'frames.json')
cams=[
'低机位沿逆行的影子追到靴边|从空掌摇向剑，带出碎石与剑的回转|贴地侧跟，双脚与剑背同框，站稳才拉开云海|跟跌落到仰望，紫袖遮挡接卧房|床沿平视，从被面空手移至他的眼睛|肘部带起上身，随失重往下摇|低机位接落地，留出与床的距离|斜侧中景看清支撑点与屈膝|压低看床脚，循木屑找出木剑|保留两人和整把木剑，随他慢慢站稳|侧面看她从放剑到掸肩|越过她的肩看他试探的眼睛|反打她的眼神，停在领口旁的手|双人中景，架势没摆完就泄了气|从木剑移回她停下来的侧脸|双人近景带到袖口，等那句没说完的话|顺着她的视线接他的轻声回答|中景留出退步的空间，掠过空腰带|侧拍举铲与缩颈，铲尖留在画面里|随她循声转向门外|门框收住她的背影，留他一人|越肩俯看掀开的木板|从暗门摇回他听见喊声的脸|低位近看木楔回槽，再看床沿不动|以白巾的摆动带出门外',
'顺绳弧掠过院子，视线停在楼上|沿廊跟行，柱子逐一掠过前景|纵深全景分清三位客人与掌柜的位置|近处跟她压低声音，客人仍在景深里|从婶婶身后看对方冷淡回应|横移让出迎客的位置|跟婶婶下楼，在转角离开她|门框中景，首领挡住去路|侧拍他向下压的手掌|沿伙计视线望空廊再回来|越肩看他改口欠身|反打首领，留楼梯在视线尽头|双人中景，从点头移向衣襟|两双手同框，钱袋悬在两人之间|近看绳结换手与手腕下沉|拉回全身，客人退进房门|近看袋口铜钱，焦点回到他强忍的笑|听门合拢，跟他把红绳压下|顺台阶跟下，白巾晃入前景|从柜台视线带向远处门洞|门槛低机位先见横腿，再见倚柱的人|近看红绳消失，带出试探的半步',
'贴地看两双鞋险些相碰|中景看他护住衣襟|略俯，葫芦和摆手同框|越过伙计手臂看他抬眼商量|回看柜台，再反打挥手|侧面交代抬脚又搁回的距离|从道士肩后看他欲走又停|特写两指比出的一小口，接伙计回眸|侧脸停顿，越过柜台寻向后厨',
'循楼上声音把人引向客房|桌边广角，看行囊落下和两人入座|平视青衣伸懒腰，蓝巾望门外|贴桌听叩响，抬眼望向门|从梯口跟到灶边|让灶火与备菜台分出前后景|从托盘摇向婶婶点头|近看提耳掂壶，移焦到他偷瞄的眼睛|侧跟端盘，烧鸡和带盖壶都入画|隔门留声，画面停在托盘|随托盘落桌，近看酒从壶口落入杯中|保留杯与壶的距离，抬到青衣眉间|从桌边看他堆起招牌笑脸|双人反应，蓝巾截断他的夸口|推杯与招手在一个画面完成|侧近景看壶盖落稳才去提耳|从行囊回到只带走酒壶的伙计|侧逆光，让白巾挡住釉面反光',
'接客房原角度，越过空出的壶位看撕鸡腿|转向接住鸡腿的蓝巾|顺楼梯侧跟，白巾随着脚步滑落|从壶身亮光移向堂门|顺着鼻尖和酒壶的相对移动靠近|双人侧景连住揭盖和握耳，留出他迟疑的一拍|从壶口移到伙计笑容僵住的瞬间|侧面看两手同框，接稳才松开|从壶底移向壶口，停在迟迟不来的第二滴',
'宽一点让手比出的圈与空壶同框|跟着壶落到门槛内侧，稳住位置|从腰袋上摇到并起的两指|近看他摸向腰间，目光从手上抬起|略俯的侧近景，门柱与曲膝仍在|从道士身边看他不自觉靠近|深焦双人，近处回望柜台，远处收腿扶柱离开|由门内望向柳树，声音留在近处|同一门轴看他扑空，柳叶和门内的空壶同框|从朝外的双脚抬到回望柜台的脸']
angles={}
for s,t in enumerate(cams,1):
    ids=[k for k in cb.windows if k.startswith(f'{s}.')]
    angles.update(dict(zip(ids,t.split('|'),strict=True)))
cb.camera=lambda k:angles[k]+'。'
cb.shots['1.7']['action']='婶婶把锅铲搁在手边，弯腰捡起露出的木剑，剑尖朝下。逍遥扶床站起来。'
cb.shots['1.15']['action']='她已松手。他退半步摸向空腰带，想哄她笑。婶婶看穿了，顺手拿回锅铲。'
cb.shots['1.24']['action']='逍遥追剑助跑，蹬地收膝，跃上回转的剑。两脚一前一后踩实剑背，险些滑开。他张臂压下重心，重新站稳才加速。冲出云顶，山势从脚下展开。他俯身转入岩洞，眼看石壁逼近却来不及刹住。'
cb.shots['4.11']['action']='蓝巾让他进门。逍遥放稳托盘，揭盖提耳，斟一小杯交给青衣。收稳酒线，壶回到盘边。'
cb.props['4.6'].append(27)
cb.props['1.7'].remove(1)
cb.props['1.8'].remove(1)
for k in frames:cb.shots[k]['plate']=frames[k][0]['background']
def space(k):
    s,n=map(int,k.split('.'))
    if k in ('1.1','1.23'):return '影子贴地逆风，手中原本空着。'
    if k=='1.24':return '始终只有一柄剑向右飞，红柄在后，剑尖在前。起跳、落脚和平衡不能省略，上剑后两脚与剑面同行。'
    if k=='1.25':return '剑卡在右侧岩缝后留在原位，人落在左下方。伸手够剑接卧床抓空。'
    if s==1:
        if n<=6:return '右窗照向床头，婶婶在通道侧。逍遥从枕边起落，肩肘腕始终相连，支撑手只接触床沿和被褥，脚落在床前。'
        if n<=10:return '两人隔半步，婶婶在左。锅铲暂搁旁边，木剑收回床头后才去掸右肩，手不朝桌角伸。'
        if n<=14:return '婶婶在左，逍遥在右。指尖轻拈袖边，前臂、腕背和手掌顺势成线，两人的手腕各自可辨。'
        if n<=18:return '他向床沿退，婶婶从通道侧经过。锅铲始终与脸留有距离。'
        return '暗门在床脚，白巾挂在门旁，婶婶只出画外音。'
    if k=='2.1':return '院中两人各握一端，绳子离地后孩子才穿过。'
    if k in ['2.2','2.7','2.19','4.5','5.3']:return '楼梯接二楼木廊和一层大堂，沿扶手交代上下层。'
    if s==2 and n<19:return '二楼廊道，首领在客房门边，伙计靠栏杆。'+('红绳钱袋从首领手里落到逍遥掌中，收进衣襟。' if n in [14,15] else '')
    if s in [2,3] or (s==5 and n>=5) or (s==6 and n<=6):return '逍遥在左。醉道士始终倚坐在右门柱下，曲着右膝，褐葫芦系在腰间。'+('空壶留在门槛内侧。' if s==6 and n>=3 else '')
    if s==6 and n==7:return '逍遥回头看柜台后，道士才从右柱旁收腿起身走向院中，空壶留在门槛内侧。'
    if s==6:return '从堂内沿同一门轴望向柳树，空壶留在门槛内。'+('婶婶只出画外音。' if n==10 else '')
    if k in ['4.1','4.10','4.18']:return '二楼木廊一边临空，另一边是客房门。'
    if s==4 and 6<=n<=9:return '后厨灶台在深处，酒壶放在烧鸡旁，端盘时壶在右手可及处。'
    if k=='5.4':return '柜台在右，晨光从前方门洞照进来。'
    return '客房桌在床前，青衣在左、蓝巾在右。'+('桌上只剩烧鸡和小菜，酒已经撤走。' if s==5 else '')
cb.blocking=space
oldlight=cb.light
def lighting(k):
    if k.startswith('1.'):return oldlight(k).replace('；','，')
    if k.startswith('4.') and 6<=int(k.split('.')[1])<=9:return '后厨沿用堂内清晨浅金窗光，灶火只在暗处添一点橙红。木色低饱和，白瓷与白巾保持中性。'
    if '客房桌' in space(k):return '客房后窗向桌面送进浅金晨光。侧面补光柔和，木色与廊下同调，白瓷保持中性。'
    return cb.MORNING.replace('；','，')
cb.light=lighting
single=cb.compile_one
def compile_group(ids,master,gid):
    out=single(ids,master,gid)
    if master:
        lines=out['text'].splitlines()
        zones=''.join(dict.fromkeys(space(k) for k in ids))
        colors=''.join(dict.fromkeys(lighting(k) for k in ids))
        p='仅有一把月白釉梨形细颈单耳壶，环形壶口，无侧嘴。右手提耳，左手揭盖。' if any(27 in cb.props[k] for k in ids) else ''
        out['text']='\n'.join(('空间与连续性：'+zones+p if l.startswith('空间与连续性：') else '光色基准：'+colors if l.startswith('光色基准：') else l) for l in lines)
    return out
cb.compile_one=compile_group
def main():
    before=read(work/'before_hashes.json')
    known=read(work/'applied.json') if (work/'applied.json').exists() else {}
    for f in folders()[:3]:
        assert sha(f) in (before[rel(f)],known.get(rel(f))), f
    cb.texts_and_boards()
    doc=read(dest/'audio_preview.json')
    for item in doc['items']:
        item['reviewOnly']=True
        for f in item['frames']:f.pop('anchors',None)
    doc['tagline']='EP01 · 调度故事板 03　蓝 李逍遥　金 李大娘　灰 酒剑仙　紫 首领　青绿 随从　｜　画面仅供审看'
    doc['notes']=[dict(title='本版看点',items=['全片使用彩色人偶看走位和节奏，所有分镜与插图仅供审看。逐镜故事板内另列生成参考图。','看他如何踏稳飞剑，再看白瓷壶从客房到门槛的交接。留意道士等逍遥回头才收腿。','沿用前版对白、游戏音乐及配乐。面部表演、手指细节与成片调色留待实拍审看。'])]
    save(dest/'audio_preview.json',doc)
    storyFile=work/'candidate/storyboard/storyboard.json'
    story=read(storyFile)
    story['version']='ep01_blocking_v3'
    save(storyFile,story)
    for f in folders()[:3]:shutil.copyfile(work/'candidate'/f.relative_to(ep),f)
    save(work/'applied.json',{rel(t):sha(work/'candidate'/t.relative_to(ep)) for t in folders()[:3]})
if __name__=='__main__':main()

