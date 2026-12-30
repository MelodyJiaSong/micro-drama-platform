from code import edit
from pathlib import Path
p=Path('ai_videos/xianjian_retake/README.md')
edit(p,('# 《仙剑奇侠传》重拍\n','''# 《仙剑奇侠传》重拍

## [全剧场次核对](http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2Fep01_s1)

左侧按集选场。每集从 S1 开始，每场按主版顺序从 ST1 连续编号，独立预演单列。固定地址使用分集和场号，例如 [EP03 S1 登岛入林](http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2Fep03_s1)。路径中的第一个 ep01 是存储目录，实际分集由末段决定。

- **镜头列表**保留本场全部镜头，逐镜核对状态、原片、剪入记录、Prompt 和上传原件。重出只更新对应镜头，不能用当批清单覆盖整场。手动重出标记保存在当前浏览器，不会提交生成。
- **场景信息**汇总本场输入验证、原片使用、背景和连续性。切换历史版本时保留原始记录，当前输入只挂在主版上。
- **更新**以 \`_internal/scene_assets.json\` 的主版镜序为准，同步场次目录、各版本分镜、正式输入和导航。每次更新运行 \`python tools/shot_pack.py sync ai_videos/xianjian_retake/episodes/ep01 --scene-inputs\`。不能跳号、缺镜或混用其他集的同号镜头。原始提交、剪辑时间线和下方历史预览保留来源编号，通过映射回查。

## 历史预览
'''))
with Path('tools/tests/test_scene_assets.py').open('a',encoding='utf8') as f:f.write('''

def test_local_numbers_reset_and_reject_gaps():
    from tools.scene_assets import EpisodeAssets

    def scene(part):
        return dict(part=part, title="入林", sheet="local.json", sha256="0"*64,
                    shots=[dict(id="st1", title="初见", characterPackages={}, speakers=[],
                                references=[], unresolved=[])])

    data = dict(numbering="local-v1", drama="demo", episode="ep01",
                scenes={"ep01_s1":scene("ep01"), "ep02_s1":scene("ep02")})
    EpisodeAssets.model_validate(data)
    data["scenes"]["ep02_s1"]["shots"][0]["id"] = "st2"
    with pytest.raises(ValueError, match="连续排列"):
        EpisodeAssets.model_validate(data)
    data["scenes"].pop("ep02_s1")
    data["scenes"]["ep02_s2"] = scene("ep02")
    with pytest.raises(ValueError, match="连续排列"):
        EpisodeAssets.model_validate(data)
''')
