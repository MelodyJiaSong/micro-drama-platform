from code import edit
from pathlib import Path
d=Path('ai_videos/xianjian_retake')
edit(d/'README.md',('## 资产包验收标准 v2','''## 资产包验收标准 v2

[全环境双引擎对照](http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%83%8C%E6%99%AF) · [人物造型与声样](http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%A7%92%E8%89%B2)

「在用」表示当前所选版本。「验收完成」要求本类必备原件、来源与版本全部有效，且复核记录与该包指纹一致。任一必验项缺失即待验收；更换原件或包版本后重新复核。资产结构通过不等于美术或声音已通过。剧级清单在 \`_internal/asset_acceptance.json\`。

**环境对比怎么读**　并排与滑动对照使用同一张母图、同一张三维网格和同一机位，对照 Blender Cycles 与 Unity Standard。空间检查显示母图和斜侧视角，可以看出遮挡边缘的拉伸。首轮用 [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small) 估算可见面的相对深度，材质包含现场照片或母图已有光照。此轮只评估小范围移机与材质表现。引擎采样、色彩管理、纹理压缩和光照实现不同，不按单张明暗判定引擎优劣。

**验收证据**　环境必须补齐视图、固定物、材质、校准后的 Blender 工程、可重开 Unity 场景、同机位对比和完整遮挡面。人物必须逐造型复核本人、正侧背、三种表情、整卡及声样。两类验收均要求复核人、对应包的内容指纹和登记的证据文件。角色研究原页不能直接当成角色包使用。
'''),('尽量交付 Blender 工程、实际单位、相机和投影核对。粗模或已校准必须能追溯到 .blend。受限时说明原因，仍需广角和俯视资料。','交付 .blend、Unity 场景工程、实际单位、相机和投影核对。粗模或受限状态保留原因和进度，不能标为完成。'))
p=d/'2_世界观人设/_internal/environment_lab/.gitignore'
p.write_text('*/mesh.f32\n*/unity.zip\n*/surface.bin\n','utf8')

