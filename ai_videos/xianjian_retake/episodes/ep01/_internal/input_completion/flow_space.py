from code import edit,ui
from pathlib import Path
p=Path('ai_videos/xianjian_retake/README.md')
s=p.read_text('utf8')
s=s[:s.index('**建筑工程**')]+'''**环境是拍摄前置条件**　每个地点先做整套 Blender。所有机位共用同一场地和同一时态。火灾、受损、布置变动影响走位或遮挡时新建实例，保留原工程。每一实例独立登记工程、母图来源、米制布局、固定锚点、材质、机位和五张校核视图。门、楼梯、通道、道具尺寸和遮挡逐一复核。高精度建模优先还原可见结构和表面。缺测量、推定几何或未独立验收的粗模只准勘景。普通环境不需要 Unity 工程。

**场次选择**　逐场选包表的 stage 绑定实例和 Blender 编号、版本、摘要。分镜跨地点或插入回忆时保留原场号，在 cuts 指定新拍摄单元的第一镜，每个连续拍摄单元只用一个实例，禁止跨单元合拍。每镜的 home 必须是该实例中登记的房间或区域。重拍沿用原实例，换版使旧凭证失效。

**逐镜写实**　从同一 Blender 设置米制机位、朝向、焦距和传感器，输出内部投影。用投影和写实照片单独生成该镜的无人背景。留存来源、镜号、机位、请求号、结果摘要与外观复核。写实背景上叠加有明确颜色、形状、朝向和位置的人物及重要物件标识，俯视图来自同一布局。送 Seedance 时说明几何仅约束位置，不继承颜色、形态或渲染风格。首帧使用本镜写实背景。禁止原始三维图、单图裁切、换名母图直传。

**动作分级**　每镜登记普通、复杂动作或武打。武打和复杂动作先从已选 Blender 导入 Unity，核验米制尺度、发力、碰撞、遮挡、路线和运镜。导出本镜 MP4 和同版工程、相机、时长及视频摘要记录，作为动作参考，缺失拦截。普通文戏无需动作视频。历史素材只供回看，未过校验不得送拍。视频提交仍按本批清单审批。

**验收证据**　'''+s[s.index('人物必须逐造型'):]
s=s.replace('正向可使用母图。反向、侧向、广角和俯视各自提供独立图片。','五向校核图分别从同一实例导出，写实母图另存。').replace('交付 .blend、Unity 场景工程、实际单位、相机和投影核对。','交付 .blend、实际单位、相机和投影核对。').replace('直接使用、裁切或换机位均可。裁切留取景范围，换机位分项记录材质、建筑、陈设、光线。','仅独立写实生成可送拍。逐项核对材质、建筑、陈设和光线。')
p.write_text(s,encoding='utf8')
p=Path('.agents/skills/ai-videos-pipeline/modules/prompts-previz.md')
s=p.read_text('utf8')
intro='''**采用 drama-assets/v2 的环境实例流程**　每处环境先有整套 Blender，每种空间变化单独登记实例。校准和审看通过后选定一个实例再拍摄，跨地点与时态从转场镜另起拍摄单元。拍摄前按 tools/scene_assets.py 及 tools/asset_registry.py 检查实际原件、来源、曝光与材质复核记录。该流程优先于本节旧包的白模可选、位置图与视频二选一规则。

- 每镜用指定实例的投影和写实环境来源独立生成高质量背景。不得上传母图裁切、Blender 或 Unity 原始画面充当写实空镜或首帧。俯视图与带景几何图分开，后者必须叠加在本镜写实背景上。以颜色和形状区分关键人物、门、柱和道具，写清参考仅用于空间和运动。禁止用多余视线图替代。
- 武打、复杂动作默认先导入同实例 Blender 到 Unity 预演。正式包须有对应 MP4、引擎与场景、实例和机位绑定、时长与文件摘要；缺失不得提交。普通场景无 Unity 依赖。保留全部参考审核、声音预览和逐批出片授权。

'''
if '采用 drama-assets/v2 的环境实例流程' not in s:
 idx=s.index('**每镜必备对应的位置图')
 p.write_text(s[:idx]+intro+s[idx:],encoding='utf8')
edit('tools/tests/test_asset_registry.py',('    data = dict(deck="moon",card="hall",title="前殿"', '    data = dict(instance="moon",layout=link(6),deck="moon",card="hall",title="前殿"'),
 ('    assert "反向" in Environment.model_validate(data).gaps()','''    with pytest.raises(ValueError,match="blender"):
        Environment.model_validate(data)
    data.update(blender=link(7),simulation="粗模")'''),
 ('    data.update(simulation="受限",limitations="无反推尺度，暂以实测平面图核对")\n    with pytest.raises(ValueError,match="双引擎"):', '''    with pytest.raises(ValueError,match="未校准"):'''),
 ('    data.update(status="pending")\n    data["views"]["侧向"]', '''    data.update(status="pending")
    assert "Blender 空间校准" in Environment.model_validate(data).gaps()
    data["views"]["侧向"]'''))

