from code import *
from base import *
edit(d/'README.md',('环境库按地点 → 实例 → 区域 → 机位卡导航。','[环境库](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background)按空间递归导航，例如余杭镇 → 余杭客栈 → 主楼 → 二楼 → 逍遥卧房。剧情实例在节点页切换，LOD 单独登记。归属、局部米制坐标、门窗通道与模块引用见 \`_internal/environment_spaces.json\`。没有独立模型的聚合节点仅供导航。'.replace(chr(92),'')))
p=Path('.agents/skills/ai-videos-pipeline/modules/prompts-previz.md')
edit(p,('环境按地点 → 实例 → 区域 → 机位卡组织。','环境按空间递归组织，剧情实例和 LOD 分开管理。有环境的剧须登记 \`_internal/environment_spaces.json\`，按 \`tools/schemas/environment-spaces.schema.json\` 与资产登记交叉校验。节点只有一个父级，禁止成环或重复归属。坐标采用父级局部米制坐标，X 东、Y 北、Z 上，原点为包围盒中心，绕 Z 轴旋转角度以度计。校验空间边界、门窗两端和可通行连接。每个镜头由场次选定的实例和机位卡唯一解析到空间、工程版本与相机，缺失时补资产并阻断出片。LOD0 至 LOD3 分别登记特写、室内、街景、远景来源，缺项留空且阻断验收。仅实例主页提供整场工程下载。'.replace(chr(92),'')),('同实例的大堂、客房、回廊和其他楼层共用该文件。','同实例的大堂、客房、回廊和其他楼层共用该文件。子空间可引用独立的 Blender 集合模块，须锁定来源并打包依赖。基准机位可供对照，缺少当前实例机位时不可自动替代。实机回访与美术扩展分别登记，不用相邻空间的截图冒充本处细节。'))

