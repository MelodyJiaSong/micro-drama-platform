import json

import pytest

from tools import seedance_schema as sd


@pytest.fixture
def plan():
    shot = dict(key="s1_st1", actors=[dict(name="甲", marker="蓝圆", appearance="穿浅灰粗布长袍和布鞋。", performance="低头等待对方开口说话。")],
                scene="木门前有两级石阶和扶手。", frameZero="青年站在石阶下方看向木门。",
                positions="青年靠画左面向右边木门。", camera="平视中景，固定机位不移动。",
                light="窗外日光照亮左侧肩膀。", sound="衣袖抖动时有轻微摩擦声。",
                beats=[dict(startMs=0, endMs=4000, movement="原地不动", action="开口后缓慢抬头看向门外。")],
                dialogue=[dict(startMs=100, endMs=900, speaker="甲", delivery="低声", words="请进。")],
                endFrame="保持目光，停在抬头之后。")
    spec = sd.Prompt(id="ep1_s1_st1", seconds=4, mode="scene", ratio="16:9", shots=[shot],
                     style="真人摄影，自然光与真实织物。", negatives=["水印"], requirements="保持连续，不切镜头。")
    refs = []
    for i, slot in enumerate(["plate", "overhead", "blocking", "card", "voice"], 1):
        name = slot + (".mp3" if i == 5 else ".png")
        refs.append(dict(asset=slot, assetVersion="1", slot=slot, role=slot, name=name, path="upload/" + name,
                         tag="@音频1" if i == 5 else f"@图片{i}", kind="audio" if i == 5 else "image",
                         usage="只参考本镜标明的内容。", purpose=sd.PURPOSE[slot],
                         emotions=["开心", "悲伤", "愤怒"] if i == 4 else [],
                         character="甲" if i >= 4 else None, sha256=str(i)*64, bytes=12,
                         referenceUse="generation-reference"))
    prefix, bodies, suffix = sd.render(spec, sd.Uploads(inputs=refs))
    row = dict(text=bodies[0], staging=dict(key=shot["key"], positions=shot["positions"]),
               inputViews=dict(plate="1"*64, camera="2"*64, figures="3"*64))
    return dict(schemaVersion=sd.VERSION, format="16:9 · 720p",
                groups=[dict(id="G1", promptSpec=spec.model_dump(), seconds=4, shots=[row],
                             inputs=refs, prefix=prefix, suffix=suffix)])


def test_both_validation_columns_are_computed(plan):
    assert [row["status"] for row in sd.validation_report(plan)] == ["passed", "passed"]
    plan["groups"][0]["inputs"].pop(1)
    assert sd.validation_report(plan)[1]["status"] == "failed"
    plan["groups"][0]["promptSpec"]["shots"][0].pop("camera")
    assert [row["status"] for row in sd.validation_report(plan)] == ["failed", "failed"]


def test_uploaded_position_must_match_prompt_and_blocking_slot(plan):
    group = plan["groups"][0]
    row = group["shots"][0]
    row["staging"]["view"] = "@图片3"
    assert sd.validation_report(plan)[0]["status"] == "failed"
    group["promptSpec"]["shots"][0]["positionReference"] = "@图片3"
    _, bodies, _ = sd.render(sd.Prompt.model_validate(group["promptSpec"]), sd.Uploads(inputs=group["inputs"]))
    row["text"] = bodies[0]
    assert "按@图片3定位" in row["text"]
    sd.validate_plan(plan)
    row["staging"]["view"] = "@图片2"
    group["promptSpec"]["shots"][0]["positionReference"] = "@图片2"
    assert "未绑定带景位置" in sd.validation_report(plan)[0]["reason"]


def test_offscreen_dialogue_has_explicit_mouth_direction(plan):
    group = plan["groups"][0]
    spec = sd.Prompt.model_validate(group["promptSpec"])
    line = spec.shots[0].dialogue[0]
    line.speaker = "乙"
    with pytest.raises(ValueError, match="画外音"):
        sd.validate_timing(spec)
    line.voiceOver = True
    sd.validate_timing(spec)
    _, bodies, _ = sd.render(spec, sd.Uploads(inputs=group["inputs"]))
    assert "乙（画外音" in bodies[0] and "画内所有人闭口" in bodies[0]


def test_scene_sync_records_failures_without_replacing_bindings(tmp_path, monkeypatch):
    from tools import seedance_audit, shot_pack
    binding = tmp_path / "_internal/scene_reviews/s1/shot_inputs.json"
    binding.parent.mkdir(parents=True)
    binding.write_bytes(b"{}")
    report = dict(totals=dict(scenes=1, shots=1, passedScenes=0, passedShots=0),
                  scenes=dict(s1=dict(passed=False, checks=[dict(reason="缺少原件")])))
    monkeypatch.setattr(seedance_audit, "audit_episode", lambda _: report)
    result = tmp_path / "_internal/seedance_audit.json"
    assert shot_pack.scene_input_packs(tmp_path, False) == 1
    assert not result.exists()
    assert shot_pack.scene_input_packs(tmp_path, True) == 1
    assert json.loads(result.read_bytes()) == report
    assert binding.read_bytes() == b"{}"


def test_export_and_render(plan):
    sd.validate_plan(plan)
    for name in sd.SCHEMAS:
        assert json.loads((sd.DIRECTORY / f"seedance-{name}.schema.json").read_bytes()) == sd.schema(name)
    with pytest.raises(ValueError, match="v1"):
        sd.validate_plan({"groups": []})


@pytest.mark.parametrize("mutate", [
    lambda g: g["inputs"].pop(1),
    lambda g: g["inputs"].pop(2),
    lambda g: g["inputs"].pop(3),
    lambda g: g["inputs"][3].update(slot="views"),
    lambda g: g["inputs"][3].pop("assetVersion"),
    lambda g: g["inputs"].pop(),
    lambda g: g["inputs"][3].update(character="乙"),
    lambda g: g["inputs"][3]["emotions"].reverse(),
    lambda g: g["inputs"][1].update(referenceUse="preview-only"),
    lambda g: g["inputs"][0].update(tag="@图片7"),
    lambda g: g["inputs"][0].update(sha256="2"*64),
    lambda g: g["inputs"][2].update(path="../upload/blocking.png"),
    lambda g: g["promptSpec"].update(extra=True),
    lambda g: g["promptSpec"]["shots"][0].pop("light"),
    lambda g: g["promptSpec"]["shots"][0]["beats"][0].update(startMs=10),
    lambda g: g["promptSpec"]["shots"][0]["dialogue"][0].update(endMs=4001),
    lambda g: g["shots"][0].update(text="改写"),
    lambda g: g.update(seconds=5),
])
def test_reject_invalid_group(plan, mutate):
    mutate(plan["groups"][0])
    with pytest.raises(ValueError, match="G1"):
        sd.validate_plan(plan)


@pytest.fixture
def compiled_plan(plan):
    import hashlib
    group = plan['groups'][0]
    row = group['shots'][0]
    plan.update(model='Seedance 2.5',cutSha256='a'*64,visualUsage={})
    row.update(item=1,characterPackages={'甲':'c1_base'},overhead={'referenceUse':'preview-only'})
    row['staging'].update(camera='ST1',view='机位表',contacts={'甲':'地面'})
    row['part'] = 'ep1'
    refs = group['inputs']
    group.update(title='第一镜',promptPath='g1/prompt.txt',space={'place':'庭院'})
    prefix,bodies,suffix=sd.render(sd.Prompt.model_validate(group['promptSpec']),sd.Uploads(inputs=refs))
    row['text']=bodies[0]
    group.update(prefix=prefix,suffix=suffix,
                 promptSha256=hashlib.sha256('\n'.join([prefix,*bodies,suffix]).encode()).hexdigest())
    sd.require_compiled(plan)
    return plan


def test_storyboard_binds_continuous_shot_and_action_frames(compiled_plan):
    plan = compiled_plan
    group = plan["groups"][0]
    group["id"] = group["promptSpec"]["id"]
    group["shots"][0]["part"] = "ep1"
    frame = dict(title="抬头", image="frame.jpg", sha256="b"*64, startFrame=0,
                 endFrame=96, referenceUse="preview-only")
    plan["visualUsage"]["frame.jpg"] = dict(sha256="b"*64, referenceUse="preview-only")
    item = dict(chapter="s1", shot="st1", key="s1_st1", title="第一镜", detail="抬头",
                image="frame.jpg", subtitle="请进。", t=0, end=4, frames=[frame], referenceUse="preview-only")
    doc = dict(storyboardSchema="seedance-storyboard/v1", version=3, title="门外", part="ep1",
               lang="zh", tagline="门外", chapters=[{"id":"s1","title":"门外","t":0}], video="cut.mp4", sha256="a"*64,
               editVersion="a", duration=4, fps=24, referenceUse="preview-only", items=[item], seedance=plan)
    sd.require_storyboard(doc)
    for change in (dict(startFrame=1), dict(endFrame=95), dict(sha256="c"*64), dict(referenceUse="generation-reference")):
        with pytest.raises(ValueError):
            sd.require_storyboard(dict(doc, items=[dict(item, frames=[dict(frame, **change)])]))
    with pytest.raises(ValueError):
        sd.require_storyboard(dict(doc, seedance=dict(plan, groups=[group, group])))


def test_compiled_contract_cannot_downgrade_to_draft(compiled_plan):
    from copy import deepcopy
    plan = compiled_plan
    for change in [lambda g:g['shots'][0].update(characterPackages={}),
                   lambda g:g['shots'][0].update(item=2),
                   lambda g:g['inputs'][0].pop('assetVersion'),
                   lambda g:g.update(promptSha256='0'*64),
                   lambda g:g.update(seconds=0),
                   lambda g:g.update(inputs=[])]:
        broken = deepcopy(plan)
        change(broken['groups'][0])
        with pytest.raises(ValueError):
            sd.require_compiled(broken)


def test_one_shot_per_group_in_both_contracts(compiled_plan):
    from copy import deepcopy
    group = compiled_plan["groups"][0]
    for contract, value in [(sd.Prompt, group["promptSpec"]), (sd.BoundGroup, group)]:
        schema = contract.model_json_schema()
        item = schema["$defs"][contract.__name__] if "$ref" in schema else schema
        assert item["properties"]["shots"]["maxItems"] == 1
        broken = deepcopy(value)
        broken["shots"].append(deepcopy(broken["shots"][0]))
        with pytest.raises(ValueError):
            contract.model_validate(broken)


def test_compiled_group_cannot_borrow_another_shots_reference(compiled_plan):
    group = compiled_plan["groups"][0]
    row = group["shots"][0]
    row["inputViews"]["camera"] = "e" * 64
    with pytest.raises(ValueError, match="空间图与镜头不符"):
        sd.require_compiled(compiled_plan)


def test_trial_stays_on_its_original_shot(compiled_plan):
    from copy import deepcopy
    group = compiled_plan["groups"][0]
    trial = deepcopy(group)
    trial["id"] = "trial1"
    group["alternatives"] = [trial]
    sd.require_compiled(compiled_plan)
    trial["shots"][0]["part"] = "ep2"
    with pytest.raises(ValueError, match="试拍须与原镜"):
        sd.require_compiled(compiled_plan)


def test_unbound_scene_keeps_candidates_out_of_uploads(tmp_path,monkeypatch):
    from types import SimpleNamespace
    from tools import seedance_audit as audit
    doc=SimpleNamespace(scenes={'s1':SimpleNamespace(title='门外')})
    def preview(*args,**kwargs):
        return dict(shots=[dict(shot='ST1',packages={'甲':'missing'},inputs=[{'tag':'候选'}],missing=['缺整卡'])])
    monkeypatch.setattr(audit.scene_assets,'review_plan',preview)
    reg = SimpleNamespace(packages=[], environments={})
    result=audit.audit_scene(tmp_path,tmp_path,'s1',doc,reg)
    assert "环境包与镜头一致性" in {item["label"] for item in result["validation"]}
    assert all(c['status']=='failed' for c in result['validation'])
    row=result['shots'][0]
    assert row['candidates'] and not row['inputs'] and row['prompt'] is None
    assert row['validation'][3]['reason']=='缺整卡'
