from __future__ import annotations

import hashlib
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOPIC = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(TOPIC)]
from tools.edu_video import Topic
from case_model import (
    DATA, EVENTS, FACTS, SCD1, SCD2, BITEMPORAL,
    BUSINESS_FIELDS, attributed_hours, scd1_hours,
)

TITLE_ZH = "事件表、SCD1、SCD2与双时态"
TITLE_EN = "Event Tables, SCD and Bitemporal History"
AUDIO_VERSION = "append_case_v2"
ACTIVE_LANGUAGES = ("zh",)
SHOTS_PER_SCENE = 3
LINES_PER_SHOT = 2
SCENES = 8
WORDS = {
    "Lin":("小林","Lin"), "Chen":("小陈","Chen"), "Wang":("小王","Wang"),
    "Sales":("销售","Sales"), "Engineering":("研发","Engineering"), "Finance":("财务","Finance"),
    "Beijing":("北京","Beijing"), "Shanghai":("上海","Shanghai"), "Shenzhen":("深圳","Shenzhen"),
    "Active":("在职","Active"),
}


def tr(zh,en,cls=""):
    return f'<span class="{cls}" data-zh="{html.escape(zh,quote=True)}" data-en="{html.escape(en,quote=True)}"></span>'


def value(v):
    if isinstance(v,tuple):
        return tr(*v,"chart")
    return tr(*WORDS[v],"chart") if isinstance(v,str) and v in WORDS else f'<span class="chart">{html.escape(str(v))}</span>'


def table(headers,rows,classes=None,wrap_class=""):
    assert all(len(r)==len(headers) for r in rows)
    head="".join("<th>"+tr(*v,"chart")+"</th>" for v in headers)
    body="".join(f'<tr class="{classes[i] if classes else ""}">'+"".join("<td>"+value(v)+"</td>" for v in row)+"</tr>" for i,row in enumerate(rows))
    return f'<div class="table-wrap {wrap_class}"><table><thead><tr>'+head+"</tr></thead><tbody>"+body+"</tbody></table></div>"


def short_time(v):
    return "∞" if v is None else v[5:]


def business(rows):
    return table([("员工号","employee_id"),("姓名","name"),("部门","dept"),("城市","city"),("状态","status")],
                 [[r[k] for k in BUSINESS_FIELDS] for r in rows],["current" if r["dept"]=="Engineering" else "" for r in rows])


def version_business(rows,bi=False):
    key="record_key" if bi else "version_key"
    return table([("记录" if bi else "版本","Record" if bi else "Version"),("姓名","name"),("部门","dept"),("城市","city"),("状态","status")],
                 [[r[key],r["name"],r["dept"],r["city"],r["status"]] for r in rows])


def effective_table(rows,employee=False,details=True):
    if employee:
        return table([("员工","Employee"),("有效起","valid_from"),("有效止","valid_to"),("部门","dept"),("城市","city")],
                     [[r["employee_id"],short_time(r["valid_from"]),short_time(r["valid_to"]),r["dept"],r["city"]] for r in rows])
    headers=[("版本","Version"),("有效起","valid_from"),("有效止","valid_to")]
    values=[[r["version_key"],short_time(r["valid_from"]),short_time(r["valid_to"])] for r in rows]
    if details:
        headers += [("部门","dept"),("城市","city")]
        values = [row+[r["dept"],r["city"]] for r,row in zip(rows,values)]
    return table(headers,values)


def bi_business(rows):
    return table([("记录","Record"),("部门","dept"),("城市","city")],
                 [[r["record_key"],r["dept"],r["city"]] for r in rows])


def bi_intervals(rows):
    return table([("记录","Record"),("有效起","valid_from"),("有效止","valid_to"),("系统起","system_from"),("系统止","system_to")],
                 [[r["record_key"],short_time(r["valid_from"]),short_time(r["valid_to"]),short_time(r["system_from"]),short_time(r["system_to"])] for r in rows])


def metric(label,value_html,warm=False):
    return '<div class="metric '+("warm" if warm else "")+'">'+tr(*label,"caption")+'<div class="value">'+value_html+"</div></div>"


def pair(a,b,cls=""):
    return f'<div class="pair {cls}">'+a+b+"</div>"


def cards(left,right):
    return pair(metric(left[0],tr(*left[1])),metric(right[0],tr(*right[1]),True))


def event_table(events=EVENTS):
    payload={"e1":("完整五列","All five fields"),"e2":("完整五列","All five fields"),"e3":("完整五列","All five fields"),
             "e4":("city=深圳","city=Shenzhen"),"e5":("dept=研发 · city=上海","dept + city")}
    return table([("事件","Event"),("员工","Employee"),("操作","Operation"),("数据事件时间","event_time"),("系统入库时间","system_time"),("本次提供字段","Payload")],
                 [[e["event_id"],e["employee_id"],e["op"],short_time(e["effective_at"]),short_time(e["recorded_at"]),payload[e["event_id"]]] for e in events],
                 ["current" if e["op"]=="PATCH" else "" for e in events],"event-table")


def projections():
    labels=[("SCD1 · 通讯录","SCD1 · Directory"),("SCD2 · 工时","SCD2 · Hours"),("双时态 · 旧报表","Bitemporal · Reports")]
    return '<div class="projection"><div class="flow-node">'+tr("5条事件","5 events")+'</div><div class="fork">'+"".join('<div class="branch">→ '+tr(*x)+"</div>" for x in labels)+"</div></div>"


def replay():
    labels=[("相同事件","Same events"),("相同规则与顺序","Same rules and order"),("相同代码版本","Same code version")]
    return '<div class="projection"><div class="flow-node">'+tr("完整重放","Deterministic replay")+'</div><div class="fork">'+"".join('<div class="branch">'+tr(*x)+"</div>" for x in labels)+"</div></div>"


def fact_table():
    return table([("员工","Employee"),("工作日","work_date"),("入库时间","recorded_at"),("小时","Hours")],
                 [[f["employee_id"],short_time(f["work_date"]),short_time(f["recorded_at"]),f["hours"]] for f in FACTS])


def hours_table(rows):
    return table([("员工","Employee"),("工作日","Work date"),("部门","dept"),("城市","city"),("小时","Hours")],
                 [[r["employee_id"],short_time(r["work_date"]),r["dept"],r["city"],r["hours"]] for r in rows])


def results():
    return table([("系统截点","System cutoff"),("部门","dept"),("城市","city"),("小时","Hours")],[
        ["02-03 23:00","Sales","Beijing",8],["02-06 09:00","Engineering","Shanghai",8]],["","current"])


def report_comparison():
    before=attributed_hours("2026-02-03 23:00")
    after=attributed_hours("2026-02-06 09:00")
    return table([("员工 · 工作日","Employee · Work date"),("三日报表","Feb 3 report"),("六日报表","Feb 6 report"),("小时","Hours")],
                 [[f'{a["employee_id"]} · {short_time(a["work_date"])}',
                   (f'{WORDS[a["dept"]][0]}·{WORDS[a["city"]][0]}',f'{a["dept"]}/{a["city"]}'),
                   (f'{WORDS[b["dept"]][0]}·{WORDS[b["city"]][0]}',f'{b["dept"]}/{b["city"]}'),a["hours"]]
                  for a,b in zip(before,after)])


def time_schema():
    return table([("时间轴","Time axis"),("起点","From"),("终点","Until")],[
        [("业务有效时间","Valid time"),"valid_from","valid_to"],
        [("系统记录时间","System time"),"system_from","system_to"]])


def snapshot_counterexample():
    return table([("假设生效日","Possible change date"),("01-01快照","01-01 snapshot"),("02-03未知","02-03 unknown"),("02-05快照","02-05 snapshot")],[
        ["02-01","Sales","Engineering","Engineering"],["02-04","Sales","Sales","Engineering"]])


def selection_table():
    return table([("要回答的问题","Question"),("读表","View"),("查询依据","Query basis")],[
        [("现在是什么","Current values"),"SCD1",("当前状态","Current state")],
        [("过去哪天有效","Effective on a date"),"SCD2",("业务生效日","Valid date")],
        [("当时怎么记录","Recorded back then"),("双时态","Bitemporal"),("业务日＋系统截点","Valid date + system cutoff")]])


def frames():
    lin2=[r for r in SCD2 if r["employee_id"]=="E001"]
    others=[r for r in SCD2 if r["employee_id"]!="E001"]
    linbi=[r for r in BITEMPORAL if r["employee_id"]=="E001"]
    return [
      ("Append-only：5行只加不改","Append-only: five retained rows",event_table(),("旧行不改不删","Old rows stay immutable")),
      ("为什么保留这5行","Why keep these five rows?",event_table(),("审计 · 回放 · 完整重现","Audit · replay · reproduce")),
      ("一张表，两个时间列","One table, two time columns",event_table(),("event_time＝数据事件时间 · system_time＝系统入库时间","event_time = business effective · system_time = recorded here")),
      ("同一张表里的两次变更","Two changes in the same table",event_table(),("e4当天入库 · e5迟到入库","e4 recorded on time · e5 recorded late")),
      ("e5：只提供变更字段","e5: only the changed fields",event_table(),("PATCH局部更新 · 未提供字段保留旧值","PATCH · omitted fields keep old values")),
      ("留得住，还要查得动","Keep history, query efficiently",cards((("",""),("审计·回放·重建","Audit · replay · rebuild")),(("",""),("增长·重放·乱序","Growth · replay · ordering"))),("","")),
      ("SCD1：一人一行","SCD1: one current row each",business(SCD1),("通讯录读取最新状态","Directory → current values")),
      ("同一个案例的三笔工时","Three work records, same example",fact_table(),("三笔均已入库且未更正","All three recorded and unchanged")),
      ("当前值盖住了过去","Current values overwrite the past",hours_table(scd1_hours()),("01-10也显示研发上海 · 旧值已覆盖","Even 01-10 shows Engineering Shanghai · Old values lost")),
      ("SCD2：保留完整版本","SCD2: complete effective versions",pair(version_business(lin2),effective_table(lin2,details=False),"version-pair"),("E001 · 两版本 · 起点包含，终点不含","E001 · Two versions · Start inclusive, end exclusive")),
      ("每个人都保留有效版本","Effective versions for everyone",effective_table(others,True),("E001：01-10→销售北京 · 02-03→研发上海","E001: 01-10→Sales Beijing · 02-03→Engineering Shanghai")),
      ("工时按工作日归属","Attribute hours by work date",hours_table(attributed_hours("2026-02-06 09:00")),("按work_date连接版本 · 更多行与区间","Join by work_date · More rows and intervals")),
      ("SCD2 还缺一段历史","What SCD2 still misses",results(),("同一笔02-03工时 · 当时记录尚未保留","Same 02-03 hours · Earlier records not retained")),
      ("双时态：四个时间字段","Bitemporal: four time fields",time_schema(),("","")),
      ("旧答案也完整保留","Keep the earlier answer intact",pair(bi_business(linbi),bi_intervals(linbi),"bi-pair"),("","")),
      ("同一工作日，两个记录截点","Same work date, two system cutoffs",results(),("work_date=02-03 · 仅改变系统截点","work_date=02-03 · Only the system cutoff changes")),
      ("两份报表，工时未改","Two reports, unchanged hours",report_comparison(),("小林归属变化 · 小陈不变 · 工时均未改","Lin changes · Chen stays · Hours unchanged")),
      ("可重现，也更复杂","Reproducible, with added complexity",cards((("",""),("重现当时报表","Reproduce prior reports")),(("",""),("双区间·双截点","Two intervals · two cutoffs"))),("事件始终不覆盖","Source events stay immutable")),
      ("按问题选读表","Choose the view for the question",projections(),("","")),
      ("固定输入，完整重放","Fixed inputs, exact replay",replay(),("","")),
      ("源没记录，就不能补造","Missing source history stays missing",cards((("",""),("已记录→可重放","Recorded → replayable")),(("",""),("未记录→不可补造","Missing → unrecoverable"))),("快照接收时间 ≠ 业务生效时间","Snapshot arrival ≠ business effective time")),
      ("回到这家公司的报表","Back to the company report",report_comparison(),("不可变事件 → 当前／有效历史／双时态","Immutable events → current / effective / bitemporal")),
      ("只有快照，能猜生效日吗？","Can snapshots reveal the effective date?",snapshot_counterexample(),("只有快照，没有变更生效日","Snapshot only, no effective date")),
      ("先问要哪一种答案","Ask which answer you need",selection_table(),("模拟数据 · AI配音 · MiSans","Simulated data · AI narration · MiSans")),
    ]


CSS = """
.panel{position:absolute;inset:72px 110px 165px;opacity:0}.topicmark{position:absolute;top:0;font-size:22px;letter-spacing:.1em;color:var(--sub)}
.heading{position:absolute;top:60px;left:0;right:0;font-size:62px;line-height:1.18;font-weight:700;letter-spacing:-.025em}html[lang=en] .heading{font-size:47px}
.content{position:absolute;top:225px;left:0;right:0;height:490px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:28px;height:100%}
.metric,.json-block{padding:38px 40px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--hair);border-radius:24px;background:white;overflow:hidden}.warm{background:var(--accent-soft);border-color:var(--accent)}
.value{font-size:54px;font-weight:700;line-height:1.18}.caption{font-size:27px;color:var(--sub)}html[lang=en] .value{font-size:38px}
.footer{position:absolute;top:754px;left:0;right:0;font-size:25px;color:var(--sub);line-height:1.4}.table-wrap{padding:24px;height:100%;display:flex;align-items:center;border:1px solid var(--hair);border-radius:24px;background:white;overflow:hidden}
table{width:100%;border-collapse:collapse;table-layout:auto}th,td{text-align:left;padding:18px 14px;font-size:34px;white-space:nowrap;font-variant-numeric:tabular-nums;border-bottom:1px solid var(--hair)}th{font-size:26px;color:var(--sub);font-weight:500}tr:last-child td{border-bottom:0}.current td{background:var(--accent-soft)}.current td:first-child{border-left:4px solid var(--accent)}html[lang=en] td{font-size:32px}html[lang=en] th{font-size:26px}
.event-table th,.event-table td{font-size:32px;padding:10px 12px}.event-table th:nth-child(4),.event-table th:nth-child(5){color:var(--accent);font-weight:700}.event-table td:nth-child(4),.event-table td:nth-child(5){font-weight:650}html[lang=en] .event-table td{font-size:32px}
.pair .table-wrap{padding:18px 12px}.pair th,.pair td{padding:16px 9px}.json-block{justify-content:flex-start;gap:24px}.json-block pre{font-family:Consolas,monospace;font-size:32px;line-height:1.4;margin:0;white-space:pre;letter-spacing:-.025em}
.version-pair{grid-template-columns:1.12fr .88fr}.bi-pair{grid-template-columns:.82fr 1.18fr}.bi-pair td{font-size:32px}.bi-pair th{font-size:26px}.report-pair th,.report-pair td{padding-left:8px;padding-right:8px}
.projection{height:100%;display:grid;grid-template-columns:1fr 1.3fr;gap:45px;align-items:center}.flow-node{padding:45px;text-align:center;border:1px solid var(--hair);border-radius:24px;background:white;font-size:42px;font-weight:650}.fork{display:grid;gap:20px}.branch{padding:28px 36px;border:1px solid var(--accent);border-radius:22px;background:var(--accent-soft);font-size:36px;font-weight:650}html[lang=en] .branch{font-size:31px}
"""


def build():
    web=TOPIC/"scenes/web";web.mkdir(parents=True,exist_ok=True)
    (TOPIC/"scenes/data.json").write_text(json.dumps(DATA,ensure_ascii=False,indent=2),encoding="utf-8")
    panels=frames();assert len(panels)==SCENES*SHOTS_PER_SCENE
    for si in range(SCENES):
        markup,script=[],[]
        for j in range(SHOTS_PER_SCENE):
            i=si*SHOTS_PER_SCENE+j;zh,en,body,foot=panels[i];lid=f"l{i*LINES_PER_SHOT+1:02}"
            markup.append(f'<section class="panel" id="p{j}"><div class="eyebrow topicmark">DATA ENGINEERING / EVENTS → VIEWS</div><h1 class="heading">{tr(zh,en)}</h1><div class="content">{body}</div><div class="footer">{tr(*foot)}</div></section>')
            if j:script.append(f'EDU.tl.set("#p{j-1}",{{opacity:0}},EDU.t("{lid}"));')
            script.append(f'EDU.in("#p{j}",EDU.t("{lid}"),{{y:10,d:.45}});')
        (web/f"s{si+1}.html").write_text("<style>"+CSS+"</style>\n"+"\n".join(markup)+"\n<script>"+"\n".join(script)+"</script>",encoding="utf-8")
    (TOPIC/"package.json").write_text(json.dumps({"title":{"zh":TITLE_ZH,"en":TITLE_EN},"chapters":{},"prereq":[],"next":{}},ensure_ascii=False,indent=2),encoding="utf-8")


def capture():
    from tools.edu_web import screen_dump
    folder=TOPIC/"storyboard/current_frames";folder.mkdir(parents=True,exist_ok=True)
    for lang in ACTIVE_LANGUAGES:
        result=screen_dump(Topic(TOPIC,lang),folder/lang)
        (folder/f"text.{lang}.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Captured48 sentence-end frames per language")


def publish():
    from PIL import Image,ImageDraw,ImageFont
    rel=lambda p:p.relative_to(ROOT).as_posix()
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    voice=json.loads((ROOT/"ai_videos/edu_videos/_shared/voice.json").read_text(encoding="utf-8"))
    panels=frames();folder=TOPIC/"storyboard";folder.mkdir(exist_ok=True)
    font=ImageFont.truetype(str(ROOT/".cache/fonts/misans/MiSans-Regular.ttf"),20)
    for lang in ACTIVE_LANGUAGES:
        topic=Topic(TOPIC,lang);segments=topic.segments();assert len(segments)==SCENES and all(len(s.lines)==6 for s in segments)
        tl=json.loads(topic.timeline_path.read_text(encoding="utf-8"))
        path=TOPIC/"audio/preview"/AUDIO_VERSION/("" if lang=="zh" else "en")/"timeline.json"
        actual={s["id"]:s for s in json.loads(path.read_text(encoding="utf-8"))["shots"]} if path.exists() else {}
        scenes,audio_scenes,tiles=[],[],[]
        for si,segment in enumerate(segments):
            shots,audio_shots=[],[]
            for j in range(SHOTS_PER_SCENE):
                lines=segment.lines[j*LINES_PER_SHOT:(j+1)*LINES_PER_SHOT];idx=si*SHOTS_PER_SCENE+j;key=f"{segment.id}_st{j+1}"
                frame=TOPIC/"storyboard/current_frames"/lang/f"{segment.id}_{lines[-1].id}.png";assert frame.is_file(),frame
                start=tl["segments"][segment.id]["lines"][lines[0].id][0];end=tl["segments"][segment.id]["lines"][lines[-1].id][1]
                duration=actual[key]["duration"] if key in actual else round(end-start+sum(l.pause for l in lines)+.85,2)
                title=panels[idx][0 if lang=="zh" else 1]
                shot={"id":f"st{j+1}","key":key,"title":title,"duration":duration,"cast":[],
                    "dialogue":[{"speaker":"讲解员" if lang=="zh" else "Narrator","direction":"","text":line.text} for line in lines],
                    "action":title,"camera":"程序数据图 / Programmed data graphic","blocking":"","beats":"","packPrompt":"","shotDir":"",
                    "image":{"path":rel(frame),"mtime":frame.stat().st_mtime},"framePrompt":rel(TOPIC/"scenes/web"/f"{segment.id}.html"),
                    "note":"一个画面含两条单句字幕；静帧不是动态验收。","timing_status":"matched_audio" if key in actual else "estimated"}
                shots.append(shot)
                audio_shots.append({"id":key,"title":title,"image":rel(frame),"lines":[{"id":line.id,"speaker":"Narrator","text":line.raw,"pause":line.pause} for line in lines],"note":shot["note"]})
                tile=Image.new("RGB",(480,310),"white");tile.paste(Image.open(frame).convert("RGB").resize((480,270)))
                ImageDraw.Draw(tile).text((12,278),f"{key} · {lines[0].id}–{lines[-1].id}",font=font,fill="#424245");tiles.append(tile)
            scenes.append({"id":segment.id,"location":segment.title,"time":"2026","purpose":segment.title,"total":round(sum(s["duration"] for s in shots),2),"shots":shots})
            audio_scenes.append({"id":segment.id,"title":segment.title,"shots":audio_shots})
        suffix="" if lang=="zh" else ".en";title=TITLE_ZH if lang=="zh" else TITLE_EN
        links=[{"label":"讲稿","path":rel(topic.script_path)},{"label":"事实拍点","path":rel(TOPIC/"beats.md")},{"label":"完整数据","path":rel(TOPIC/"scenes/data.json")}]
        board={"title":title,"eyebrow":"Data Engineering · 故事板","lang":lang,"version":AUDIO_VERSION,"updated":"2026-11-29",
            "input_sha256":{topic.script_path.name:sha(topic.script_path)},"notes":["8场24镜，48条单句字幕；镜长在配音完成前为估算。","先讲append-only定义、不可变历史与可重现用途，再递进介绍SCD1、SCD2、双时态。","同一公司三员工、五事件、三工时贯穿；业务日期与系统时间戳并列展示。","当前为故事板/配音准备，动态影片与实际听审仍未完成。"],"links":links,"scenes":scenes}
        (folder/f"storyboard{suffix}.json").write_text(json.dumps(board,ensure_ascii=False,indent=2),encoding="utf-8")
        manifest={"title":title,"path":rel(TOPIC),"lang":lang,"audio_version":AUDIO_VERSION,"source_script_sha256":sha(topic.script_path),
            "voices":{"Narrator":{"voice_id":voice["voice_id"]}},"defaults":{"lead":.35,"tail":.5,"gap":.22,"min":4,"max":45},
            "scenes":audio_scenes,"links":links,"languages":[{"lang":lg,"label":"中文" if lg=="zh" else "English","preview":rel(TOPIC/("audio_preview.json" if lg=="zh" else "audio_preview.en.json"))} for lg in ACTIVE_LANGUAGES],
            "notes":[{"title":"字幕","items":["每条配音只有一个句子，以各自实际起止时间显示，不整段挂屏。","无配乐；实际发音与字幕阅读仍需看听。"]}]}
        (TOPIC/f"audio_manifest{suffix}.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        sheet=Image.new("RGB",(1440,310*SCENES),"#FBFBFD")
        for i,tile in enumerate(tiles):sheet.paste(tile,(i%3*480,i//3*310))
        sheet.save(folder/f"contact_sheet{suffix}.jpg",quality=92)
    print("Published8 scenes /24 visual shots /48 single-sentence cues per language")


if __name__=="__main__":
    capture() if "--capture" in sys.argv else publish() if "--publish" in sys.argv else build()
