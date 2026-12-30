from units import *
take_notes = {
 "M003": ("真人背影从林道走上湿石，原先的蓝色站位块消失。","镜头收尾仍留较大背影，没有完全越肩。","候选，等相邻远景核对"),
 "M004": ("青叶颜色和石面比前版更深，第一步方向正确。","叶片边缘很厚，几个叶片如同一个模具，水纹和平台紧贴空景渲染。","不通过，暂不入成片"),
 "M005": ("能看清荷叶路的去向，人物正常。","主路叶片的弧度、间距、厚度高度重复，水面纹路平铺，远柱和空景渲染一致。","不通过，暂不入成片"),
}
for k,(good,bad,verdict)in take_notes.items():
 folder=W/k; source=read(folder/'video.json'); assert sha(folder/'original.mp4')==source['sha']
 assert read(folder/'qc.json')['video']==source['sha']
 details=read(folder/'review-meta.json')
 assert details['sha']==source['sha']
 (folder/'review.md').write_text(f"""# {k} 水阵回片初查

让观众和少年一起发现雾中水路，人物脚下有真实的受力和变化，环境保持真人实景质感。

## 已看到的内容

{good}

## 仍有的问题

{bad}

## 初查结论

{verdict}。本次为首轮画面检查，声音、全段连续性与发行验收另审。没有追加出片。

[回片](original.mp4) · [多帧抽查](sheet.jpg) · [旧版、新版、外观及机位图](comparison.jpg)

原片校验值 `{source['sha']}`
""", encoding='utf8')
