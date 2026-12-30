"""从已封存的工程包生成下载说明，工作目录与历史包分开。"""
from state import *
from edition import KEEP,SET7
import zipfile
def downloads():
    current=load(M/'checks/v009/reopen.json')
    assert current['state']=='通过' and len(current['entries'])==21
    assert current['frames']==6252
    for rev in ('v005','v006','v007','v008','v009'):
        src=load(M/'takes'/rev/'source.json')
        z=C/src['artifact'];assert digest(z)==src['archiveSha']
        with zipfile.ZipFile(z) as f:
            assert f.testzip() is None and len(f.namelist())==len(src['hashes'])
            for rel,sha in src['hashes'].items():
                assert hashlib.sha256(f.read('C6Motion/'+rel.replace(chr(92),'/'))).hexdigest()==sha
            assert 'C6Motion/Assets/Scenes/C6.unity' in f.namelist()
        def jump(v):return ref(C/'motion'/v/'README.md',v)
        active=[a for a in NAMES if status_rev(a)==rev]
        names=['- '+ref(head(k),k+'　'+NAMES[k])+'　'+PHASE[k] for k in active]
        note={
            'v008':'保留三条原导出和手位修正。导出后若要保留预览速度、循环与播放状态，请使用 '+jump('v009')+'。',
            'v009':'**要改动作，打开这一份。** 七招和十四段表演都在同一场景。每次先选一条，再调时间、机位和分层。旧版视频按原样保留，当前工作工程为 v009。',
            'v007':'这份旧包用于核对原导出。调整手位时，部分动作会在有效时段以外跳变，导出预检也可能丢失手位。编辑和重算请用 '+jump('v009')+'。',
            'v006':'保留其中 6 段表演及其导出记录。其余条目已换版。打开 '+jump('v009')+' 编辑和重算，避免旧版手位偏差。',
            'v005':'仅供还原初审意见和早期动作。当前条目均已换版，勿将这里的姿态或光效用于新镜头。'
        }[rev]
        body=['# 酒剑仙 · Unity 工程 '+rev,'',note,'',
            filelink(z,'下载 '+z.name)+'　'+ref(C/'C6Motion/README.md','当前工程操作说明')+'　'+ref(C/'交付核对.md','逐条验收')+'　'+ref(C/'c6_醉道士.md','人物主页'),'',
            '其他版本　'+'　'.join(jump(v) for v in ('v009','v008','v007','v006','v005')if v!=rev),'',
            '## 打开与核对','',
            '将 ZIP 解压到新文件夹，保留目录结构。在解压目录运行以下 PowerShell 命令。历史工程独立打开，避免覆盖工作目录。','',
            '```powershell','unity open (Resolve-Path -LiteralPath ".\\C6Motion").Path','```','',
            '使用 Unity 6000.7.1f1。首开等待 Library 建好后，打开 Assets/Scenes/C6.unity，选中 Motion desk。在 Game 窗口选 16∶9。点 Peak 看关键拍，Frame 每格为 1/30 秒。切换 White 与 Bare 核对姿态和道具，再换正面、侧面、背面、前侧和俯视机位。','',
            '这是可编辑的动作替身，含场地和受方占位。人物定妆、实机原片、彩色与白模视频由人物档案单独提供。多人段只核本人的动作和接触点。','',
            '## 当前仍使用此版导出的条目','',*(names or ['无。当前动作请见 '+jump('v009')+'。']),'',
            '## 下载校验','',
            f'压缩包 {z.stat().st_size:,} 字节，包含 {len(src["hashes"])} 个文件。可用下列命令比对 SHA-256。','',
            '```powershell','(Get-FileHash -Algorithm SHA256 -LiteralPath ".\\'+z.name+'").Hash','```','',
            '`'+src['archiveSha']+'`','']
        if rev=='v009':
            assert current['archive']==digest(z)
            body[body.index('## 当前仍使用此版导出的条目'):body.index('## 下载校验')]=[
                '## 重开实测','',
                '在空目录解压下载包，使用 Unity 6000.7.1f1 打开场景，重算 21 条、共 6,252 帧。零偏移、只改视线和有效时段外的双手均保持原位。统一探针单侧满幅约 58.95 毫米，半幅约 29.48 毫米。自定义导出再测醉仙封魔大法、空中落剑救场和饮酒表演，修改只在所选时段内生效。','',
                'v009 修复导出后的预览状态。分别在设坛 U520 和林中 U250 播放、饮酒表演 U87 暂停，三次都用四分之一倍速并勾选循环。导出返回后，所在帧、播放或暂停、速度和循环都与导出前一致。21 条的姿势、相机、接触、兵器与画幅记录同 v008 逐帧一致。','',
                '林中先留剑，U215 从上沿只露鞋，U228 看到整身，U242 右脚承重。入画时地面投影出现得略快，合成时可把影子单独缓入。','',
                '## 逐项选择','',
                '这份工程可以打开全部条目。原导出列指彩白双片实际来自哪一版。原包只供核对，修改时统一打开本页的 v009。相机默认全景，动作 U 号从零开始。','',
                '| 动作 | 时段 | 帧范围 | 原导出 | 打开双版 |','|---|---|---|---|---|',
                *['| '+ref(head(k),k+' '+NAMES[k])+' | '+PHASE[k]+' | U0–'+str(current['entries'][k]['frames']-1)+' | '+status_rev(k)+' | '+page_links(k,status_rev(k))+' |' for k in NAMES],'']
        out=z.parent/'README.md'
        if out.exists():assert out.read_text('utf8').startswith('# 酒剑仙 · Unity 工程 '+rev)
        textfile(out,'\n'.join(body))
        print(rev,len(active),digest(z)[:12])
if __name__=='__main__':downloads()
