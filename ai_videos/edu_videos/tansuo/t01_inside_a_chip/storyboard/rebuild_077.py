"""本期v3重构：旧文件先备份；字幕句号沿用候选编号，空号不补造。"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
TOPIC = ROOT/'ai_videos/edu_videos/tansuo/t01_inside_a_chip'
REVIEW = TOPIC/'reviews/checklist_077'
BACKUP = ROOT/'.audit/adhoc_agents/2026-11-21/chip-checklist-077/before'

def backup():
    files=['script.md','script.en.md','beats.md','story_v2.md','dialogue_review.json','audio_preview.json','audio_preview.en.json','storyboard/build_preview.py','storyboard/storyboard.json','storyboard/storyboard.en.json','audio/preview_manifest.json','audio/preview_manifest.en.json','audio/preview/timeline.json','audio/preview/en/timeline.json']
    for name in files:
        src=TOPIC/name
        dst=BACKUP/name
        if src.exists() and not dst.exists():
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(src,dst)

def chinese():
    backup()
    REVIEW.mkdir(parents=True,exist_ok=True)
    text=(TOPIC/'reviews/flow_rebuild_20261121/rewrite.zh.md').read_text(encoding='utf-8')
    overrides={
        'n07':'好，走。',
        'n10':'等我把这个放下。',
        'n11':'开关就在这里面？',
        'n12':'对，外面这层叫封装，保护里面那片薄薄的硅。开关做在那片硅上。',
        'n14':'你看。',
        'n15':'这么薄……下面这些球呢？把它垫起来的？',
        'n18':'在硅片朝着主板的这一面，咱们绕过去。',
        'n25':'到了。这里小到普通可见光都分不清，接下来用放大的示意看。',
        'n38':'所以不是电流穿过这层绝缘层，是电场在控制里面的电子？',
        'n39':'对。靠近绝缘层的电子多起来，就能形成导电通道。',
        'n50':'看这个局部放大。按这里的模型、沿这个方向数，只有几十层原子那么厚。',
    }
    rows=[]
    out=['# t01 芯片：找一个不动的开关（中文v3，follow-up 077）','','> 探索表是默认的神奇工具；直接缩小进入同一展示样品。科学结构与电流特效标示意，不把这种展示说成纳米实拍。','']
    for line in text.splitlines():
        heading=re.match(r'## (\d+) · (.+)',line)
        if heading:
            out+=['',f'## s{heading[1]} {heading[2]}']
        match=re.match(r'- (n\d+) \[([^]]+)\] (.+)',line)
        if match and match[1] not in {'n08','n09','n13'}:
            key,who,words=match.groups()
            words=overrides.get(key,words)
            out.append(f'- {key.replace("n","l",1)}: [{who}] {words}')
            rows.append({'id':key.replace('n','l',1),'speaker':who,'text':words})
    (TOPIC/'script.md').write_text('\n'.join(out)+'\n',encoding='utf-8')
    (REVIEW/'lines.zh.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    chinese()
