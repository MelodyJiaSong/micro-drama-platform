from lab import *
n=1016;rev='b08'
pr=unpack(n,rev,'probe_b08_tian43')
sc=pr/'Assets/C1/Editor/Delivery.cs'
old,updated=["s.Evaluate(i0.peak);V snap=s.actor.Point;\n        float old=i0.stepLength;\n        try{i0.stepLength=old+.015f;s.Evaluate(i0.peak);text+=\"\\neditDelta_m=\"+V.Distance(s.actor.Point,snap);}\n        finally{i0.stepLength=old;}\n        s.Evaluate(0);s.Evaluate(i0.peak);text+=\"\\nrestoreDelta_m=\"+V.Distance(s.actor.Point,snap);\n        ","int editFrame=(i0.key==1016||i0.key==1014||i0.key==1017||i0.key==1005)?43:i0.peak;\n        text+=\"\\neditFrame=\"+editFrame;\n        s.Evaluate(editFrame);V snap=s.actor.Point;\n        float old=i0.stepLength;\n        try{i0.stepLength=old+.015f;s.Evaluate(editFrame);text+=\"\\neditDelta_m=\"+V.Distance(s.actor.Point,snap);}\n        finally{i0.stepLength=old;}\n        s.Evaluate(0);s.Evaluate(editFrame);text+=\"\\nrestoreDelta_m=\"+V.Distance(s.actor.Point,snap);\n        "]
before=sc.read_text('utf8')
assert before.count(old)==1
sc.write_text(before.replace(old,updated),'utf8')
import difflib
out=card(n)/'_internal/检查'/rev
out.mkdir(parents=True,exist_ok=True)
(out/'检验点补充.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True),sc.read_text('utf8').splitlines(True),fromfile='Delivery.cs',tofile='Delivery.cs')),'utf8')
assert start('tianspan43',['check','-rev','span43','-ids','1016','-proofWidth','1920'],pr)==0
checklog('tianspan43',n)
folder=pr.parent/'_internal/performance/renders/span43/k1016'
base=bundle(n,rev)
for fi in ['motion.tsv','cameras.tsv','transition.tsv']:
 assert sha(base/fi)==sha(folder/fi)
t=(folder/'reopen.txt').read_text('utf8');print(t)
assert 'restoreDelta_m=0' in t and 'editFrame=43' in t and float(t.split('editDelta_m=')[1].splitlines()[0])>.005
with zipfile.ZipFile(base/'k1016_b08_Unity.zip') as z:
 for name in z.namelist():
    if name.startswith('C1Motion/Assets/')and not name.endswith('/Delivery.cs'):
        assert z.read(name)==(pr.parent/name).read_bytes(),name
copy(folder/'reopen.txt',out/'起势帧改参.txt')
doc(out/'补测.md','# 天剑 · 编辑点补测\n\n原峰值 U144 此时剑体独立，施法者已淡出，步长变化不再作用于指尖。解压同一包，临时调整验证器取样点到实际进身的 U43，原场景、动作与运行逻辑不改。重开运动、目标、机位与衔接表字节一致。\n\n[取样调整](检验点补充.diff) · [重算及复位结果](起势帧改参.txt)\n\n压缩包 SHA-256 '+sha(base/'k1016_b08_Unity.zip')+'。补测表 '+sha(out/'起势帧改参.txt'))
