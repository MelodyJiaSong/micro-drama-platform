"""两份场地交接页的阅读辅助。这里只做文字排版和已签数据的展示。"""
import json,re,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
def published(versions):
    tool=Path.cwd()/'tools'/'environment_review.py'
    signature=hashlib.sha256(tool.read_bytes()).hexdigest()
    paths=sorted((root/'reconciliation').glob('publish_readback_*.json'),key=lambda p:p.stat().st_mtime,reverse=True)
    for p in paths:
        item=json.loads(p.read_text('utf8'))
        if item['versions']!=versions or item['toolSha']!=signature:continue
        when=item['when'][:16].replace('T',' ')
        counts='，'.join(f'有 {n} 个机位显示「{k}」' for k,n in item['counts'].items())
        text=f'{when} 用仓库工具核对本表的 13 个版本，空间结构读取成功。{counts}。'
        if len([l for _,l in item['rules']if 'min_length=2'in l or 'len(study.rounds)-2'in l])==2:
            text+='资产模板采用分项复测和一次独立终审。发布工具仍要求最近两轮分别完整通过，分项结果不能替代发布回执。'
        return [text,'']
    return []
def change_notes(records,reviewed):
    changes=[e for e in records if e['op']=='change']
    if not changes:return ['首审分项继承，限当前工程、机位与视图。'if reviewed else'待首审。','']
    lines=['**各版修改与复测范围**','']
    seen=set()
    for entry in changes:
        tag=Path(entry['kit']).stem.rsplit('_',1)[-1]
        impact='、'.join(str(k)for k in entry['impact'])
        parts=[t.strip()for t in re.split('。+',entry['reason'])if t.strip()]
        added=[s for s in dict.fromkeys(parts)if s not in seen]
        seen.update(parts)
        what='。'.join(added)+'。'if added else '沿用上一版的复测条件，重新核对本版工程及其证据。'
        lines.append('- **'+tag+'**　复测第 '+impact+' 项。'+what)
    return lines+['']
def evidence_copy(row,records):
    # 待审意见的全文已按版本写在相邻的版本记录中，不再逐格重复同一段话。
    if row[0]=='待审':
        for entry in reversed(records):
            if entry['op']=='change'and entry['reason']==row[1]:
                tag=Path(entry['kit']).stem.rsplit('_',1)[-1]
                return '待复测，见上方 '+tag+' 版的修改记录。'
    return row[1]
