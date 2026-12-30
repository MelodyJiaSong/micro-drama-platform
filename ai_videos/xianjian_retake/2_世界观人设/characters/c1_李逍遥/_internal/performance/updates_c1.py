"""Maintain only c1's version notes, leaving the original reviews in place."""
from recap import *
changes={
1001:('v06','v07','保留斜剑与六柄的节拍，单招工作版改成彩色／哑光白模两套材质并保留实体轨迹。另测初学、两目标、后排、三敌分支。主机位七张重开图完整一致。换位分支另一次复测在 Wide U103 局部有 29 像素差，最大通道差 12/255，作为光栅差异留注。','yu_post07 rear_post07 formation_post07 early_post07'),
1002:('w02','b08','w02 集中亮斑使辨别前后柄端困难。w03 受方回应又过强，w04 降低泛白；同一站位保留从单剑升空、空白、头三线再到二十柄的时间差。b08 增加双版指纹与三目标重定位，末段留柄。','wan_post03 wan_post04 wan_post08 three_post08'),
1003:('s03','b09','s04 修正显形主体脚部。b08 双版重开在 Hand U147 仍有 4 个像素最大差 17/255，留作技术排查。从原 ZIP 隔离重导 b09，同版运动、相机、转场及双版采样表一致。七个重开机位样本均字节相同。电影峰值 g01 双手接近剑柄，g03 改为双手空出。','shen_post04 shen_post08 shen_post09'),
1016:('t02','b08','t03 调整巨剑接近目标时的空间位置与可读性。b08 沿用单剑、显形、停留、降亮、飞出的顺序。重开 Wide 无装饰 U144 在 x1306 y689 有一像素差，最大 8/255，不影响空间关系，保留重开原件。','tian_post03 tian_post08'),
1004:('life01','life03','life01 自用起手，life02 补定向同伴。起势小点和三次短促收束按原片留在受术侧。没有治疗光束。life03 从已保存工程导出，两个选择分别重开测试。基线含无缺口时施术。','qi_life01 qi_life02 qi_life03 qa_life03'),
1009:('life01','life03','双圈第一版起环过暗，外沿低于地面。life02 在接近地面时把圆弧压平并移向前方，保留两层消退先后。life03 自用和同伴分别验证。Hero U78 一处及 Side U78 两处通道差 1/255，局部放大未见轮廓或轨迹改变。','ning_life01 ning_life02 na_life02 ning_life03 na_life03 ng_life03'),
1010:('life03','life04','低体力目标是主线。life02 修正环底穿地与首帧亮度，低姿目标在 +500 后才起身。life03 主工程与重开同刻有多处分散色差，Hand U80 为 1470 处，最大 25/255，候选退回。life04 在解压后独立重导，五张数据表与 life03 完全相同。复开另一次，六张对照图字节一致，Hand 仅 x1606 y416 有 1/255 的差值，目检在后颈附近未影响判读。保留 life03 供排查。','yuan_life02 yuan_life03 yuan_life04 ys_life04 ya_life04')
}
def history():
    for n,(prev,rev,comment,keys)in changes.items():
        d=card(n);p=d/'版本记录.md';out=current(n)
        if not out or out.name!=rev:continue
        old=p.read_text('utf8')if p.exists()else '# '+facts[n-1001][2]+' · 版本记录'
        heading='## '+rev+' · 同源双版'
        if heading in old:continue
        def look(r):
            f=d/'Unity'/r
            if not f.exists()or not(f/'sequence').exists():f=home/'renders'/r/f'k{n}'
            if f.exists():
                candidates=sorted((f/'sequence').glob('Wide_Composite_*.png'))
                if candidates:
                    h=progress.peaks[n];return link(d,min(candidates,key=lambda p:abs(int(p.stem[-4:])-h)),r+' 全景')
            return r+' 见历史'
        content=[heading,'','李逍遥组 · 角色动作作者自检。只核对替身动作、运动条件与技术交付。正式美术另审。','',comment,'',
        look(prev)+'　'+look(rev)+'　'+link(d,out/'说明.md','工程与双版')+'　'+link(d,out/'一致性.tsv','实际重绘对照')+'　'+link(d,home/f'k{n}_{rev}_原速播放.tsv','原速解码播放'),'',
        '同版及前序的真实复战　'+optional(d,[(d/'ref'/x/'原速记录.md',x) for x in keys.split()]),'',
        '原片冻结后沿用既有实机证据。只改机位、材质、照明和编码时检查画面及依赖；改变节拍、目标、轨迹或证据有争议时另采。旧版审查仅适用于原版次。','',
        '候选指纹 '+sha(out/'SHA256SUMS')+'。','']
        first,_,rem=old.partition('\n')
        doc(p,first+'\n\n'+'\n'.join(content)+'\n\n## 过往版本记录\n\n'+rem if rem else first+'\n\n'+'\n'.join(content))
def visuals():
    d=card(1001)/'cinema'
    p=d/'核查.md'
    seq=[('g01','Wide_0043','起势。尚未有剑，双手聚到面前。'),('g01','Wide_0060','立剑的第一拍。剑在敌位斜上，手上没有剑。'),('g01','Wide_0083','一轮旋转后的斜停。单张不足以证明旋转角度，顺序与方向查实机。'),('g01','Wide_0093','从斜停到多道掠影。'),('g01','Wide_0103','峰值全景。剑格分列，锋尖左下，右臂与敌方拳架可见。'),('g03','Wide_Body_0103','同一峰值的无外放效果美术参考。人物和背景为独立定帧，不能做像素相减。'),('g02','Hand_0103','补手部及视线。并指是表演设计。反向特写不可接作同侧全景。'),('g01','Wide_0123','末段两道剑影。敌方还未大幅后仰。'),('g02','Wide_0127','已散，敌方缩肩但不摊开双臂。g01 过度后仰，退回保留。'),('g01','Wide_0146','撤手。无实体剑被握回。')]
    seq+=[(ed,'Field'+view+'_0103',label)for view,ed,label in [('Front','g01','正向，含前景遮挡。'),('Side','g02','横侧，核对双方距离。'),('Back','g01','背向，衣摆剪影。'),('Three','g01','前侧四分之三，核对视线。'),('Top','g01','俯视检查相对站位。投影下剑影与对手存在遮挡，不从此图反推剑数。')]]
    lines=['# 御剑术 · 视觉取舍','','参考体为本剧 c1_X48B-01。校准版本 Unity v07。美术候选，未获独立签字。实体剑、出现方向和时间看原片与工程。雪山、逆光、折射与衣带为改编。电影定帧不保证逐像素连续，后续几何和动作参考用白模版。','',
    '|版本|定帧|用途与边界|','|---|---|---|']
    for ed,name,notes in seq:
        q=d/ed/(name+'.png')
        lines+=[f'|{ed}|'+link(d,q,name)+'|'+notes+'|']
    lines+=['','[退回的过度反应](g01/Wide_0127.png) 仅用于差异复查。U156 的旧任务未返回可验证图片，未把该任务重提或记作成功。U146 为实际收势中的另一拍。独立复核仍需比较姿态、武器层次和遮挡。']
    doc(p,'\n'.join(lines))
    table(d/'入审清单.tsv',[['版次','定帧','SHA256']]+[[e,i,sha(d/e/(i+'.png'))]for e,i,_ in seq])
if __name__=='__main__':history();visuals();run_catalog()
