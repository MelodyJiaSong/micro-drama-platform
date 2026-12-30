"""同源人工送审页。浏览、准备和刷新均无生成副作用。"""
import hmac
from functools import lru_cache
import json
import re
import secrets
import subprocess
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import parse_qs

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from tools import video_review as review
from tools import scene_review, video_chat
from apps.api.scene_review_page import COPY_KEY, episode_body, scene_body
from tools.media_client import MediaClient
from tools.production_checklist import ProductionChecklist
from tools.service_request import RequestLog
from apps.api.video_review_page import page, index_page, review_page
from apps.api.routes._helpers import file_security_headers

router = APIRouter()


@lru_cache(maxsize=16384)
def _matches(path, size, mtime, ctime, expected):
    # UI only. The production gate always verifies bytes from disk.
    from tools.asset_registry import digest
    return digest(path) == expected


def _file_state(item, *, bounds=None):
    try:
        if bounds is None:
            root = review.ROOT.resolve()
            base = root.joinpath(*item.path.split("/")[:2]).resolve()
        else:
            root, base = bounds
        path = (root / item.path).resolve()
        if not base.is_relative_to(root) or not path.is_relative_to(base):
            return "invalid"
        stat = path.stat()
        if getattr(item, "photo", None):
            from tools.asset_registry import verify_photo_pixels
            verify_photo_pixels(path, stat, item.sha256, item.photo.width, item.photo.height)
            return "ready"
        return "ready" if _matches(path, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, item.sha256) else "invalid"
    except FileNotFoundError:
        return "missing"
    except (ValueError, OSError):
        return "invalid"


def _asset_roots():
    return {path.parents[1].name: path.parents[1] for path in sorted(
        (review.ROOT / "ai_videos").glob("*/_internal/asset_registry.json"))
        if not path.parents[1].name.startswith("_") and not any(
            p.is_symlink() or getattr(p, "is_junction", lambda: False)()
            for p in (path, path.parent, path.parents[1]))}


def _asset_registry(owner, *, navigation=False):
    from tools.asset_registry import navigation_registry, registry
    if owner is None:
        raise HTTPException(404, "本剧尚未登记资产，缺少 _internal/asset_registry.json")
    try:
        reg = navigation_registry(owner) if navigation else registry(owner)
    except (ValueError, OSError) as exc:
        if isinstance(exc, ValidationError) and exc.title == "Registry" and any(
            error["loc"] == ("schemaVersion",) for error in exc.errors(include_input=False)
        ):
            raise HTTPException(409, "本剧资产登记需更新到 drama-assets/v2") from exc
        raise HTTPException(409, "资产登记未通过校验，请检查 asset_registry.json 与环境空间树") from exc
    if reg.schemaVersion != "drama-assets/v2":
        raise HTTPException(409, "本剧资产登记需更新到 drama-assets/v2")
    return reg


_file_checks = ThreadPoolExecutor(max_workers=4, thread_name_prefix="asset-file")


@router.get('/api/asset-library')
def asset_library(drama: str = '', category: str = '', asset: str = '', subject: str | None = None):
    roots = _asset_roots()
    # Only an unscoped toolbar visit can select a default drama. An explicit ID must match.
    owner = roots.get(drama or next(iter(roots), ''))
    scoped = bool(category or asset)
    reg = _asset_registry(owner, navigation=scoped)
    try:
        items = reg.assets
        shot_index = None
        if scoped:
            from tools.asset_registry import verify_file
            items = [a for a in items if (a.id == asset if asset else a.category == category)]
            if category == "镜头" and not asset and subject is not None:
                # Search labels are not proof of availability. Verify every file shown below.
                shot_index = [dict(subject=a.subject, title=a.title, path=a.path) for a in items]
                selected = subject or (items[0].subject if items else "")
                items = [a for a in items if a.subject == selected]
            for item in items:
                if item.photo:
                    verify_file(review.ROOT, item)
        omit = {"assets"}
        if scoped and not (asset and any(a.category == "背景" for a in items)):
            omit.update(("environments", "buildings"))
        result = reg.model_dump(exclude=omit, exclude_none=True)
        if shot_index is not None:
            result["shotIndex"] = shot_index
        result["categories"] = list(dict.fromkeys(a.category for a in reg.assets))
        bounds = (review.ROOT.resolve(), owner.resolve())
        states = _file_checks.map(lambda a: _file_state(a, bounds=bounds), items)
        result["assets"] = [dict(item.model_dump(exclude_none=True), fileState=state)
                            for item, state in zip(items, states, strict=True)]
        for i, package in enumerate(reg.packages):
            result["packages"][i]["missing"] = (["缺少人物整包"] if package.status == "pending" else package.gaps())
        for key, entry in result.get("environments", {}).items():
            entry["missing"] = reg.environments[key].gaps()
    except (OSError, ValueError) as exc:
        raise HTTPException(409, '资产登记不一致，已暂停展示') from exc
    return dict(**result, dramas=list(roots))


def _navigation_sites(reg):
    """Only labels and registered camera IDs. Never imply verified file availability."""
    sites = {}
    for key, instance in reg.buildings.items():
        site = sites.setdefault(instance.site, dict(id=instance.site, title=instance.title, instances=[]))
        areas = {}
        for card in instance.cameras:
            home = reg.environments[card]
            state = home.select(key)
            area = areas.setdefault(home.area, dict(id=home.area, title=home.areaTitle, cards=[]))
            area["cards"].append(dict(id=card, deck=home.deck, title=state.title))
        site["instances"].append(dict(id=key, title=instance.state, areas=list(areas.values())))
    return list(sites.values())


def _environment_payload(drama, owner, navigation):
    reg = _asset_registry(owner, navigation=navigation)
    categories = {}
    for item in reg.assets:
        subjects = categories.setdefault(item.category, {})
        if item.category != "背景":
            subjects.setdefault(item.subject, {"id": item.subject, "title": item.title, "packages": []})
    for package in reg.packages:
        subject = categories.setdefault("角色", {}).setdefault(
            package.characterId, {"id": package.characterId, "packages": []})
        subject["title"] = package.character
        subject["packages"].append(dict(id=package.id, stage=package.stage,
                                        costume=package.costume, version=package.version))
    return dict(schemaVersion=reg.schemaVersion, drama=reg.drama,
                categories={key: list(items.values()) for key, items in categories.items()},
                navigationOnly=navigation, sites=_navigation_sites(reg) if navigation else project_sites(reg),
                tree=reg._spatial.model_dump(exclude_none=False) if reg._spatial else None)


def environment_tree(drama: str, navigation: bool = False):
    return _environment_payload(drama, _asset_roots().get(drama), navigation)


def _navigation_version(owner):
    from tools.asset_registry import CATALOG, SPACES
    def stamp(path):
        try:
            s = path.stat()
        except FileNotFoundError:
            return None
        return s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns
    return stamp(owner / CATALOG), stamp(owner / SPACES)


@lru_cache(maxsize=8)
def _navigation_json(owner, version):
    # Navigation has only two registry inputs. Never cache media verification,
    # full projects, or an error. Cache immutable wire bytes, not model objects.
    return JSONResponse(_environment_payload(owner.name, owner, True)).body


@router.get('/api/environment-tree')
def get_environment_tree(drama: str, navigation: bool = False):
    if not navigation:
        return environment_tree(drama)
    owner = _asset_roots().get(drama)
    if owner is None:
        raise HTTPException(404, "本剧尚未登记资产，缺少 _internal/asset_registry.json")
    version = _navigation_version(owner)
    body = _navigation_json(owner, version)
    if version != _navigation_version(owner):
        return environment_tree(drama, navigation=True)
    return Response(content=body, media_type="application/json")


@router.get('/api/environment-file')
def environment_file(drama: str, instance: str, path: str, v: str):
    """Serve only the instance's registered .blend and layout. Never open a supplied path."""
    owner = _asset_roots().get(drama)
    reg = _asset_registry(owner)
    site = reg.buildings.get(instance)
    if not site:
        raise HTTPException(404, "找不到环境实例")
    files = {a.id: a for a in reg.assets}
    for ref, suffix, mime in ((site.blender, ".blend", "application/octet-stream"),
                              (site.layout, ".json", "application/json")):
        asset = files[ref.id]
        if path != asset.path or v != ref.sha256:
            continue
        target = (review.ROOT / asset.path).resolve()
        if (not target.is_relative_to(owner.resolve()) or target.suffix.lower() != suffix
                or asset.status == "retired" or _file_state(asset) != "ready"):
            break
        headers = file_security_headers(instance + suffix)
        headers["Cache-Control"] = "private, no-store"
        return FileResponse(target, media_type=mime, headers=headers)
    raise HTTPException(409, "文件与当前实例版本不符，请刷新实例页")


def _camera_commands(reg):
    """Local copy-only PowerShell commands. The server never runs Blender."""
    import os
    import shutil
    from pathlib import Path

    script = review.ROOT / "tools/open_environment.py"
    if os.name != "nt" or not script.is_file():
        return {}
    locations = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Blender Foundation"
    blender = shutil.which("blender.exe") or next(
        (p for p in sorted(locations.glob("Blender 5*/blender.exe"), reverse=True) if p.is_file()), None)
    if not blender:
        return {}

    def quote(value):
        return "'" + str(value).replace("'", "''") + "'"

    result = {}
    for key, site in reg.buildings.items():
        commands = []
        prefix = f"& {quote(blender)} --factory-startup --python {quote(script)} -- {quote(reg.drama)} {quote(key)} "
        for card in site.cameras:
            title = reg.environments[card].title
            commands.append(dict(card=card, pose="closed", label=title, command=prefix+quote(card)+" front"))
            if (reg.drama, key) == ("xianjian_retake", "yuhang") and card in ("bed", "store"):
                angle = "hinge" if card == "bed" else "dark"
                commands.append(dict(card=card, pose="open", label=title+" · 暗板开启",
                                     command=prefix+quote(card)+" "+angle+" open"))
                # Only offer detailed views when the selected file has been checked.
                study = reg.environments[card]._field_review
                if study and study["passed"]:
                    extras = [
                        ("window", "床尾合窗", "window"),
                        ("ajar", "床尾开窗", "window ajar"),
                        ("aisle", "两架通道", "aisle"),
                        ("story", "游戏同向 · 合板", "story"),
                        ("story-open", "游戏同向 · 开板", "story open"),
                        ("cut", "床脚近景 · 合板", "cut"),
                        ("cut-open", "床脚近景 · 开板", "cut open"),
                        ("desk", "书案细节", "desk"),
                    ] if card == "bed" else [
                        ("ground", "柴垛前沿", "ground"),
                        ("steps", "落脚空间", "steps"),
                        ("walk", "门外望入", "walk"),
                    ]
                    for pose, description, args in extras:
                        if description in study["files"]:
                            commands.append(dict(card=card, pose=pose, label=title+" · "+description,
                                                 command=prefix+quote(card)+" "+args))
            if reg.drama == "xianjian_retake" and key in ("yuhang", "yuhang_after"):
                from tools.open_environment import inn_review_angles
                study = reg.environments[card].select(key)._field_review
                if study and study["passed"]:
                    existing = {item["command"] for item in commands}
                    for angle, description in inn_review_angles(card, study["files"]):
                        command = prefix+quote(card)+" "+angle
                        if command not in existing:
                            commands.append(dict(card=card, pose="view-"+angle, label=title+" · "+description,
                                                 command=command))
        result[key] = commands
    return result


def project_sites(reg):
    table = {item.id:item for item in reg.assets}
    root = review.ROOT.resolve()
    bounds = root, (root / "ai_videos" / reg.drama).resolve()
    def file(ref):
        item = table[ref.id]
        return dict(path=item.path,sha256=ref.sha256,version=ref.version,ready=_file_state(item,bounds=bounds)=="ready")
    sites = {}
    launch = _camera_commands(reg)
    for key, instance in reg.buildings.items():
        site = sites.setdefault(instance.site,dict(id=instance.site,title=instance.title,instances=[]))
        project, layout = file(instance.blender), file(instance.layout)
        areas = {}
        for card in instance.cameras:
            home = reg.environments[card]
            state = home.select(key)
            area = areas.setdefault(home.area,dict(id=home.area,title=home.areaTitle,cards=[]))
            views = [file(ref) for ref in state.views.values() if ref]
            valid = [v for v in views if v["ready"]]
            master = file(state.master)
            spatial=getattr(reg,"_spatial",None)
            space=reg._space_ids[(instance.site,home.area)] if spatial else None
            gaps=spatial.gaps(space,key) if spatial else []
            if state._field_review and not state._field_review["passed"]:
                gaps.append(state._field_review["reason"])
            complete = (state.status=="current" and not state.gaps() and not gaps and len(valid)==5
                        and project["ready"] and layout["ready"] and master["ready"])
            area["cards"].append(dict(id=card,deck=home.deck,title=state.title,space=space,spatialGaps=gaps,
                cover=next(iter(valid),master),count=len(valid),accepted=complete,
                fieldReviewed=(state._field_review["passed"] if state._field_review is not None else None),
                invalid=len(valid)!=len(views) or not master["ready"]))
        extra = {}
        if reg.drama == "xianjian_retake" and key in ("yuhang", "yuhang_after"):
            floors = []
            for room in ("hall", "loft"):
                check = reg.environments[room].select(key)._field_review or {}
                if check.get("passed") and check.get("floor"):
                    page = check["floor"]
                    pins = [dict(pin, title=reg.environments[pin["card"]].title)
                            for pin in page["pins"]]
                    floors.append(dict(page, pins=pins))
            if floors:
                extra["floorMaps"] = floors
        site["instances"].append(dict(id=key,title=instance.state,project=project,commands=launch.get(key, []),
            layout=layout,areas=list(areas.values()),**extra))
    return list(sites.values())


@router.get('/api/environment-home')
def environment_home(drama: str, card: str):
    owner = _asset_roots().get(drama)
    reg = _asset_registry(owner)
    if card not in reg.environments:
        raise HTTPException(404, "本剧未登记此机位")
    def episode_history():
        # A standalone set does not even enumerate episodes.
        from tools import scene_assets
        for f in sorted(owner.glob("episodes/*/_internal/scene_assets.json")):
            yield scene_assets.load(f.parents[1])
    return project_home(owner, reg, episode_history(), card)


def project_home(owner, reg, docs, card):
    drama = owner.name
    env = reg.environments.get(card)
    if not env:
        return {}
    table = {asset.id:asset for asset in reg.assets}
    shots = []
    standalone_inn = drama == "xianjian_retake" and env.instance == "yuhang"
    for doc in (() if standalone_inn else docs):
        for key,scene in doc.scenes.items():
            for shot in scene.shots:
                use = shot.environment
                if use and use.home == card:
                    _, binding = scene.unit(shot.id)
                    instance = binding.instance if binding else ""
                    selected = env.select(instance)
                    plate = table.get(use.plate.id)
                    note = use.method
                    if not selected or not plate or _file_state(plate) != "ready":
                        note = "引用失效"
                    elif use.method != "直接" and (not use.source or use.source not in plate.sources):
                        note += " · 来源未绑定"
                    elif use.source and use.source != selected.master and use.source not in selected.views.values():
                        note += " · 来源待对照"
                    shots.append(dict(instance=instance, note=note,
                                      scene=f"{drama}/{doc.episode}/{key}",shot=shot.id,title=shot.title,
                                      label=key.upper().replace("_"," ")+" "+shot.id.upper(),
                                      image=plate.path if note != "引用失效" else ""))
    previews = {}
    projects = {}
    survey_path = owner / "_internal/environment_surveys.json"
    surveys = {}
    if survey_path.is_file():
        try:
            surveys = json.loads(survey_path.read_bytes())
        except (OSError, ValueError):
            surveys = {}
    for state in [env,*env.variants.values()]:
        building=reg.buildings[state.instance]
        def payload(link):
            if link is None:
                return dict(id="",path="",sha256="",fileState="missing")
            item=table[link.id]
            return dict(id=item.id,path=item.path,sha256=item.sha256,fileState=_file_state(item),
                        photo=item.photo.model_dump() if item.photo else None)
        layout=payload(state.layout)
        coords, span = {}, 0
        if layout["fileState"] == "ready":
            try:
                room = json.loads((review.ROOT/layout["path"]).read_bytes())[card]
                span = float(room["views"]["plan"]["span"])
                coords = room["anchors"]
                if standalone_inn and (state._field_review or {}).get("passed"):
                    coords = {**coords, **state._field_review.get("meshCentres", {})}
            except (ValueError, TypeError, KeyError, OSError):
                layout["fileState"] = "invalid"
        spatial=getattr(reg,"_spatial",None)
        space=reg._space_ids[(building.site,env.area)] if spatial else None
        missing=state.release_gaps(table)+(spatial.gaps(space,state.instance) if spatial else [])
        connections = []
        for link in spatial.passages if spatial else []:
            if not link.evidence or space not in (link.start, link.end):
                continue
            other = spatial.nodes[link.end if link.start == space else link.start]
            for dest in building.cameras:
                neighbor = reg.environments[dest]
                if other.site == building.site and other.area == neighbor.area:
                    connections.append(dict(kind=link.kind, deck=neighbor.deck, card=dest, title=neighbor.title))
        projects[state.instance]=dict(space=space,title=building.title,state=building.state,level=building.site,sceneName=building.scene,
            fieldReview=state._field_review,connections=connections,
            coords=coords,span=span,layout=layout,missing=missing,status=state.status,
            camera=building.cameras[card],blender=payload(state.blender),
            views={name:payload(link) for name,link in state.views.items()},
            limitations=state.limitations,anchors=state.anchors,materials=state.materials)
        row = surveys.get(state.instance+"/"+card) if isinstance(surveys, dict) else None
        if isinstance(row, dict) and row.get("hash") == state.blender.sha256:
            from types import SimpleNamespace
            files = {}
            for ref in row.get("files", []):
                if not ref["path"].startswith(f"ai_videos/{drama}/") or ".." in ref["path"].split("/"):
                    continue
                files[ref["label"]] = dict(path=ref["path"],sha256=ref["sha256"],
                    fileState=_file_state(SimpleNamespace(path=ref["path"], sha256=ref["sha256"])))
            projects[state.instance]["survey"] = dict(note=row["note"], files=files)
    return dict(**env.model_dump(exclude_none=True), missing=projects[env.instance]["missing"],
                shots=shots, previews=previews, projects=projects, **({"assetOnly": True} if standalone_inn else {}))


@router.get('/api/seedance-inputs')
def seedance_inputs(scene: str = '', index_only: bool = False):
    from tools import scene_assets
    from tools.seedance_audit import audit_scene, failed

    root = review.ROOT / "ai_videos"
    indexed, labels, errors = {}, {}, {}
    for file in sorted(root.glob(f"*/episodes/*/{scene_assets.FILE}")):
        episode = file.parents[1]
        prefix = f"{episode.parent.parent.name}/{episode.name}/"
        try:
            doc = scene_assets.load(episode)
        except (ValueError, OSError):
            # A broken selection in one episode cannot change the choices for another.
            errors[prefix] = "本集逐场选包表不符合当前标准，须更新后再核对。"
            continue
        for key, record in doc.scenes.items():
            name = prefix + key
            indexed[name] = (episode, key)
            labels[name] = f"{record.part.upper()} · {key.split('_')[-1].upper()} {record.title}"
    choices = list(indexed)
    if index_only:
        return dict(scenes=choices)
    selected = scene or next(iter(choices), "")
    result = dict(scenes=choices, scene=selected, labels=labels, numbering="local-v1")
    if not selected:
        if errors:
            result["error"] = "没有可读的逐场选包表，请检查登记版本。"
        return result
    if selected not in indexed:
        problem = errors.get(selected.rpartition("/")[0] + "/")
        if problem:
            return dict(**result, validation=failed(problem), error=problem)
        raise HTTPException(404, "未登记该场输入")
    try:
        return dict(**result, **audit_scene(review.ROOT, *indexed[selected]))
    except (KeyError, TypeError, ValueError, OSError, IndexError):
        reason = "资产或逐镜输入缺失或版本已变化，请核对本场登记与参考原件。"
        return dict(**result, validation=failed(reason), error=reason)


_key = secrets.token_bytes(32)
_lock = threading.Lock()
_tickets = {}


def _issue(client, job):
    # A capability never appears in a URL, audit row, page, or public response.
    ticket = secrets.token_hex(32)
    with _lock:
        _tickets[ticket] = (time.monotonic() + 30, job)
    try:
        return client.request('POST', '/v1/reviewed-video', json={'ticket': ticket})
    finally:
        with _lock:
            _tickets.pop(ticket, None)


@router.post('/api/video-review/claim', include_in_schema=False)
async def claim(request: Request):
    if request.headers.get('content-length') != '64':
        raise HTTPException(403)
    ticket = (await request.body()).decode('ascii', errors='ignore')
    with _lock:
        grant = _tickets.pop(ticket, None)
    if not grant or grant[0] < time.monotonic():
        raise HTTPException(403)
    return grant[1]


def _submit(plan, row, identifier, previous=None):
    client = MediaClient()
    if client.url != 'http://127.0.0.1:8771':
        raise ValueError('视频只允许本机媒体服务')
    job = {k: plan[k] for k in ('owner', 'model', 'ratio', 'resolution')}
    job.update(request_id=identifier, prompt=row['prompt'], seconds=row['seconds'], refs=[])
    if previous:
        job['resume_upload'] = previous
    for ref in row['inputs']:
        asset = client.upload(ProductionChecklist().path(ref['path']), expected_sha256=ref['sha256'])
        if asset['sha256'] != ref['sha256']:
            raise ValueError('原件变化，停止提交')
        job['refs'].append(dict(kind=ref['kind'], id=asset['id'], sha256=asset['sha256']))
    return _issue(client, job)


def _recoverable(batch):
    record = review.load(batch)
    plan = record['plan']
    folder = review.QUEUE / batch
    for index, row in enumerate(plan['rows']):
        status = json.loads((folder / f'{index}.json').read_bytes())
        identifier = str(uuid.uuid5(uuid.UUID(batch), row['group']))
        if status['request_id'] != identifier:
            raise ValueError('请求编号不匹配')
        if 'stopped' not in status:
            if not status['receipt']['submit_id']:
                raise ValueError('回执缺失')
            continue
        if any((folder/f'{n}.json').exists() for n in range(index+1,len(plan['rows']))):
            raise ValueError('后续组已提交，不能重复发送')
        client = MediaClient()
        if client.url != 'http://127.0.0.1:8771':
            raise ValueError('视频只允许本机媒体服务')
        log = RequestLog(review.ROOT / plan['source'])
        receipt = log.invoke('media_generation_service', 'reviewed_status',
                             dict(batch=batch,request_id=identifier),
                             lambda:client.request('GET', '/v1/reviewed-video/'+identifier))
        if receipt.get('state') != 'upload_failed' or not receipt.get('submit_id'):
            raise ValueError('未确认上传失败，请查原回执')
        return index, receipt['submit_id']
    raise ValueError('无可恢复的上传失败')


def _chat_plan(batch, nonce):
    # Re-read both original turns for a paired retake order before reserving.
    proof = video_chat.accept(batch, nonce)
    recovery = _recoverable(batch) if proof['resume'] else None
    if recovery:
        proof.update(previous_submit_id=recovery[1], index=recovery[0])
    plan = review.reserve(batch, proof['digest'], approval=proof, resume=bool(recovery))
    return plan, recovery


@router.post('/api/video-review/chat/{batch}', include_in_schema=False)
async def confirm_chat(batch: str, request: Request, background: BackgroundTasks):
    # Only local CLI handoffs. Neither conversation text nor generation parameters are accepted.
    if (request.headers.get('content-length') != '64' or request.headers.get('sec-fetch-mode')
            or request.headers.get('origin') != video_chat.BASE):
        raise HTTPException(403, '请从当前聊天会话核对明确的出片指令')
    try:
        nonce = (await request.body()).decode('ascii')
        plan, recovery = await run_in_threadpool(_chat_plan, batch, nonce)
    except FileExistsError:
        raise HTTPException(409, '已确认，请查看原批次回执')
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, subprocess.SubprocessError):
        raise HTTPException(409, '未提交。核对当前会话出片指令、清单及原回执')
    background.add_task(_dispatch, batch, plan, recovery)
    return {'batch': batch, 'groups': len(plan['rows']), 'state': 'reserved'}


def _dispatch(batch, plan, recovery=None):
    folder = review.QUEUE / batch
    source = plan['source']
    log = RequestLog(review.ROOT / source)
    c = ProductionChecklist()
    for index, row in enumerate(plan['rows']):
        if recovery and index < recovery[0]:
            continue
        previous = recovery[1] if recovery and index == recovery[0] else None
        identifier = str(uuid.uuid5(uuid.UUID(batch), row['group']))
        status = dict(request_id=identifier, at=review.now())
        try:
            c.gate(source)
            if c.sha(c.path(source)) != plan['source_hash'] or c.sha(c.owner(source) / review.STATE) != plan['checklist']:
                raise ValueError('资料已变')
            start = recovery[0] if recovery else 0
            review.preflight(c, plan, plan['rows'][index:] if index == start else [row], first=index == start)
            receipt = log.invoke('media_generation_service', 'reviewed_submission',
                                 dict(batch=batch, request_id=identifier, group=row, source=source,
                                      manifest=review.fingerprint(plan), previous_submit_id=previous),
                                 lambda: _submit(plan, row, identifier, previous))
            if not receipt.get('submit_id') or receipt.get('gen_status') in ('fail', 'failed'):
                raise ValueError('缺少成功回执')
            status.update(receipt=receipt)
        except Exception as exc:
            status.update(stopped=type(exc).__name__)
        filename = f'{index}.recovery.json' if previous else f'{index}.json'
        with (folder / filename).open('x', encoding='utf8') as stream:
            json.dump(status, stream)
        if 'stopped' in status:
            break


@router.get('/video-review', include_in_schema=False)
def home():
    return index_page()


@router.get('/video-review/example', include_in_schema=False)
def example():
    try:
        return review_page(review.example_plan())
    except (ValueError, KeyError, OSError):
        return page('历史示例不可用', '<a href="/video-review">返回清单</a>', 404)


def _signature(session, batch, digest, expires):
    return hmac.digest(_key, f'{session}:{batch}:{digest}:{expires}'.encode(), 'sha256').hex()


def _signed_page(batch, request, record, render):
    session = request.cookies.get('review_session') or secrets.token_hex(32)
    digest = review.fingerprint(record)
    expires = int(time.time()) + 1800
    signature = _signature(session, batch, digest, expires)
    response = render(f'{digest}.{expires}.{signature}')
    response.set_cookie('review_session', session, httponly=True, samesite='strict', path='/video-review')
    return response


def _episode(drama: str, episode: str) -> scene_review.Episode:
    try:
        ep = scene_review.Episode(drama, episode)
    except (ValueError, KeyError, OSError):
        raise HTTPException(404)
    if not ep.scenes and not ep.related:
        raise HTTPException(404)
    return ep


@router.get(scene_review.EPISODES + '/{drama}/{episode}', include_in_schema=False)
def episode_detail(drama: str, episode: str, request: Request):
    ep = _episode(drama, episode)
    if not ep.scenes:
        return RedirectResponse(ep.related[0].url, status_code=303)
    title = f"{episode.upper()} · 整集看片复盘"
    pair = ep.current() if ep.pending else None
    if not pair:
        return page(title, episode_body(ep, None, None, None), script=COPY_KEY)
    batch, record = pair
    return _signed_page(batch, request, record,
                        lambda token: page(title, episode_body(ep, batch, record, token), script=COPY_KEY))


@router.get(scene_review.BASE + '/{drama}/{episode}/{scene}', include_in_schema=False)
def scene_detail(drama: str, episode: str, scene: str):
    ep = _episode(drama, episode)
    s = next((s for s in ep.scenes + ep.related if s.key[-1] == scene), None)
    if s is None:
        raise HTTPException(404)
    return page(f"{s.part.upper()} · {scene.upper()}　{s.name} · 看片复盘", scene_body(ep,s), script=COPY_KEY)


@router.get('/video-review/{batch}', include_in_schema=False)
def detail(batch: str, request: Request):
    try:
        record = review.load(batch)
        if not (review.QUEUE / batch / 'clicked.json').exists() and not scene_review.active(batch, record):
            return page('复盘已更新', '<a href="/video-review">查看最新清单</a>', 409)
    except (ValueError, OSError):
        raise HTTPException(404)
    if 'episode' in record:
        url = scene_review.EPISODES + '/' + '/'.join(record['episode']['key'])
        if not (review.QUEUE / batch / 'clicked.json').exists():
            return RedirectResponse(url + '#queue', status_code=303)
    return _signed_page(batch, request, record, lambda token: review_page(record['plan'], batch, token))


@router.post('/video-review/{batch}', include_in_schema=False)
async def confirm(batch: str, request: Request, background: BackgroundTasks):
    required = {'sec-fetch-user': '?1', 'sec-fetch-mode': 'navigate', 'sec-fetch-site': 'same-origin',
                'sec-fetch-dest': 'document', 'content-type': 'application/x-www-form-urlencoded'}
    session = request.cookies.get('review_session', '')
    size = request.headers.get('content-length', '')
    if (not session or not size.isdigit() or int(size) > 256
            or request.headers.get('origin') != 'http://' + request.headers.get('host', '')
            or any(request.headers.get(k) != v for k, v in required.items())):
        raise HTTPException(403, '请在本机清单页亲自点击')
    fields = parse_qs((await request.body()).decode('ascii', errors='ignore'))
    match = re.fullmatch(r'([a-f0-9]{64})\.(\d{10})\.([a-f0-9]{64})', fields.get('confirm', [''])[0])
    if not match or set(fields) != {'confirm'} or len(fields['confirm']) != 1:
        raise HTTPException(403)
    digest, expires, signature = match.groups()
    if int(expires) < time.time() or not hmac.compare_digest(signature, _signature(session, batch, digest, expires)):
        raise HTTPException(403, '页面已过期，请刷新后重审')
    try:
        plan = await run_in_threadpool(review.reserve, batch, digest)
    except FileExistsError:
        return RedirectResponse('/video-review/' + batch, status_code=303)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError):
        return page('未提交', '制作清单或参考资料已失效，请重新核验并送审。', 409)
    background.add_task(_dispatch, batch, plan)
    return RedirectResponse('/video-review/' + batch, status_code=303)
