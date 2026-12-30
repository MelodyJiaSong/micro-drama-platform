from code import *
edit("ai_videos/xianjian_retake/README.md",("**环境是拍摄前置条件**", """**资产主页**　[环境总览](http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%83%8C%E6%99%AF)按地点与状态进入唯一主页，原件计数含母图、正反侧向、广角全景、俯视布局、Blender 工程和空间布局文件。五个机位图供内部核对。下方关联镜头按实例隔离，来源待对照的历史图不得直接复拍。 [角色包](http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%A7%92%E8%89%B2)按角色和版本核对定妆、三视图、开心悲伤愤怒三表情、整卡和声样。单份原件以登记编号定位，提供版本、文件摘要及预览。原件齐备后仍须逐项验收。

**环境是拍摄前置条件**"""))
with Path('tools/tests/test_scene_assets.py').open("a",encoding="utf8") as f:f.write('''

@pytest.mark.parametrize("kind", ["普通", "武打", "复杂动作"])
def test_no_raw_background_or_unbound_stage_can_pass(kind):
    from types import SimpleNamespace
    from tools.scene_assets import production_issues
    scene = SimpleNamespace(unit=lambda key: (key, None))
    shot = SimpleNamespace(id="st1", title="室内", actionType=kind, environment=None)
    issues = production_issues(None, scene, shot, None, {}, None)
    assert {"场次实例与 Blender", "本镜写实背景与来源", "俯视与带景几何标识"} <= issues.keys()
    assert ("动作分级与 Unity 预演" in issues) == (kind != "普通")
''')
