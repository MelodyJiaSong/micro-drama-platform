from pathlib import Path
f=Path(__file__).resolve().parent.parent/'lotus_photo127/publish.py'
s=f.read_text('utf8').replace("from case_data import *","from cases129 import *").replace('specs,60','specs,62')
def swap(a,b,v):
 global s
 i=s.index(a);j=s.index(b,i);s=s[:i]+v+s[j:]
swap(' loc=', ' folder=',' loc=criterion\n')
s=s.replace('逐像素比较右半幅与单独提供的原图。仅按解码后的图像内容核对。','仅对本题给出标记的校准图按像素验证，不能据此宣称自然画面已通过。').replace('fixture(subdir,idx)','fixture(subdir,idx,k)')
s=s.replace(" (folder/'run.py').write_text(runner+main,",''' runner=(R/'tools/cut_continuity.py').read_text('utf8')+'\\n\\ndef check(folder):\\n    return run_pair(folder, '+repr(k)+')\\n'
 (folder/'run.py').write_text(runner+main,''')
s=s.replace("'appearance-match' if img","'blocking-continuity' if img")
swap("dict(purpose=","question=label,","dict(purpose=('验证图片审查能否发现以下错误。' if img else '验证提示词审查能否发现以下错误。')+problem,input=scene,setup=scope+'固定这些条件，仅对照两张图中的标记。' if img else scope+'只核对给出的拍摄指令，不检查实际画面。',")
swap(" flow=f'"," flows.append",''' flow=f'continuity("{scene}", "同一对象的后续画面。", "{scope}", "{criterion}")' if img else f'prompt("{scene}", "{criterion}")'
''')
s=s.replace('    "appearance-match": ("image", {"pair"}),','    "blocking-continuity": ("image", {"pair"}),').replace('"pulse-held"','"appearance-slot"').replace('"unanswered-decision"','"source-credit"')
s=s.replace("p=app/'apps/ui/test/eval-suite.test.tsx';","p=app/'apps/ui/test/eval-suite.test.tsx';")
exec(compile(s,str(f),'exec'))