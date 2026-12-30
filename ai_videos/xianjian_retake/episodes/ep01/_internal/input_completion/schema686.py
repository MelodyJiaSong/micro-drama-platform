from code import *
edit('tools/asset_registry.py',('class Environment(SpaceState):','class Environment(SpaceState):\n    area: ID\n    areaTitle: Label'),('if state.blender != self.blender:\n                raise ValueError("同一地点不同状态必须共用一个 Blender 工程")','if state.blender.sha256 == self.blender.sha256:\n                raise ValueError("不同实例必须使用独立 Blender 工程")'),('一个完整地点一个 Blender 文件。大堂、楼层和客房共用工程，不同时态用同一文件中的独立 Scene。','一个地点状态一份独立的完整场地文件，区域与机位共用该实例。'),('claimed, paths, states = set(), {}, set()','claimed, paths, states = set(), set(), set()'),('levels, scene_names, photo_ids, photo_hashes = {}, set(), set(), set()','projects, area_names, area_ids, photo_ids, photo_hashes = set(), {}, {}, set(), set()'),('project.subject!=building.site','project.subject!=key'),('''            if (levels.setdefault(building.site,building.blender)!=building.blender
                    or paths.setdefault(project.sha256,building.site)!=building.site
                    or (building.site,building.scene) in scene_names):
                raise ValueError("一个地点只能绑定一个 Blender 文件，各状态必须对应不同 Scene")
            scene_names.add((building.site,building.scene))''','''            if project.path.casefold() in paths or project.sha256 in projects:
                raise ValueError("每个实例必须有独立的 Blender 路径和文件摘要")
            projects.add(project.sha256)
            paths.add(project.path.casefold())
            if building.title != self.buildings[building.site].title:
                raise ValueError("同一地点的名称不一致")'''),('                claimed.add((card,key))','''                if (area_names.setdefault((building.site,env.area),env.areaTitle)!=env.areaTitle or
                    area_ids.setdefault((building.site,env.areaTitle),env.area)!=env.area):
                    raise ValueError(f"{card} 同址区域编号与名称不唯一")
                claimed.add((card,key))'''))
edit('tools/tests/test_asset_registry.py',('data = dict(instance="moon",','data = dict(area="hall",areaTitle="前殿",instance="moon",'))
edit('ai_videos/xianjian_retake/README.md',('一个地点只登记一份在用 Blender 工程。余杭客栈的大堂、二楼回廊、后厨与客房共用同一文件。打斗、火灾或陈设变化在该文件内另设 Scene，','环境库按地点 → 实例 → 区域 → 机位卡导航。每个实例独占一份完整地点 Blender 文件。余杭客栈同一时态的大堂、二楼回廊、后厨与客房共用该实例文件。打斗、火灾或陈设变化影响空间时另建独立实例和文件，'))
edit('.agents/skills/ai-videos-pipeline/modules/prompts-previz.md',('每个完整地点（level）只用一个 Blender 工程。大堂、客房、回廊和其他楼层都在同一文件内，布置变化另设 Scene。','环境按地点 → 实例 → 区域 → 机位卡组织。每个实例独占一个完整地点 Blender 工程。同实例的大堂、客房、回廊和其他楼层共用该文件。布置变化影响空间时另建实例，独立绑定工程、版本和摘要，禁止仅在原文件中增加 Scene 或复制同一文件冒充新状态。'))

