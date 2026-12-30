"""余杭客栈页面专项核验。直接操作 8766 的已登记版本，禁止用测试数据或替换路由。"""
from argparse import ArgumentParser
from collections import Counter
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit, urljoin
import json
import os
import re
import subprocess
import sys
import time
import traceback

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
DRAMA = HERE.parents[3]
ROOT = DRAMA.parents[1]
REG = DRAMA / "_internal"
ORIGIN = "http://127.0.0.1:8766"
PREFIX = ORIGIN + "/drama?drama=ai_videos%2Fxianjian_retake&deck="
HOME = PREFIX + "library&kind=background"
SITE = HOME + "&space=yuhang"
STATES = ("yuhang", "yuhang_after")
ANGLES = ("正向", "反向", "侧向", "广角空间总览", "俯视布局")
POSES = ("front", "reverse", "side", "wide", "plan")
BLENDER = Path("C:/Program Files/Blender Foundation/Blender 5.2/blender.exe")


def read(path):
    return json.loads(path.read_bytes())


def write(path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    tmp.replace(path)


def digest(path):
    import hashlib
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def check(test, why):
    if not test:
        raise ValueError(why)


def query(url):
    return dict(parse_qsl(urlsplit(url).query))


def resolved(ref, table):
    item = table[ref["id"]]
    check(all(item[k] == ref[k] for k in ("id", "version", "sha256")), f"登记版本不一致 {ref}")
    return {k: item[k] for k in ("id", "version", "path", "sha256")}


def snapshot(expected):
    reg = read(REG / "asset_registry.json")
    spaces = read(REG / "environment_spaces.json")["nodes"]
    surveys = read(REG / "environment_surveys.json")
    index = {a["id"]: a for a in reg["assets"]}
    rows = {}
    buildings = {}
    for key in STATES:
        build = reg["buildings"][key]
        entry = {**build, **{k: resolved(build[k], index) for k in ("blender", "layout")}}
        check(build["site"] == "yuhang" and build["blender"] == spaces["yuhang"]["states"][key]["project"], key + " 状态不一致")
        for kind in ("blender", "layout"):
            item = entry[kind]
            path = ROOT / item["path"]
            check(path.resolve().parent == HERE.parent / expected, f"当前登记为 {item['path']}，期望 {expected}。拒绝混用证据。")
            check(digest(path) == item["sha256"], "原件变动 " + item["path"])
        entry["modules"] = [resolved(s,index) for s in index[build["blender"]["id"]]["sources"]
                            if index[s["id"]]["path"].endswith(".blend") and "module" in index[s["id"]]["path"]]
        for module in entry["modules"]:
            check(digest(ROOT/module["path"]) == module["sha256"], "打包模块原件已变化 "+module["path"])
        buildings[key] = entry
        for card, camera in build["cameras"].items():
            env = reg["environments"][card]
            state = env if key == "yuhang" else env["variants"][key]
            check(state["instance"] == key and all(state[k] == build[k] for k in ("blender", "layout")), f"机位实例不一致 {key}/{card}")
            area, = [k for k, v in spaces.items() if v.get("site") == "yuhang" and v.get("area") == env["area"]]
            path = []
            while area:
                path.insert(0, area)
                area = spaces[area]["parent"]
            full = key + "/" + card
            rows[full] = dict(title=env["title"], path=path, area=path[-1], camera=camera,
                names=[spaces[k]["title"] for k in path], status=state["status"],
                url=PREFIX + env["deck"] + "&id=" + card + "&instance=" + key,
                views={k: resolved(state["views"][k], index) for k in ANGLES}, survey=surveys.get(full))
    check(len(rows) == 13 and len(buildings["yuhang"]["cameras"]) == 11, "当前覆盖面已变化，需重新核对房间清单")
    return dict(instances=buildings, rooms=rows)


class Audit:
    def __init__(self, out, version, data):
        self.out, self.version, self.data = out, version, data
        self.log = out / "events.jsonl"
        self.responses = {}
        self.network = []
        self.start = time.monotonic()

    def event(self, action, **data):
        item = dict(time=now(), elapsed=round(time.monotonic()-self.start, 2), action=action, **data)
        with self.log.open("a", encoding="utf8") as f:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(item["time"], action, str(data)[:175], flush=True)

    def observe(self, response):
        path = urlsplit(response.url).path
        if path == "/api/environment-home" or path == "/api/media":
            self.responses[response.url] = response
        if path in ("/api/environment-home","/api/asset-library","/api/environment-tree","/api/environment-file"):
            self.event("http", path=path, status=response.status)
        if response.status >= 400:
            self.network.append([response.status, response.url[:240]])
            self.event("http-error", status=response.status, url=response.url[:240])

    def begin(self, page):
        self.page = page
        self.nav = page.locator("nav.sidebar")
        page.set_default_timeout(180000)
        page.set_default_navigation_timeout(900000)
        page.on("response", self.observe)
        page.on("pageerror", lambda e: self.network.append(["pageerror",str(e)[:300]]))
        page.on("download", lambda d: self.event("download", filename=d.suggested_filename))
        self.main = page.locator("main")
        self.library = page.locator("main .place-library")

    def tree(self, path):
        return self.nav.locator('[data-path="' + path + '"]')

    def expand(self, row):
        row.wait_for(timeout=900000)
        if row.get_attribute("aria-expanded") == "false":
            row.locator("button.tree-disclosure").click()

    def selected(self, path):
        self.nav.locator('[aria-selected="true"][data-path="' + path + '"]').wait_for(timeout=900000)
        active = self.nav.locator('[role="treeitem"][aria-selected="true"]').count()
        check(active == 1 and self.page.locator("nav.sidebar").count() == 1, f"当前选中项 {active} 或左栏数不唯一")
        check(self.nav.locator("[data-nav-root]").evaluate_all("es=>es.map(e=>e.dataset.navRoot)") ==
              ["Eval Suite","审查单","工作流","AI Videos","_transient"], "一级分支顺序错误")

    def library_ready(self, url):
        self.page.wait_for_url(url)
        self.page.locator("main .place-library, main [role=alert], main button:has-text('重试')").first.wait_for(timeout=900000)
        check(self.library.count() == 1, "未进入环境库 " + self.main.inner_text()[:310])

    def open_library(self):
        self.page.goto(ORIGIN, wait_until="domcontentloaded")
        self.expand(self.tree("ai_videos"))
        drama = "ai_videos/xianjian_retake"
        self.expand(self.tree(drama))
        assets = self.nav.locator('[data-path^="' + drama + '/"]').filter(has_text=re.compile("1_资产库")).first
        self.expand(assets)
        background = self.nav.locator('[data-path^="' + drama + '/"][data-path$="/background"]').first
        background.wait_for(timeout=900000)
        self.bg = background.get_attribute("data-path")
        self.route = "AI Videos > 仙剑奇侠传 > 1_资产库 > " + background.locator(".tree-label").inner_text()
        self.event("navigation", route=self.route, path=self.bg)
        background.locator(".tree-label").click()
        self.library_ready(HOME)
        self.selected(self.bg)
        self.event("opened", url=self.page.url)
        self.page.reload(wait_until="domcontentloaded")
        self.library_ready(HOME)
        self.selected(self.bg)
        self.event("reloaded", url=self.page.url)
        self.site_path = self.bg + "/world/town/yuhang"
        self.click_tree(self.site_path, SITE)
        check(self.library.locator("h1").inner_text() == "余杭客栈" and self.library.locator(".place-grid section").count()==2, "地点或实例数量异常")
        check(not self.main.locator("a[download]").count(),"地点层重复下载")
        self.event("site", states=self.library.locator(".place-progress").all_inner_texts())
        covers=[]
        for cover in self.library.locator(".place-grid section a").all():
            key=query(cover.get_attribute("href"))["instance"]
            allowed={a["sha256"] for name,row in self.data["rooms"].items() if name.startswith(key+"/")
                     for a in row["views"].values()}
            img=self.image_meta(cover.locator("img"))
            check(img["sha256"] in allowed, "实例封面不属于当前图组")
            covers.append(dict(instance=key,image=img))
        self.capture("site")
        write(self.out/"navigation.json", dict(route=self.route, url=HOME, root=self.bg, site=SITE, reload=True,covers=covers))

    def click_tree(self, target, url, camera=False):
        parts = target[len(self.bg):].strip("/").split("/")
        current = self.bg
        for part in parts:
            if current.rsplit("/",1)[-1] not in ("instance","camera"):
                self.expand(self.tree(current))
            current += "/" + part
        self.tree(target).locator(".tree-label").click(timeout=900000)
        if camera:
            self.page.wait_for_url(url)
        else:
            self.library_ready(url)
        self.selected(target)
        self.event("sidebar", path=target, url=url)

    def capture(self, name):
        self.page.screenshot(path=self.out/(name + ".jpg"),type="jpeg",quality=86,timeout=900000)

    def instance(self, key):
        entry = self.data["instances"][key]
        folder = self.out / key
        folder.mkdir(exist_ok=True)
        self.click_tree(self.site_path + "/instance/" + key, SITE + "&instance=" + key)
        header = self.library.locator(".place-instance")
        check(header.locator("header code").inner_text() == key + " · v" + entry["blender"]["version"], "主页版本不匹配")
        check(header.locator("header h2").inner_text() == entry["state"], "实例冲突")
        check(self.main.locator("a[download]").count() == 2, "工程和布局下载入口异常")
        header.locator(":scope > details summary").click()
        check(entry["blender"]["sha256"] in header.inner_text() and entry["blender"]["path"] in header.inner_text(),"展示路径或摘要有误")
        header.scroll_into_view_if_needed()
        self.capture(key)
        meta = dict(instance=key, url=self.page.url, scene=entry["scene"], files={},
                    progress=self.library.locator(":scope > .place-progress").inner_text(), floors=[])
        for kind, ext in (("blender",".blend"),("layout",".json")):
            ref = entry[kind]
            link = header.locator('a[download="' + key + ext + '"]')
            url = urljoin(ORIGIN, link.get_attribute("href"))
            check(urlsplit(url).path == "/api/environment-file" and query(url)==dict(
                drama=DRAMA.name,instance=key,path=ref["path"],v=ref["sha256"]), "下载接口与实例指纹不符")
            with self.page.expect_download(timeout=900000) as download:
                link.click()
            obj = download.value
            check(obj.url == url and not obj.failure(), f"{key} 文件下载失败")
            target = folder/(key+ext)
            obj.save_as(target)
            got = digest(target)
            check(got == ref["sha256"], "下载文件与原件不符")
            meta["files"][kind] = dict(**ref, size=target.stat().st_size, downloaded=got, url=url, name=obj.suggested_filename)
            self.event("download-hash", instance=key, kind=kind, sha=got)
        meta["download"] = key+".blend"
        write(folder/"download.json", meta)
        floor = self.library.locator(".inn-views")
        if floor.count():
            for button in floor.locator('[role="group"] button').all():
                button.click()
                level = button.inner_text()
                floor.locator(".inn-base").click()
                dialog = floor.locator("dialog[open]")
                image = dialog.locator("img")
                image.wait_for()
                shot = self.image_meta(image)
                self.capture(key+"_"+level)
                self.page.keyboard.press("Escape")
                dialog.wait_for(state="hidden")
                meta["floors"].append(dict(level=level, image=shot))
        write(folder/"download.json", meta)

    def image_meta(self, image, ref=None):
        actual = image.evaluate("""async el=>{
            await el.decode();
            const r=el.getBoundingClientRect();
            return {src:el.currentSrc, alt:el.alt, width:el.naturalWidth, height:el.naturalHeight,
                    displayed:[Math.round(r.width),Math.round(r.height)]}
        }""",timeout=900000)
        src = actual["src"]
        args = query(src)
        check(src.startswith(ORIGIN+"/api/media?") and "v" in args and "path" in args, "未使用已登记媒体路径")
        if ref:
            check(ref["path"] == args["path"] and ref["sha256"] == args["v"], "缩略图或大窗错版 " + actual["alt"])
        check(min(actual["width"],actual["height"],*actual["displayed"])>0, "大图尺寸无效")
        response = self.responses.get(src)
        try:
            check(response and response.ok,"未取得图片响应")
            actual["sha256"] = sha256(response.body()).hexdigest()
            actual["source"] = "browser-response"
        except Exception:
            check(Path(args["path"]).suffix.lower() in (".webp",".jpeg",".jpg",".png"), "不支持的原件类型")
            actual["sha256"] = image.evaluate("""async el=>{
                const r=await fetch(el.currentSrc,{cache:'force-cache'});
                if (!r.ok) throw Error('Failed reading full image');
                return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', await r.arrayBuffer())),
                    b=>b.toString(16).padStart(2,'0')).join('')
            }""",timeout=900000)
            actual["source"] = "browser-fetch"
        check(actual["sha256"] == args["v"], "媒体字节与摘要不一致 " + actual["alt"])
        return actual

    def enlarged(self, row, target, label, ref, section):
        pic = target.locator("img")
        check(target.is_enabled() and pic.count()==1, "缺少预览 " + label)
        thumb = pic.get_attribute("src")
        target.click(timeout=900000)
        modal = self.main.locator("dialog.er-zoom[open]")
        try:
            image = modal.locator("img")
            image.wait_for()
            actual = self.image_meta(image,ref)
            check(actual["src"] == urljoin(ORIGIN,thumb) and actual["alt"] == label, "预览选错图 " + label)
            item = {"label":label,"kind":section,"opened":True,**actual}
            if section=="view":
                check(actual["width"]>=1280 and actual["height"]>=720, "原图未达 1280×720")
                check(min(actual["displayed"])>=350, "大窗显示过小")
                item.update(id=ref["id"],version=ref["version"])
            row["previews"].append(item)
            if section=="view" and label=="正向":
                self.capture(row["key"].replace("/","_")+"_preview")
            elif section=="test" and not row.get("test_sample"):
                self.capture(row["key"].replace("/","_")+"_test")
                row["test_sample"]=label
            elif section=="survey" and not row.get("survey_sample"):
                self.capture(row["key"].replace("/","_")+"_survey")
                row["survey_sample"]=label
        finally:
            if modal.count():
                self.page.keyboard.press("Escape")
                modal.wait_for(state="hidden")

    def camera(self, full, row):
        key, card = full.split("/")
        expected = self.data["rooms"][full]
        build = self.data["instances"][key]
        path = self.site_path + "/instance/" + key + "/" + "/".join(expected["path"][3:])
        self.click_tree(path,HOME + "&space=" + expected["area"] + "&instance=" + key)
        check(self.library.locator("h1").inner_text() == expected["names"][-1], "房间标题不符")
        check(self.main.locator("a[download]").count() == 0,"房间重复下载")
        row["roomUrl"] = self.page.url
        row["roomProgress"] = self.library.locator(":scope > .place-progress").inner_text()
        check("高清图 5/5" in row["roomProgress"], "房间完成状态不符")
        anchor = self.library.locator('.place-grid a[href*="&id=' + card + '&instance=' + key + '"]')
        check(anchor.count()==1 and urljoin(ORIGIN,anchor.get_attribute("href"))==expected["url"], "房间卡片指向错误")
        row["roomLabel"]=anchor.inner_text()
        self.responses = {url:r for url,r in self.responses.items() if "/api/environment-home?" not in url}
        self.click_tree(path + "/camera/" + card,expected["url"],camera=True)
        ui = self.main.locator('section[aria-label="环境实例"]')
        self.main.locator('section[aria-label="环境实例"] .er-tile, .pc-page [role=alert]').first.wait_for(timeout=900000)
        if ui.count()!=1:
            raise ValueError("机位接口出错 " + self.main.locator('.pc-page [role=alert]').first.inner_text()[:165])
        resp = [r for url,r in self.responses.items() if "/api/environment-home?" in url and query(url).get("card")==card][-1]
        payload = resp.json()
        check(payload.get("assetOnly") is True and not self.main.locator(".pc-shots,video,a[download]").count(),"机位非独立资产页或重复下载")
        project = payload["projects"][key]
        check(project["level"]=="yuhang" and project["space"]==expected["area"] and
              project["camera"]==expected["camera"] and project["sceneName"]==build["scene"] and
              project["state"]==build["state"] and project["status"]==expected["status"],"空间、机位、状态归属有误")
        check(expected["title"] in self.main.locator(".pc-page").inner_text() and
              project["state"] in ui.locator("header").first.inner_text(),"机位标题或状态有误")
        for kind in ("blender","layout"):
            delivered = project[kind]
            check(delivered["fileState"]=="ready" and all(delivered[k]==build[kind][k] for k in ("path","sha256","id")),kind+" 引用失效")
        check(set(project["views"])==set(ANGLES) and ui.locator(".er-tile").count()==5, "五视图缺失")
        proof = project.get("fieldReview") or {}
        row.update(url=self.page.url, camera=project["camera"], space=project["space"], scene=project["sceneName"],
                   blender=build["blender"], layout=build["layout"], status=project["status"], missing=project["missing"],
                   fieldReview=dict(passed=proof.get("passed"),reason=proof.get("reason")),
                   checklist=ui.locator(".asset-check").inner_text())
        check(ui.locator('.asset-check li[data-ok=true]').count()==7 and "原件 7/7" in row["checklist"],"七项原件缺失")
        check(("验收通过" in row["checklist"]) == (project["status"]=="current" and not project["missing"]), "签核状态误报")
        check(ui.locator("tbody tr").count()==len(project["coords"])>0, "锚点坐标显示不完整")
        ui.locator(".asset-check").scroll_into_view_if_needed()
        self.capture(full.replace("/","_")+"_home")
        for name,ref in expected["views"].items():
            try:
                delivered=project["views"][name]
                check(delivered["fileState"]=="ready" and all(delivered[k]==ref[k] for k in ("path","sha256","id")),"媒体引用有误")
                tile = ui.locator(".er-tile").filter(has=self.page.get_by_alt_text(name,exact=True))
                self.enlarged(row,tile,name,ref,"view")
            except Exception as error:
                row["errors"].append(name+" "+str(error)[:310])
        survey = expected["survey"]
        supplied = (project.get("survey") or {}).get("files",{})
        refs = {r["label"]:r for r in (survey or {}).get("files",[])}
        row["surveyBinding"] = (survey or {}).get("hash")
        if not survey or survey.get("hash")!=build["blender"]["sha256"] or set(supplied)!=set(refs):
            row["errors"].append("勘景和测试素材未绑定当前版本或未完整展示")
        field = {"模型 · "+k:v for k,v in proof.get("files",{}).items()} if proof.get("passed") else {}
        seen = set()
        for tile in ui.locator(".er-views button.er-proof").all():
            try:
                check(tile.locator("img").count()==1 and tile.is_enabled(),"素材失效 "+tile.inner_text())
                label = tile.locator("img").get_attribute("alt")
                if label == "本版广角":
                    self.enlarged(row,tile,"广角空间总览",expected["views"]["广角空间总览"],"wide_again")
                elif label in refs or label in field:
                    test=label.startswith(("院落实测","暗口实测","柜体实测","模型 · "))
                    self.enlarged(row,tile,label,refs.get(label) or field.get(label),"test" if test else "survey")
                    seen.add(label)
                else:
                    row["errors"].append("未登记预览 "+label)
            except Exception as error:
                row["errors"].append(str(error)[:310])
        dangling = (set(refs)|set(field))-seen
        if dangling:
            row["errors"].append("未打开素材 " + str(sorted(dangling)))
        if proof.get("passed"):
            for button in ui.locator('.er-compare [role="group"][aria-label="对照视角"] button').all():
                name = button.inner_text().strip()
                button.click()
                pair = ui.locator(".er-pair img")
                check(pair.count()==2, "对照缺图")
                for n, ref in enumerate((expected["views"][name],field["模型 · "+name])):
                    self.image_meta(pair.nth(n),ref)
            for button in ui.locator(".er-sections button").all():
                button.click()
                dialog = ui.locator("dialog[open]")
                self.image_meta(dialog.locator("img"))
                self.page.keyboard.press("Escape")
                dialog.wait_for(state="hidden")
        link = ui.locator("a.er-instance")
        jump = SITE+"&instance="+key+"&camera="+card
        check(urljoin(ORIGIN,link.get_attribute("href"))==jump,"实例跳转路径不符")
        link.click()
        self.library_ready(jump)
        command=self.library.locator(".place-command")
        command.locator("select").wait_for(timeout=900000)
        row["command"] = command.locator("code").text_content()
        row["jump"] = self.page.url
        check(row["command"].endswith(f"'{key}' '{card}' front") and
              self.main.locator('a[download$=".blend"]').count()==1,"实例工程未定位相应机位")

    def report_error(self, label):
        err=traceback.format_exc()
        self.event("failure",label=label,error=err[-1150:])
        (self.out / (label + "_" + str(time.time_ns()) + ".log")).write_text(err, encoding="utf8")
        try:
            self.capture("error_"+label+"_"+str(time.time_ns()))
        except Exception:
            pass
        return err[-700:]

    def run(self):
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel="chrome",headless=True,
                args=["--disable-background-networking","--renderer-process-limit=2"],timeout=900000)
            page=browser.new_page(viewport={"width":1512,"height":978},accept_downloads=True)
            self.begin(page)
            try:
                self.open_library()
                for key in STATES:
                    if not (self.out/key/"download.json").exists():
                        try:
                            self.instance(key)
                        except Exception:
                            self.report_error("download_"+key)
                if all((self.out/key/"download.json").exists() for key in STATES):
                    try:
                        self.open_blender()
                    except Exception:
                        self.report_error("offline")
                for full in self.data["rooms"]:
                    record=self.out/(full.replace("/","_")+".json")
                    if record.exists() and read(record).get("complete"):
                        continue
                    if record.exists():
                        write(record.with_name(record.stem+"_"+str(time.time_ns())+".json"),read(record))
                    row={"key":full,"previews":[],"errors":[]}
                    try:
                        self.camera(full,row)
                    except Exception:
                        row["errors"].append(self.report_error(full.replace("/","_")))
                    row["complete"]=not row["errors"]
                    write(record,row)
                    self.event("room",key=full,complete=row["complete"],counts=dict(Counter(p["kind"] for p in row["previews"])),errors=row["errors"][:1])
            except Exception:
                self.report_error("entry")
            finally:
                write(self.out/"network.json",self.network)
                browser.close()

    def open_blender(self):
        jobs=[]
        for key, b in self.data["instances"].items():
            folder=self.out/key
            dl=read(folder/"download.json")
            path=folder/dl["download"]
            check(digest(path)==b["blender"]["sha256"] and digest(folder/(key+".json"))==b["layout"]["sha256"], "下载文件已改变")
            if (folder/"blender.json").exists() and not read(folder/"blender.json").get("errors"):
                continue
            target=folder/"offline"
            target.mkdir(exist_ok=True)
            current=target/path.name
            if not current.exists():
                os.link(path,current)
            check(list(target.iterdir())==[current] and digest(current)==b["blender"]["sha256"], "离线测试目录不纯净")
            job=folder/"open.json"
            write(job,dict(download="offline/"+path.name,scene=b["scene"],cameras=b["cameras"],
                sha256=b["blender"]["sha256"],modules=b["modules"],layout=read(folder/(key+".json"))))
            jobs.append(job)
        if jobs:
            self.event("opening-blender",count=len(jobs))
            with (self.out/("blender_"+str(time.time_ns())+".log")).open("wb") as f:
                p=subprocess.run([str(BLENDER),"-b","--factory-startup","--offline-mode","--disable-autoexec",
                    "-t","2","--python-exit-code","9","-P",str(HERE/"open_download.py"),"--",*map(str,jobs)],
                    stdout=f,stderr=subprocess.STDOUT,timeout=1200,cwd=self.out,
                    creationflags=subprocess.CREATE_NO_WINDOW)
            self.event("blender-done",exit_code=p.returncode)
            for job in jobs:
                report=job.with_name("blender.json")
                self.event("blender-instance",key=job.parent.name,errors=read(report)["errors"][:5] if report.is_file() else ["未生成 Blender 检查结果"])

    def summarize(self):
        report = dict(version=self.version, checked=now(), root=str(self.out), rows={}, instances={},
                      errors=[], counts={}, navigation=(self.out/"navigation.json").exists(),
                      network=read(self.out/"network.json") if (self.out/"network.json").exists() else [])
        try:
            check(self.data==snapshot(self.version),"执行中客栈登记变化")
        except Exception as exc:
            report["errors"].append(str(exc))
        for key,entry in self.data["instances"].items():
            folder=self.out/key
            bl=read(folder/"blender.json") if (folder/"blender.json").exists() else {}
            ready=bool(bl and not bl.get("errors") and bl.get("offline") and bl.get("project_sha256")==entry["blender"]["sha256"])
            report["instances"][key]=dict(project=entry["blender"],layout=entry["layout"],opened=ready,
                errors=bl.get("errors",["未完成下载或工程检查"]))
        counts=Counter()
        unique=set()
        for full in self.data["rooms"]:
            file=self.out/(full.replace("/","_")+".json")
            row=read(file) if file.exists() else {}
            previews=row.get("previews",[])
            by_kind=Counter(p["kind"] for p in previews)
            counts.update(by_kind)
            unique.update(p["sha256"] for p in previews if p["kind"]=="view")
            key=full.split("/")[0]
            errors=row.get("errors",["未检查"])
            ok=bool(row.get("complete") and by_kind["view"]==5 and report["instances"][key]["opened"] and report["navigation"])
            report["rows"][full]=dict(passed=ok,counts=dict(by_kind),fieldReview=row.get("fieldReview"),errors=errors)
        report.update(counts=dict(counts),uniqueViews=len(unique),passedRows=sum(r["passed"] for r in report["rows"].values()))
        report["ok"]=bool(report["passedRows"]==13 and len(unique)==65 and not report["errors"] and not report["network"])
        report["scope"]="仅核对当前登记原件、实际可见素材及工程。未发布的测试素材、创作复审和整体签核不在脚本通过范围。"
        report["fieldReviewPassed"]=sum(bool((row.get("fieldReview") or {}).get("passed")) for row in report["rows"].values())
        report["registeredExtras"]=sum(len([r for r in (row["survey"] or {}).get("files",[])
            if r["label"].startswith(("院落实测","暗口实测","柜体实测"))]) for row in self.data["rooms"].values())
        report["testedExtras"]=counts["test"]
        write(self.out/"summary.json",report)
        self.event("summary",ok=report["ok"],passed=report["passedRows"],counts=report["counts"],unique=report["uniqueViews"])
        return report["ok"]


def main():
    parser=ArgumentParser()
    parser.add_argument("--expect",required=True,help="实际登记对应的工程目录，例如 m9 或 m40")
    parser.add_argument("--run",help="独立目录名称，同名同指纹仅补跑未完成项")
    opts=parser.parse_args()
    check(re.fullmatch("m[0-9]+",opts.expect), "要求明确登记目录")
    tag=opts.run or (opts.expect+"_"+datetime.now().strftime("%Y%m%d_%H%M%S"))
    check(re.fullmatch("[A-Za-z0-9_-]+",tag),"目录名称无效")
    source=snapshot(opts.expect)
    folder=HERE/tag
    folder.mkdir(exist_ok=True)
    frozen=folder/"registered.json"
    if frozen.exists():
        check(source==read(frozen),"指纹已变化，请另起运行目录")
        for name in ("summary","network","navigation"):
            previous=folder/(name+".json")
            if previous.exists():
                write(folder/(name+"_"+str(time.time_ns())+".json"),read(previous))
    else:
        write(frozen,source)
    worker=Audit(folder,opts.expect,source)
    worker.event("start",version=opts.expect,folder=str(folder),script=digest(Path(__file__)),blender_script=digest(HERE/"open_download.py"))
    worker.run()
    return 0 if worker.summarize() else 1


if __name__ == "__main__":
    sys.exit(main())
