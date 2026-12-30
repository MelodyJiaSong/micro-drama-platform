"""Build the reader's handover from the current signed files, never from a presumed green batch."""
from pathlib import Path
from collections import Counter
from recap import current,stage,progress,doc,link,home,sha
from stage_pages import lookup,works
import re,sys,hashlib,csv,json
role=home.parents[1]; shelf=role/'actions';skills=role/'skills'
def text(q):return q.read_text('utf-8-sig')
def owner(n):return stage(n)
def latest(n):
    if n<2000:return current(n)
    v=lookup(n)
    return stage(n)/'Unity'/v if v else None
def entry(n):return stage(n)/(stage(n).name+'.md')
def line(q,label):return link(shelf,q,label)if q and q.is_file()else '待补'
def anchor(n):return line(entry(n),str(n)+' '+stage(n).name[6:])
def cards(ns):return '、'.join(anchor(n)for n in ns)
def percent(a,b):
    if not b:return '不适用（本批无此项）'
    return f'{a}/{b} · {a/b:.1%}'
def fullset(out):
    if not out:return False
    frames=[]
    for view in ('FieldFront','FieldBack','FieldSide','FieldThree','FieldTop'):
        for dye in ('Composite','White'):
            p=list((out/'space').glob(view+'_'+dye+'_*.png'))
            if len(p)!=1 or p[0].stat().st_size<128:return False
            frames.append(p[0].stem[-4:])
    series=[{x.stem[-4:]for x in (out/'sequence').glob('Wide_'+dye+'_*.png')}for dye in ('Composite','Body','Core','White')]
    return len(set(frames))==1 and all(z==series[0]for z in series)and len(series[0])>=3 and frames[0]in series[0]
def captures(n):
    raw=stage(n)/'ref';s=text(raw/'复玩索引.md')
    if n<2000:
        k=re.search(r'本表共 (\d+) 个有效游戏进程',s)
        return bool(k and int(k[1])>=2 and (raw/'冻结实录.md').exists())
    k=re.search(r'(\d+)/(\d+) 次刷新',s)
    return bool(k and k[1]==k[2] and int(k[1])==works[n]['extent'][1]-works[n]['extent'][0]+1 and all((raw/(works[n][v]+'.mp4')).is_file()for v in ('take','again')))
def verified(n):
    out=latest(n)
    report=progress.verified(n,out)
    qc1,qc2,j=progress.mark(n,out)
    a=qc1=='通过';b=qc2=='通过'
    ok=bool(report and report[3]=='complete')
    grade=report[1] if ok else '未审'
    source=captures(n)
    gallery=fullset(out)and b
    web=progress.web_evidence(n,out)
    art=bool(ok and grade=='通过'and report[4])
    readok=ok and report[0] in ('通过','退回')
    passmove=readok and report[0]=='通过'
    technique=bool(a and b and source and gallery and passmove)
    items=list(progress.present(n))
    options=[];variants=True
    for q in (sorted((out/'variants').glob('*/'))if out else []):
        if not q.is_dir():continue
        cells=list((q/'space').glob('*.png'))
        status=all((q/x).is_file()for x in ('pair.tsv','reopen.txt','motion.tsv','cameras.tsv','transition.tsv')) and len(cells)>=9 and a and b
        options.append((n,q,status))
        variants=variants and status
    technique=technique and variants
    return dict(n=n,out=out,v=out.name if out else '待封包',source=source,gallery=gallery,art=art,grade=grade,
        engine=a,colour=b,white=b,pair=b,opened=readok,author=passmove,ready=technique,
        web=web,passed=bool(technique and art and web),j=j,qa=qc1,qb=qc2,versions=options,
        total=len(items),approved=len(report[4])if art else 0)
def tally(jobs,field):return percent(sum(bool(q[field])for q in jobs),len(jobs))
def redraws(jobs):
    files=[];total=0
    for item in jobs:
        o=item['out']
        if not o or not (o/'一致性.tsv').is_file():continue
        raw=o/'一致性.tsv'
        rows=list(csv.reader(text(raw).splitlines(),delimiter='\t'))[1:]
        changes=[q for q in rows if len(q)>3 and q[1]!=q[2]]
        total+=len(rows)
        if not changes:continue
        peak=max([int(x)for q in changes for x in re.findall(r'(\d+)/255',q[3])],default=None)
        files.append((item['n'],raw,len(changes),len(rows),peak))
    out=['## 工程重开时的画面差异','',
        f'以下比较同一机位重新渲染的静帧，和上表的视频时钟、动作同源检查分别统计。{len(jobs)} 个工程共比较 {total} 张，{len(files)} 个工程的 {sum(q[2]for q in files)} 张图有差异。表中保留每张原图与重绘图各自的摘要，峰值取该动作所有差异图中的最大单通道色差。','',
        '|动作|有差异的图数|峰值|核查依据|','|---|---:|---:|---|']
    for n,q,num,den,peak in files:
        note=line(stage(n)/'独立复审.md','历次独立意见')
        val=str(peak)+'/255' if peak is not None else '见原表'
        out.append('|'+anchor(n)+'|'+str(num)+'/'+str(den)+'|'+val+'|'+line(q,'原始比对')+' · '+note+'|')
    if any(a[0]==2023 for a in files):
        out+=['','另有一次独立复验的例外。'+anchor(2023)+' 的侧拍在两次独立重开时均有一个像素的色差达到 13/255，超过自动阈值 10/255。审查者放大对照了发丝、衣袖和鞋底边缘，判定动作可用。保留原先的自动检查结果和人工结论。'+line(home/'reviews/pulse128/output.md','查独立复验原件')+'。']
    return out
def make():
    skills0=[verified(n)for n in range(1001,1018)]
    act0=[verified(n)for n in sorted(works)]
    all0=skills0+act0
    variants=[v for q in all0 for v in q['versions']]
    owners={q['n']:q for q in all0}
    intro=['# 李逍遥 · 人物资产核验','',
        '98 柔情版　·　c1_X48B-01　·　'+line(role/'c1_李逍遥.md','人物与定妆')+'　'+line(skills/'习得时间线.md','习得时间线')+'　'+line(shelf/'README.md','动作目录')+'　'+line(skills/'README.md','技能目录'),'',
        '先看原作，再把同一拍的彩色、白模放在一起。每行的名字通向逐帧对照，版本号通向 Unity 的打开方法、场地、机位和参数。点“复审”可查看历轮取舍。','',
        '## 哪些能直接拿来排练','',
        f'个人技能 {len(skills0)} 项，逐项有 34 级菜单选中记录。另列 {len(act0)} 项非技能动作，其中 2001–2007 是战斗与结果，2008–2029 是生活和剧情表演。全表按 {len(all0)} 项独立资产计。早期 18 级菜单只列 13 项，练级后确认的四项已纳入。'+line(skills/'合击待协作.md','合击与协作留项')+'不进个人技能分母。','',
        '发现新动作时按独立条目加入。多目标、不同受方、距离、空放和失败等变体随主条验收。原作的离散切换之间，演员怎样换脚、前倾、收手或呼吸属于改编，分别写在各页，不把这些补帧再记成独立技能。','',
        '|核验项目|个人技能|非技能动作|合计|','|---|---:|---:|---:|']
    for title,field in [('亲自进入游戏并复玩','source'),('五向与主机位分解完整','gallery'),('工程重开、改参与复位','engine'),('彩色版解码与画面','colour'),('白模版解码与画面','white'),('同源姿势、时钟和相机','pair'),('有独立动作结论','opened'),('独立动作通过','author'),('原作、图组、工程与动作可用','ready'),('电影美术整组通过','art'),('左栏进入、刷新及双版播放','web'),('含美术与网页的制作验收','passed')]:
        intro.append('|'+title+'|'+ '|'.join(tally(group,field)for group in (skills0,act0,all0))+'|')
    complex0=[owners[n]for n in [*range(2001,2008),2008,2009,2010,2011,2013,2014,2015,2016,2017,2019,2021,2022,2024,2025]]
    intro+=['',f"个人技能实测 **{tally(skills0,'source')}**。复杂动作与武打的 Unity 工程实测 **{tally(complex0,'engine')}**。下方标有“◆”的非技能项计入这一组，涵盖战斗、撑地、快速转向、负重、道具交接与倒地连续动作。17 项个人技能在上表单计。",'',
        f"个人技能及非技能当前共有 {sum(q['total'] for q in all0)} 张已取得完整回执的电影图，整组通过的条目中有 {sum(q['approved']for q in all0)} 张已签入选。退回图、替换图和单张意见留在逐图表里。图组以静态动作和光效参考为用途，角度间可见的衣带或背景差异见独立复审。",'',
        f"制作验收率为 **{tally(all0,'passed')}**。正式批准单列 **{percent(0,len(all0))}**。本次没有代替用户确认。原作复玩、两轮机检、同版独立复审、电影整组和网页实测缺一项，制作验收就不计入。两版视频共用严格的第二轮检查，只要有一版异常，两项都不计通过。",'',
        '## 逐项状态','','◆ 为复杂动作或武打。游戏时钟和排练时钟分别用 F、U 标记。复玩链接给出独立运行和采集凭据。网页一列链接本版在管理界面中打开、切速、逐帧和播放的记录。审批待本人确认。','',
        '|条目|版本|实机|工程|导出|独立动作|电影图组|网页|判定|','|---|---|---|---|---|---|---|---|---|']
    for q in all0:
        n=q['n'];t=stage(n);o=q['out'];name=('◆ 'if q in complex0 else '')+anchor(n)
        move=line(t/'独立复审.md',q['j']+' · 复审')if (t/'独立复审.md').exists()else q['j']
        stills=t/'cinema/图组.md'
        film=line(stills,q['grade'])if stills.is_file()else q['grade']
        view=line(q['web'],'已测') if q['web'] else '待测'
        ver=line(o/'说明.md',q['v']) if o else '待封包'
        state='制作通过' if q['passed'] else '待美术' if q['ready'] and not q['art'] else '待网页' if q['ready'] and q['art'] else '待复审' if q['engine'] and q['pair'] else '待复验'
        intro+=['|'+'|'.join([name,ver,line(t/'ref/复玩索引.md','复玩'if q['source']else'查证'),q['qa'],q['qb'],move,film,view,state])+'|']
    names={'early':'早期','formation':'阵形','rear':'后排','two':'两目标','three':'三目标','ally':'同伴受方','coin':'取钱','item':'取物','far':'远位','self':'自身受方','failure':'失败','second':'第二目标','dry':'无效条件'}
    intro+=['','## 角色与条件变化','',
        f"本批封包中，{len(variants)} 个具名变体的工程与双版记录核查为 **{percent(sum(v[2]for v in variants),len(variants))}**。逐帧记录和机位图分别列出。独立意见归在对应招式，复查现场还包含菜单与消费差异。",'','|主条|变体|动作与双版|空间|机检|','|---|---|---|---|---|']
    for n,q,ok in variants:
        opener=next((q/'space').glob('Top_Composite*.png'),None)
        sub=names.get(q.name,q.name)+' · '+q.name
        intro+=['|'+'|'.join([anchor(n),line(q/'reopen.txt',sub),line(q/'motion.tsv','运动')+'、'+line(q/'pair.tsv','双版'),line(opener,'俯看位置'), '通过'if ok else'需复验'])+'|']
    intro+=['',*redraws(all0)]
    intro+=['','## 证据与使用边界','',
        '・'+line(skills/'造型依据.md','定妆和声样')+'按现有身份包复核。Unity 人形用来验证位置、受力和节奏。角色脸、束发和衣料看定妆与入选图。','',
        '・每段游戏复玩按有记录的进程和输入核算。同一段反复截取不增加次数。原片没有的指法、脚跟落点和呼吸只作为表演建议。','',
        '・动作与技能页不绑定旧分镜。影视现场环境、同伴独立资产、后续合击、正式影片以及未发现的游戏分支均不在这 46 项的结论内。']
    scope=shelf/'表演与反例.md'
    if scope.exists():intro[2]+='　'+line(scope,'表演与反例')
    lost=home/'_internal/林边原请求取回记录.json'
    if lost.is_file():
        events=json.loads(text(lost))['items']
        pending=[r for r in events if not (role/r['image']).is_file()]
        if pending:
            intro+=['', '・林边与店外有 '+str(len(pending))+' 次修订在传输中断后未取回。'
                  +line(lost,'两次按原编号查询的记录')+'存于人物内部资料。未取回的请求不计为图片。排练只使用各条电影图组中标为入选的画面。']
    doc(shelf/'验收分项.md','\n'.join(intro))
    print('items',len(all0),'motion',tally(all0,'author'),'web',tally(all0,'web'),'film',tally(all0,'art'),'accepted',tally(all0,'passed'),'variables',len(variants))
    for k in ('source','gallery','engine','pair','opened'):
        print(k,[a['n']for a in all0 if not a[k]])
    print('variants missing',[(n,q.name)for n,q,c in variants if not c])
    # The public reader and the table must describe the same measured versions.
    return {row['n']:(row['v'], row['passed']) for row in all0}
if __name__=='__main__':make()
