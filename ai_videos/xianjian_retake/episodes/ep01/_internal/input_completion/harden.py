from code import edit,ui
edit('tools/scene_assets.py',
('    stage: StageBinding | None = None','''    stage: StageBinding | None = None
    # Historical chapters may intercut locations. Each uninterrupted unit has one project.
    cuts: dict[ID, StageBinding] = Field(default_factory=dict)

    def unit(self, shot_id):
        binding=self.stage
        first=self.shots[0].id
        for s in self.shots:
            if s.id in self.cuts:
                first,binding=s.id,self.cuts[s.id]
            if s.id==shot_id:
                return first,binding
        raise ValueError("拍摄场次没有该镜")

'''),
('        if len({s.id for s in self.shots})', '''        if set(self.cuts)-{s.id for s in self.shots[1:]}:
            raise ValueError("转场须绑定后续镜头")
        if len({s.id for s in self.shots})'''),
('        required=set()', '        required=set()\n        units=set()'),
('                info=reports[sid].get(st)','''                first,binding=scene.unit(st)
                units.add((sid,first))
                if len(units)>1:
                    raise ValueError("跨拍摄场次不得合为同一生成组")
                info=reports[sid].get(st)'''),
('    if (not scene.stage or not env or env.instance!=scene.stage.instance\n            or env.blender!=scene.stage.blender','    _,binding=scene.unit(shot.id)\n    if (not binding or not env or env.instance!=binding.instance\n            or env.blender!=binding.blender'),
('        selected=home_env.select(scene.stage.instance) if scene.stage else None','        first,binding=scene.unit(shot.id)\n        selected=home_env.select(binding.instance) if binding else None'),
('instance=scene.stage.instance if scene.stage else None, actionType=', 'instance=binding.instance if binding else None, unit=first, actionType='),
('def action_type(text):','''def action_type(text):'''),
('武打|搏斗','挥掌|挡鞭|腾空举刀|劈落|剑法演示|举剑|急刺|出掌|横斩|迎击|飞踢|抬腕接剑|逼退|刀光|打中|回旋踢|破阵|穿云掌|对打|斗剑|挡剑|横扫|掌心火|攻防|武打|搏斗'),
('追逐|翻滚','追逐|落雷|石像倒塌|砸碎|岩崩|追逃|轻功|登剑|御风|乘剑|越崖|蹬地|石屑飞起|塌陷|越过屋脊|越窗|翻滚'),
('if action_type(json.dumps(body,ensure_ascii=False))!="普通"', 'if action_type(json.dumps(body,ensure_ascii=False))!="普通"'),
('                for link in (use.plate,proof.overhead', '''                if proof.unityMotion and not any(r.get("asset")==proof.unityMotion.id and r.get("kind")=="video"
                        for r in group["inputs"]):
                    raise ValueError("实际上传缺少 Unity 视频")
                for link in (use.plate,proof.overhead'''),
('        require(use.method=="写实生成"', '''        require(use.method=="写实生成"'''),
('        if p.firstFrame:', '''        require(rec.status in ("current","source") and source.status in ("current","source"),"机位或生成凭证未生效")
        if p.firstFrame:'''),
('            data=MotionRecord.model_validate_json','''            import subprocess
            result=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
                "stream=width,height:format=duration","-of","json",str(root/video.path)],
                capture_output=True,timeout=15,check=True)
            probe=json.loads(result.stdout)
            require(probe.get("streams"),"预演缺少视频轨")
            data=MotionRecord.model_validate_json'''),
('            require((data.instance', '''            require(abs(float(probe["format"]["duration"])*1000-data.durationMs)<100,"预演时长与导出记录不一致")
            require((data.instance'''),
('        except (ValueError,KeyError,OSError) as ex:\n            failed["动作分级', '        except (ValueError,KeyError,OSError,subprocess.SubprocessError) as ex:\n            failed["动作分级'),
('            import subprocess\n            result=', '            result='),
('import re\nfrom typing','import re\nimport subprocess\nfrom typing'))
edit('tools/asset_registry.py',
 ('or self.buildings[env.instance].site!=building.site', 'or env.instance not in self.buildings or self.buildings[env.instance].site!=building.site'),
 ('        if self.status=="current" and self.gaps():','        if self.status=="current" and self.gaps():'),
 ('        if not episode or not (episode/', '        if not episode or episode.parent.parent.resolve()!=owner.resolve() or not (episode/'))
edit(ui/'components/SeedanceInputsPage.tsx',('environment?: {deck:string;', 'environment?: {instance?:string;unit?:string;actionType?:string;deck:string;'),('      <span>母图 {env.version}', '''      {env.instance && <span>实例 {env.instance} · 起镜 {env.unit?.toUpperCase()} · {env.actionType}</span>}
      <span>母图 {env.version}'''))

