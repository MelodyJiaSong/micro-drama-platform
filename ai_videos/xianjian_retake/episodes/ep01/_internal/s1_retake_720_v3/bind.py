from common_s import *
c=ProductionChecklist()
w=work/'scope.json'
scope=read(w)
assert scope['authorization']==auth and scope['primary']==groups and all(k.startswith('ep1_s1_') for k in scope['packs'])
assert scope['previousSubtitles']==scope['subtitles']
prior=old/'confirmation.json'
assert '复审通过' in read(work/'audience.json')['conclusion']
ss=ep/'previews/ep01_blocking_v3_s1/audio_preview.json'
inputs=[w,ep/'prompts.json',ep/'filming.json',ep/'storyboard/storyboard.json',ss,ep/'decisions/filming.md',scene/'decisions.md',root/read(prev/'audio_preview.json')['audio'],prev/'audio_preview.json',prior]
for k in scope['packs']:
    p=pack(k)
    inputs.extend([p/'manifest.json',p/'prompt.txt'])
    for r in read(p/'manifest.json')['refs']:inputs.extend([root/r['src'],p/r['upload']])
inputs=list(dict.fromkeys(inputs))
if c.load(drama)['inputs'].get(rel(w))!=sha(w):c.bind(drama,[rel(p) for p in inputs])
def mark(k,n,ev,by='Codex · 本次 S1 核对'):
    if c.load(drama)['items'][k]['status']=='pending':
        c.complete(drama,k,[rel(f) for f in ev],by,n)
    print(stamp(),k,flush=True)
mark('vision','仅第一场。梦里想拔剑，醒后先把家里的床修好，让笑意落在舍不得离开的选择上。',[w,drama/'README.md',scene/'decisions.md'])
mark('story','检查25镜，从龙影追剑到紫袖和铲背唤醒，木剑露馅引出父母。说到回家，先合暗门再塞回木楔，接白巾出门。',[ss,work/'audience.json'])
mark('dialogue','本轮中文。38条原字幕与听审版一致，重新核对8组台词。逞强、顶嘴、试探、讨好和抢答顺接。母亲改口的停顿留在答话之前。'.replace('母亲改口','婶婶提起父亲'),[ss,ep/'prompts.json',w])
mark('audience','看过本次 S1 全部 25 镜、对白、八组拍摄词及修订图，独立复审通过。后验暗门合拢与木楔回槽。',[work/'audience.json',ss,v3/'fix.jpg',v3/'cuts1.jpg'],'独立 Codex 观众 01a292b5 的复审原文，由主会话记录')
mark('truth','用已确认的 G001 还原记录核对，梦里飞剑与卧房木剑分开。修床为剧版补叙，暗门与床脚保留原位。',[origin/'continuity_audit.json',scene/'decisions.md',ss])
mark('filming','S1 调度版 25 镜由八段连续表演覆盖。动作接触、主补参考隔离和手腕脚底等示意测量通过。梦醒接抓空，婶婶离场后只留画外声音。',[w,v3/'geometry_labels.json',v3/'real.json',ep/'filming.json'])
mark('assets','已核对 S1 的角色造型、右窗净景和道具图片。声样 SHA 与用户确认的李逍遥和李大娘 L4 相同。用户已确认提供 Pal98 及允许改编和 Seedance 处理。',[prior,w,ep/'prompts.json'])
mark('audio','此前整集听审确认原文和视频指纹已核。113 条整集字幕与听审版逐字节相同，S1 对白、选定声音未改，沿用该项确认。新生成的现场声音另做后期质检。',[prior,w,root/read(prior)['review']['path'],ss],'用户已确认原版对白与声音，Codex 复核范围')
mark('release','用户要求重新出片，仅机内 S1。沿用已确认的 Seedance 720p 16:9，八段主表演和必要补拍直接出正式条。本次图文复审无必改，不触及 S2 及后续。',[w,prior,work/'audience.json',v3/'real.json'],'用户确认，Codex 核对')
c.gate(ep)
shutil.copyfile(drama/'production_checklist.json',work/'ready.json')
print('S1 READY',len(inputs))
