"""Index raw evidence already played. No synthetic replay count."""
from recap import *
from collections import Counter
from datetime import datetime,timezone
def primary(n):
    return {1010:'yuan_low'}.get(n,NAMES[n-1001])
focus={
1001:['yu_base','yu_post07','yu_second','rear_post07','yu_3','formation_post07','yu_dawn','early_post07','yu_weapon166','yu_weapon169','yu_weapon184'],
1002:['wan_base','wan_post08','wan_3','three_post08'],
1003:['shen_base','shen_post09','shen_check'],
1004:['qi_hurt','qi_life03','qi_ally','qa_life03','qi_base'],
1005:['long_base','long_measure','long_four','long_cliff','long_back','long_middle','duel_base','probe128_close','probe128_back'],
1007:['fu_base','fu_win','probe128_ink'],
1011:['hu_forest','hu_forest_recheck','hu_fail','hu_checked_fail','hu_success','probe128_vessel','probe128_failed'],
1017:['escape_base','escape_replay','probe128_leave'],
1006:['bing_base','bing_ward01','bing_rear','binga_ward01','bing_probe'],
1008:['gang_base','gang_ward01','gang_rear','ganga_ward01','gang_probe'],
1009:['ning_hurt','ning_life03','ning_ally','na_life03','duel_base','ng_life03','ning_base'],
1010:['yuan_low','yuan_life04','yuan_hurt','ys_life04','yuan_ally','ya_life04','yuan_base'],
1012:['zui_base','zui_ward01','zui_rear','zuia_ward01','zui_probe'],
1013:['feng_base','feng_ward01','feng_rear','fenga_ward01','feng_probe'],
1015:['protect_base','protect_ward01','protect_rear','protecta_ward01','protect_probe'],
1016:['tian_base','tian_post08','tian_wood']}
def events(path):
    with (path/'events.tsv').open(encoding='ascii')as f:
        for r in csv.reader(f,delimiter='\t'):
            yield int(r[0]),r[5],*map(int,r[6:])
def check(n,redo=False):
    d=card(n);ref=d/'ref';factsfile=ref/'原作观察.md';marker=ref/'冻结实录.md'
    if not factsfile.exists():return
    keys=focus.get(n,[])
    if not keys:
        keys=[primary(n)]+[p.parent.name for p in refs(n) if p.parent.name!=primary(n)]
        keys=[k for k in keys if (take(k)/'capture.json').exists()]
    if marker.exists() and not redo and sha(factsfile) in marker.read_text('utf8'):return
    parts=['# '+facts[n-1001][2]+' · 实机基线','','98 柔情版。角色 0 为李逍遥。输入与结果直接取各次独立运行原件，原始事件行与后继帧保持可核查。下表的 UTC 与 PID 用来核对是否为新进程。复用下表不会增加复玩计数。','',
    link(ref,factsfile,'逐帧观察、时间码与盲区')+'　原稿 SHA-256 '+sha(factsfile),'',
    '适用于已记录的游戏资源、存档、装备、目标和变体。同机位材质、灯光、编码和版式变更沿用。本体动作节奏、轨迹、受力、命中、范围、技能条件、资源版本变化或存在争议时复验相应部分。','',
    '|用途或取材|进程|触发时钟与后继画面|条件与输入|原始连续画面 SHA-256|','|---|---|---|---|---|']
    ids=set();scopes=Counter();details=[]
    for key in dict.fromkeys(keys):
        raw=take(key);rec=read(raw/'capture.json')
        moves=[(t,i,z)for t,e,a,b,z,i in events(raw) if e=='begin_magic' and a==0 and b==facts[n-1001][1]]
        if not moves:continue
        for fn in ['frames.dat','events.tsv','inputs.txt','console.txt']:
            file=raw/fn;assert rec['files'][fn]==sha(file),(file,key)
        if (raw/'1.rpg').is_file() and rec['save_sha256']:assert sha(raw/'1.rpg')==rec['save_sha256']
        assert (rec['pid'],rec['utc'])not in ids;ids.add((rec['pid'],rec['utc']))
        times='、'.join(f'{t/1000:.3f}s F{i} 槽{z}'for t,i,z in moves)
        ctx=' · '.join(link(ref,raw/fn,label)for fn,label in [('capture.json','存档及摘要'),('inputs.txt','按键'),('console.txt','状态'),('events.tsv','事件')])
        run=link(ref,raw/'frames.dat',key)
        scopes.update([(rec['save_sha256'],rec['files']['inputs.txt'])])
        parts.append(f'|{run}|{rec["pid"]} · {rec["utc"]}|{times}|{ctx}|{rec["files"]["frames.dat"]}|')
        details+=['- '+key+' · '+sha(raw/'capture.json')+'　输入 '+rec['files']['inputs.txt']]
    assert len(ids)>=2,(n,len(ids))
    parts+=['',f'核对原始文件的独立进程 {len(ids)} 个。存档及输入均相同且在独立进程触发的组数 {sum(v>1 for v in scopes.values())}。菜单切换、补给或临时改变目标导致的其他组不作完全相同输入的声明。后继 F 在数值事件之后，不能当成命中帧。','',link(ref,ref/'复玩索引.md','原速播放与其他复现')+'　'+link(ref,home/'frames.py','原帧读取器'),'','## 采集凭据 SHA-256','',*details]
    if marker.exists():
        prior=ref/'_internal'/('冻结实录_'+sha(marker)[:12]+'.md')
        copy(marker,prior)
    doc(marker,'\n'.join(parts));print('locked',n,len(ids),flush=True)
if __name__=='__main__':
    import traceback
    for n,k,*_ in facts:
        try:check(n)
        except Exception:traceback.print_exc()
