from code import edit,ui
from pathlib import Path
edit('tools/asset_registry.py',('class EnginePair(Base):','class EnginePair(Base):\n    blenderProject: Link'),('        if self.status == "current" and self.gaps():','''        # "current" selects the active version. Completion additionally requires the paired audit.
        if self.status == "current" and (self.simulation in ("待建","受限") or not self.materials
                                         or not self.anchors or len(self.views)!=5):'''),('                for link in (pair.blenderRender,pair.unityRender,pair.inspectionView):','''                comparison_scene = pinned(pair.blenderProject,"geometry")
                if comparison_scene.subject!=key or env.master not in comparison_scene.sources:
                    raise ValueError("Blender 对比工程未绑定母图")
                for link in (pair.blenderRender,pair.unityRender,pair.inspectionView):'''))
edit("tools/scene_assets.py",('for link in (pair.blenderRender,pair.unityRender,pair.inspectionView,pair.unityProject):','for link in (pair.blenderProject,pair.blenderRender,pair.unityRender,pair.inspectionView,pair.unityProject):'))
edit(Path(__file__).parent/'publishdual.py',(" env.update(simulation='粗模',limitations="," project=asset(bfile,'geometry','geometry','blender')\n if not env.get('blender'):env.update(simulation='粗模',limitations="),("blender=asset(bfile,'geometry','geometry','blender'),\n  comparison=dict(master=","blender=project)\n env.update(comparison=dict(blenderProject=project,master="),("for l in [v.master,v.blender,pair.blenderRender","for l in [v.master,v.blender,pair.blenderProject,pair.blenderRender"))
edit(ui/'components/ProductionCards.tsx',('env.status==="current"?"已定稿":"待审"', 'env.status==="current"&&!env.missing.length?"验收完成":"待验收"'),('mediaUrl(env.previews[key].path)+"&v="+env.previews[key].sha256','"/api/media?path="+encodeURIComponent(env.previews[key].path)+"&v="+env.previews[key].sha256'))

