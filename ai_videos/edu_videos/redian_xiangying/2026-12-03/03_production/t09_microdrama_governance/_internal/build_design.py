from __future__ import annotations

import argparse
import functools
import hashlib
import http.server
import json
import os
import threading
from pathlib import Path


EPISODE = Path(__file__).resolve().parents[1]
ROOT = next(p for p in EPISODE.parents if (p / "CONVENTIONS.md").exists())
SCENES = EPISODE / "scenes"
PREVIEWS = EPISODE / "previews/design"
TOPIC = EPISODE.parents[1] / "02_topic/t09_microdrama_governance"
SOURCE = TOPIC / "assets/source"
TOKENS = json.loads((ROOT / "ai_videos/edu_videos/_shared/design/tokens.json").read_text(encoding="utf-8"))


def relative(path: Path) -> str:
    return os.path.relpath(path, SCENES).replace("\\", "/")


BEATS = [
    dict(id="l01", scene="s1", kind="meeting", at=0, duration=5, zh=["短剧治理再部署", "2026年12月1日", "国家广播电视总局"], en=["Microdrama rules", "1 December 2026", "China’s broadcasting regulator"], identity=["真实会议照片", "Real meeting photograph"]),
    dict(id="l02", scene="s1", kind="phone_intro", at=5, duration=4, zh=["哪些剧更容易被看见", "首页 → 搜索 → 分类"], en=["Which stories get seen?", "Home → Search → Categories"], identity=["机制示意 · 非平台实测", "Mechanism illustration · Not an app test"]),
    dict(id="l03", scene="s2", kind="phone_home", at=9, duration=6, zh=["同质套路降低占比", "降低占比 ≠ 全部禁播"], en=["Less repetitive content", "Lower share ≠ blanket ban"], identity=["文件要求 × 机制示意", "Policy requirement × Mechanism illustration"]),
    dict(id="l04", scene="s2", kind="phone_search", at=15, duration=6, zh=["额外优先撤下来", "推荐加权", "搜索优先", "作品仍保留"], en=["Remove the extra priority", "Recommendation boost", "Search priority", "Works remain available"], identity=["机制示意 · 非平台实测", "Mechanism illustration · Not an app test"]),
    dict(id="l05", scene="s2", kind="phone_categories", at=21, duration=5, zh=["分类也在范围内", "指定同质关键词", "其他分类保留"], en=["Categories are covered too", "Named repetitive keywords", "Other categories remain"], identity=["机制示意 · 非平台实测", "Mechanism illustration · Not an app test"]),
    dict(id="l06", scene="s3", kind="compare", at=26, duration=8, zh=["已有治理，要求更细", "11月6日", "首页 · 榜单", "12月1日", "搜索 · 分类"], en=["Existing rules, finer detail", "6 November", "Home · Rankings", "1 December", "Search · Categories"], identity=["文件对照 · 原文要点摘排", "Document comparison · Typeset summaries"]),
    dict(id="l07", scene="s4", kind="deadline", at=34, duration=5, zh=["年底前取消现金奖励", "看剧送现金", "2026年底前", "文件要求"], en=["End cash rewards for watching", "Cash for watching", "By year-end 2026", "Policy requirement"], identity=["文件要求 · 尚非执行结果", "Policy requirement · Not a verified outcome"]),
    dict(id="l08", scene="s4", kind="notice_full", at=39, duration=5, zh=["红果更早公布计划", "10月21日", "分阶段退出"], en=["Hongguo announced its plan earlier", "21 October", "Phased coin withdrawal"], identity=["历史公告 · 2026-10-21", "Historical notice · 2026-10-21"]),
    dict(id="l09", scene="s4", kind="notice_new", at=44, duration=6, zh=["先停新用户入口", "11月1日起", "当日及之后新激活用户"], en=["New users first", "From 1 November", "Users newly activated from that date"], identity=["红果公告计划 · 非App实测", "Hongguo’s announced plan · Not an app test"]),
    dict(id="l10", scene="s5", kind="notice_all", at=50, duration=5, zh=["再向全部用户退出", "12月31日前", "下线金币 · 停止发放"], en=["Then all users", "By 31 December", "Remove coins · Stop issuing coins"], identity=["红果公告计划 · 非App实测", "Hongguo’s announced plan · Not an app test"]),
    dict(id="l11", scene="s5", kind="notice_rights", at=55, duration=5, zh=["旧余额权益保留", "已得金币", "现金余额", "仅指红果公告承诺"], en=["Existing balance rights remain", "Coins already earned", "Cash balance", "Hongguo’s promise only"], identity=["历史公告 · 2026-10-21", "Historical notice · 2026-10-21"]),
    dict(id="l12", scene="s5", kind="notice_limit", at=60, duration=5, zh=["具体期限另行通知", "金币兑换 · 现金提现", "不是无限期承诺"], en=["Exact deadlines to follow", "Coin conversion · Cash withdrawal", "No indefinite withdrawal promise"], identity=["历史公告 · 2026-10-21", "Historical notice · 2026-10-21"]),
    dict(id="l13", scene="s6", kind="counter", at=65, duration=5, zh=["题材 ≠ 质量", "喜欢爽剧也可以"], en=["Genre ≠ quality", "Enjoying escapist stories is valid"], identity=["反方观点 · 非用户调查", "Counterargument · Not a user survey"]),
    dict(id="l14", scene="s6", kind="quality", at=70, duration=5, zh=["好故事不会自动出现", "少推套路", "取消奖励", "效果仍待观察"], en=["Better stories are not automatic", "Less boosting", "No rewards", "Effects remain unproven"], identity=["有限判断 · 效果未知", "Bounded judgment · Effects unknown"]),
    dict(id="l15", scene="s7", kind="return", at=75, duration=10, zh=["年底继续看执行", "12月31日", "推荐变化", "奖励安排"], en=["Check execution at year-end", "31 December", "Recommendation changes", "Reward arrangements"], identity=["待追踪 · 截至2026-12-03", "To track · As of 2026-12-03"]),
]

MOTION_PLAN = [
    dict(beat="l01", action="完整会议原图从0.98缓推至1.00，保留横幅；日期依次揭示", phases=[0.1, 0.5, 0.9]),
    dict(beat="l02", action="四张作品卡逐张从下方掠入并停住；首页、搜索、分类入口保持可见", phases=[0.1, 0.5, 0.9]),
    dict(beat="l03", action="首页卡片从三张同类一张其他，重排为两张同类两张其他；原同类卡保留在列表下方，不作删除；优先标记退出", phases=[0.1, 0.5, 0.9]),
    dict(beat="l04", action="进入搜索页，优先标记依次划走，四张作品继续保留", phases=[0.1, 0.5, 0.9]),
    dict(beat="l05", action="指定关键词先正常展示，再画清晰划线；深色文字全程可读，都市与悬疑分类保持", phases=[0.1, 0.5, 0.9]),
    dict(beat="l06", action="先11月日期与首页榜单，再连接线，再12月日期与搜索分类；两份摘要依序对照", phases=[0.1, 0.5, 0.9]),
    dict(beat="l07", action="先现金奖励图示，再时间节点推至年底要求；强调为要求而非执行结果", phases=[0.1, 0.5, 0.9]),
    dict(beat="l08", action="完整历史公告作为锚点，10月21日节点先亮，随后分阶段标签出现", phases=[0.1, 0.5, 0.9]),
    dict(beat="l09", action="时间线10月21日→11月1日，原公告滚至第一条并精确框选新用户范围，日期标题固定保留", phases=[0.1, 0.5, 0.9]),
    dict(beat="l10", action="时间线11月1日→12月31日，原公告滚至第二条并框选全部用户退出、停止发放", phases=[0.1, 0.5, 0.9]),
    dict(beat="l11", action="保留年底计划节点，原公告焦点转第三条首句；金币与现金权益卡依次进入，不归零", phases=[0.1, 0.5, 0.9]),
    dict(beat="l12", action="同一历史公告焦点下移至第三条期限另通知句；兑换与提现依次强调，保留非无限期限定", phases=[0.1, 0.5, 0.9]),
    dict(beat="l13", action="不同造型作品并列，以选择框从第一张移到第二张；播放按钮保留，非民调", phases=[0.1, 0.5, 0.9]),
    dict(beat="l14", action="优先标和奖励币依次退出，普通播放按钮与作品保留；随后揭示效果未知", phases=[0.1, 0.5, 0.9]),
    dict(beat="l15", action="返回原会议图→年底节点→推荐变化→奖励安排，最后一项至0.90才完成，末尾静止1秒（暂定10秒镜长）", phases=[0.1, 0.5, 0.9]),
]

CSS = r"""
@font-face{font-family:MiSans;src:url('__FONT400__');font-weight:400}
@font-face{font-family:MiSans;src:url('__FONT500__');font-weight:500}
@font-face{font-family:MiSans;src:url('__FONT700__');font-weight:700}
:root{__COLORS__}
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:var(--bg);font-family:MiSans,sans-serif;color:var(--ink);font-variant-numeric:tabular-nums}
#stage{width:1080px;height:1920px;position:relative;background:var(--bg)}
.topline{position:absolute;left:68px;right:68px;top:82px;display:flex;justify-content:space-between;color:var(--sub);font-size:26px;letter-spacing:2px}
.scene-rule{height:5px;width:944px;position:absolute;top:133px;left:68px;background:var(--hair)}.scene-rule:after{content:'';display:block;width:var(--progress);height:5px;background:var(--accent)}
h1{position:absolute;left:68px;top:189px;width:944px;margin:0;padding-bottom:10px;font-size:76px;line-height:1.22;font-weight:700;letter-spacing:-2px}
body.en h1{font-size:72px;letter-spacing:-1.7px;max-width:944px}
.identity{position:absolute;left:68px;top:385px;max-width:944px;font-size:27px;color:var(--accent_text);font-weight:500;letter-spacing:.5px}
.content{position:absolute;left:68px;top:465px;width:944px;height:925px}
.source{position:absolute;left:68px;top:1460px;width:944px;color:var(--sub);font-size:25px;line-height:1.6}
.source a{color:inherit;text-decoration:none}.source .credit{margin-top:9px;font-size:24px;color:var(--sub)}
.subline{font-size:54px;line-height:1.3;font-weight:500}.subline.small{font-size:44px}.accent{color:var(--accent_text)}
.photo{width:944px;height:629px;object-fit:contain;border-radius:26px;display:block;box-shadow:0 24px 60px #1d1d1f10}
.date-row{margin:46px 0 0;display:flex;justify-content:space-between;align-items:center;font-size:48px}.date-row .org{font-size:32px;color:var(--ink2)}
.phone{position:absolute;left:187px;top:0;width:570px;height:896px;border:8px solid var(--ink);border-radius:65px;background:white;box-shadow:0 24px 60px #1d1d1f12;overflow:hidden}
.notch{position:absolute;top:19px;left:210px;width:134px;height:20px;background:var(--ink);border-radius:20px}
.tabs{position:absolute;top:72px;left:28px;right:28px;display:flex;justify-content:space-between;color:var(--faint);font-size:35px}.tabs .active{color:var(--accent_text);font-weight:700}
.tabs .active:after{content:'';display:block;height:5px;background:var(--accent);margin-top:10px;border-radius:4px}
.art-grid{position:absolute;top:167px;left:30px;right:30px;display:grid;grid-template-columns:1fr 1fr;gap:22px}.poster{height:264px;border-radius:20px;position:relative;overflow:hidden;background:#eee7db}.poster:nth-child(2){background:#e1e3de}.poster:nth-child(3){background:#e3ddd8}.poster:nth-child(4){background:#e5e7ec}.poster:before,.poster:after{content:'';position:absolute;border-radius:50%;width:88px;height:88px;background:#b9a18c;top:64px;left:30px;box-shadow:0 100px 0 28px #c1ae9b;transform:rotate(-8deg)}.poster:after{left:122px;top:105px;background:#d8c6b4;box-shadow:0 100px 0 28px #b59e87;transform:rotate(8deg)}
.poster .num{position:absolute;top:15px;left:17px;font-size:27px;color:var(--ink2)}.poster:nth-child(3):before{left:66px;top:75px;background:#a49c93;box-shadow:0 105px 0 40px #aaa59e}.poster:nth-child(3):after{display:none}.poster:nth-child(4):before{top:110px;left:25px;background:#aeb6bd;box-shadow:0 100px 0 25px #9ba5b0}.poster:nth-child(4):after{top:55px;left:125px;background:#c5cbd0;box-shadow:0 100px 0 25px #abb4bd}.priority{position:absolute;bottom:14px;left:13px;z-index:2;background:var(--accent_soft);padding:8px 13px;border-radius:12px;color:var(--accent_text);font-size:27px}.removed{opacity:0}.still{position:absolute;bottom:35px;left:0;width:100%;text-align:center;font-size:38px;color:var(--ink2)}
.phone-caption{position:absolute;left:0;bottom:4px;width:944px;text-align:center;font-size:44px;line-height:1.3}
.phone.short{height:800px}.phone.short .art-grid{top:192px}.search-box{position:absolute;left:30px;right:30px;top:157px;height:65px;background:var(--surface2);border-radius:18px;font-size:34px;color:var(--sub);padding:9px 22px}.phone.search .art-grid{top:255px}.phone.search .poster{height:185px}
.drop-labels{position:absolute;left:14px;top:335px;z-index:4;display:flex;gap:12px;flex-direction:column}.drop-labels span{background:var(--bg);padding:12px 20px;border-radius:16px;font-size:30px;color:var(--sub);text-decoration:line-through;text-decoration-thickness:2px}
.chips{position:absolute;top:220px;left:32px;right:32px;display:grid;grid-template-columns:1fr 1fr;gap:24px}.chip{padding:22px 10px;border-radius:18px;background:var(--surface2);font-size:35px;text-align:center}.chip.off{color:var(--faint);text-decoration:line-through;text-decoration-thickness:2px;background:transparent;border:2px dashed var(--hair)}.categories-label{position:absolute;left:32px;top:153px;color:var(--sub);font-size:28px}
.tile-lines{position:absolute;top:530px;left:32px;right:32px}.tile-lines i{display:block;background:var(--surface2);height:40px;border-radius:12px;margin:20px 0}.tile-lines i:nth-child(2){width:78%}
.compare{margin-top:30px}.doc-card{padding:46px 46px 42px;background:white;box-shadow:0 20px 50px #1d1d1f08;border-radius:28px;margin-bottom:45px}.doc-date{font-size:69px;font-weight:700}.doc-entry{font-size:52px;margin-top:26px;color:var(--ink2)}.doc-link{margin-top:28px;font-size:26px;color:var(--sub)}.comparison-line{height:3px;width:150px;background:var(--accent);margin:25px 0 25px 55px;transform:rotate(90deg)}
.big-date{font-size:120px;font-weight:700;line-height:1.2;letter-spacing:-4px}.deadline .big-date{margin-top:50px}.deadline .label{font-size:54px;margin-top:65px}.deadline .cash{margin-top:55px;background:white;border-radius:28px;padding:50px;display:flex;justify-content:space-between;align-items:center}.coin{width:138px;height:138px;border-radius:50%;border:12px solid var(--accent);display:grid;place-items:center;font-size:70px;color:var(--accent_text)}.cash-text{font-size:58px;width:500px}.stamp{margin-top:62px;color:var(--sub);font-size:36px}
.notice-frame{background:white;border-radius:24px;box-shadow:0 20px 50px #1d1d1f09;overflow:hidden;position:relative}.notice-full{display:block;width:944px;height:auto}.notice-header{height:136px;position:relative;overflow:hidden;border-bottom:2px solid var(--hair)}.notice-header img{position:absolute;left:0;top:0;width:944px}.notice-window{height:385px;position:relative;overflow:hidden}.notice-scroll{position:absolute;left:0;width:944px;top:var(--notice-y)}.focus-mark{position:absolute;left:0;top:160px;width:7px;height:139px;background:var(--accent)}
.timeline{margin-top:38px;display:flex;justify-content:space-between;position:relative}.timeline:before{content:'';position:absolute;top:17px;left:43px;right:43px;height:3px;background:var(--hair)}.node{width:30%;position:relative;text-align:center;color:var(--faint);font-size:30px;padding-top:43px}.node:before{content:'';position:absolute;left:calc(50% - 12px);top:6px;width:24px;height:24px;border-radius:50%;background:var(--bg);border:4px solid var(--hair)}.node.active{color:var(--accent_text);font-weight:700}.node.active:before{background:var(--accent);border-color:var(--accent)}
.notice-label{margin-top:45px;font-size:65px;font-weight:700;line-height:1.22}.notice-detail{margin-top:20px;font-size:43px;color:var(--ink2);line-height:1.35}.notice-full-layout .notice-label{margin-top:35px;font-size:52px}.notice-full-layout .notice-frame{margin-top:22px}.balance{display:flex;gap:25px;margin-top:35px}.balance span{flex:1;border-radius:25px;padding:30px 25px;background:white;box-shadow:0 10px 30px #1d1d1f08;font-size:47px}.balance small{font-size:30px;color:var(--sub);display:block;margin-top:25px}
.counter-posters{display:flex;gap:34px;margin-top:32px;justify-content:center}.counter-posters .poster{height:420px;width:320px}.counter-posters .poster:before{top:100px;left:60px;width:105px;height:105px;box-shadow:0 150px 0 40px #c1ae9b}.counter-posters .poster:after{top:145px;left:170px;width:100px;height:100px;box-shadow:0 150px 0 40px #b59e87}.play{width:82px;height:82px;border-radius:50%;background:white;position:absolute;bottom:22px;right:22px;z-index:3;display:grid;place-items:center}.play:after{content:'';width:0;height:0;border-left:24px solid var(--ink);border-top:16px solid transparent;border-bottom:16px solid transparent;margin-left:7px}.counter .subline{text-align:center;margin-top:62px}.quality-list{margin-top:45px}.quality-row{display:flex;align-items:center;gap:30px;background:white;border-radius:26px;padding:40px;margin:26px 0;font-size:58px}.minus{width:72px;height:72px;display:grid;place-items:center;border-radius:50%;background:var(--surface2);font-size:62px;color:var(--sub)}.not-equal{font-size:120px;text-align:center;color:var(--accent_text);margin:20px 0}.quality-conclusion{text-align:center;font-size:54px;color:var(--ink2);margin-top:28px}.return .photo{height:440px;width:660px;margin:auto}.return .big-date{text-align:center;font-size:110px;margin-top:48px}.checks{display:flex;gap:30px;margin-top:42px}.check{font-size:43px;line-height:1.3;background:white;box-shadow:0 14px 35px #1d1d1f08;padding:35px 25px;border-radius:25px;flex:1}.check:before{content:'□';margin-right:15px;color:var(--accent_text)}
.photo-shell{width:944px;height:629px;display:grid;place-items:center}.return .photo-shell{width:660px;height:440px;margin:auto}.photo-shell img{transform-origin:50% 50%}
.reorder-grid{position:absolute;left:30px;right:30px;top:165px;height:600px}.reorder-grid .poster{position:absolute;left:0;top:0;width:236px;height:205px;transform-origin:0 0}.reorder-grid .same:before{left:30px;top:64px;background:#b9a18c;box-shadow:0 100px 0 28px #c1ae9b}.reorder-grid .same:after{display:block;left:122px;top:105px;background:#d8c6b4;box-shadow:0 100px 0 28px #b59e87}.reorder-grid .varied:before{left:75px;top:70px;background:#a49c93;box-shadow:0 100px 0 38px #aaa59e}.reorder-grid .varied:after{display:none}
.chip.off{color:var(--ink2);background:var(--surface2);border:0;text-decoration:none;position:relative;opacity:1!important}.chip.off:after{content:'';position:absolute;left:14px;right:14px;top:50%;height:3px;background:var(--ink);transform:scaleX(var(--strike,0));transform-origin:left}.chip.off.done{background:white;outline:2px dashed var(--hair)}
.notice-window:before,.notice-window:after{content:'';position:absolute;left:0;right:0;height:22px;background:white;z-index:4;pointer-events:none}.notice-window:before{top:0}.notice-window:after{bottom:0}.focus-mark{position:absolute;left:0;top:170px;width:944px;height:80px;border-left:7px solid var(--accent);background:#d9770610;mix-blend-mode:multiply;pointer-events:none;z-index:3}.timeline .travel-dot{position:absolute;top:6px;left:15%;width:24px;height:24px;border-radius:50%;background:var(--accent);transform:translateX(-12px);z-index:2}.timeline .node{color:var(--sub)}.timeline .node.active{color:var(--accent_text)}
.counter-posters{position:relative}.counter-posters .noir{background:#dce1e3}.counter-posters .noir:before{border-radius:4px;width:55px;height:230px;left:40px;top:150px;transform:none;background:#89939b;box-shadow:85px -80px 0 10px #a9b0b4,180px -30px 0 -6px #697780}.counter-posters .noir:after{width:85px;height:85px;left:180px;top:40px;background:#faf7e9;box-shadow:none;transform:none}.selection-frame{position:absolute;top:-8px;left:calc(50% - 345px);width:336px;height:436px;border:5px solid var(--accent);border-radius:27px;pointer-events:none;z-index:4}
.quality-list{margin-top:0}.quality-row{padding:22px 40px;font-size:52px;margin:20px 0}.quality-player{height:210px;background:#e6e2dc;border-radius:25px;position:relative;margin-top:30px;overflow:hidden}.quality-player .play{bottom:64px;right:90px}.reward-chip{position:absolute;left:55px;top:56px;width:100px;height:100px;border:7px solid var(--accent);border-radius:50%;font-size:52px;color:var(--accent_text);display:grid;place-items:center}.quality-player:before{content:'';position:absolute;width:95px;height:95px;border-radius:50%;top:45px;left:350px;background:#b6a18e;box-shadow:0 115px 0 40px #c7b7a6}.quality-list .not-equal{font-size:90px;line-height:1.1;margin:20px 0 10px}.quality-conclusion{margin-top:10px;font-size:48px}.quality-row .minus{font-size:44px;width:56px;height:56px;flex-shrink:0}
.deadline-tick{height:5px;background:var(--hair);position:relative;margin-top:80px;width:100%}.deadline-tick:before,.deadline-tick:after{content:'';position:absolute;top:-11px;width:27px;height:27px;border-radius:50%;background:var(--surface2);border:4px solid var(--hair)}.deadline-tick:before{left:0}.deadline-tick:after{right:0;border-color:var(--accent)}.deadline-tick i{position:absolute;top:-11px;left:0;width:27px;height:27px;border-radius:50%;background:var(--accent);z-index:2}
.notice-window{height:325px}
body.en .chip{font-size:29px;white-space:nowrap}
"""

JS = r"""
const BEATS=__BEATS__;
const assets=__ASSETS__;
const params=new URLSearchParams(location.search);
let lang=params.get('lang')==='en'?'en':'zh';
document.body.className=lang;
const en=()=>lang==='en';
const tr=(a,b)=>en()?b:a;
const photo=()=>`<div class="photo-shell"><img class="photo" src="${assets.meeting}" alt="${tr('广电总局微短剧专项治理推进会原图','NRTA microdrama governance meeting photograph')}"></div>`;
const posters=(priority=false)=>Array.from({length:4},(_,i)=>`<div class="poster"><span class="num">0${i+1}</span>${priority&&i<2?`<span class="priority">${tr('优先','Priority')}</span>`:''}</div>`).join('');
function phone(active,klass='',priority=false){return `<div class="phone ${klass}"><div class="notch"></div><div class="tabs">${[tr('首页','Home'),tr('搜索','Search'),tr('分类','Categories')].map((v,i)=>`<span class="${i===active?'active':''}">${v}</span>`).join('')}</div>${active===1?`<div class="search-box">${tr('短剧','Microdramas')}</div>`:''}<div class="art-grid">${posters(priority)}</div></div>`}
function timeline(active){return `<div class="timeline">${[tr('10月21日','21 Oct'),tr('11月1日','1 Nov'),tr('12月31日','31 Dec')].map((v,i)=>`<div class="node ${i===active?'active':''}">${v}</div>`).join('')}<i class="travel-dot"></i></div>`}
function documentView(y){return `<div class="notice-frame"><div class="notice-header"><img src="${assets.notice}" alt="${tr('红果公告标题、官方账号与2026年10月21日发布日期','Hongguo notice title, official account, publication date 21 October 2026')}"></div><div class="notice-window"><img class="notice-scroll" style="--notice-y:${y}px" src="${assets.notice}" alt="${tr('历史原公告分段视窗','Historical notice segment')}" data-base-y="${y}"></div><div class="focus-mark"></div></div>`}
function content(b){let t=b[lang];switch(b.kind){
case 'meeting':return `${photo()}<div class="date-row"><span>${t[1]}</span><span class="org">${t[2]}</span></div>`;
case 'phone_intro':return `${phone(0,'short',true)}<div class="phone-caption">${t[1]}</div>`;
case 'phone_home':return `<div class="phone short"><div class="notch"></div><div class="tabs"><span class="active">${tr('首页','Home')}</span><span>${tr('搜索','Search')}</span><span>${tr('分类','Categories')}</span></div><div class="reorder-grid">${Array.from({length:5},(_,i)=>`<div class="poster ${i<3?'same':'varied'}"><span class="num">0${i+1}</span>${i<3?`<span class="priority">${tr('优先','Priority')}</span>`:''}</div>`).join('')}</div></div><div class="phone-caption">${t[1]}</div>`;
case 'phone_search':return `${phone(1,'short search',true)}<div class="drop-labels"><span>${t[1]}</span><span>${t[2]}</span></div><div class="phone-caption">${t[3]}</div>`;
case 'phone_categories':return `<div class="phone short"><div class="notch"></div><div class="tabs"><span>${tr('首页','Home')}</span><span>${tr('搜索','Search')}</span><span class="active">${tr('分类','Categories')}</span></div><div class="categories-label">${t[1]}</div><div class="chips">${[tr('霸总','CEO romance'),tr('重生','Rebirth'),tr('都市','Urban'),tr('悬疑','Mystery')].map((v,i)=>`<div class="chip ${i<2?'off':''}">${v}</div>`).join('')}</div><div class="tile-lines"><i></i><i></i><i></i></div></div><div class="phone-caption">${t[2]}</div>`;
case 'compare':return `<div class="compare"><div class="doc-card"><div class="doc-date">${t[1]}</div><div class="doc-entry">${t[2]}</div><div class="doc-link">${tr('广电总局 · 2026-11-06','NRTA · 2026-11-06')}</div></div><div class="comparison-line"></div><div class="doc-card"><div class="doc-date accent">${t[3]}</div><div class="doc-entry">${t[4]}</div><div class="doc-link">${tr('广电总局 · 2026-12-01','NRTA · 2026-12-01')}</div></div></div>`;
case 'deadline':return `<div class="deadline"><div class="big-date accent">${t[2]}</div><div class="cash"><div class="cash-text">${t[1]}</div><div class="coin">¥</div></div><div class="deadline-tick"><i></i></div><div class="stamp">${t[3]}</div></div>`;
case 'notice_full':return `<div class="notice-full-layout">${timeline(0)}<div class="notice-frame"><img class="notice-full" src="${assets.notice}" alt="${tr('红果2026年10月21日完整历史公告','Full historical Hongguo notice dated 21 October 2026')}"></div><div class="notice-label">${t[2]}</div></div>`;
case 'notice_new':return `${documentView(-237)}${timeline(1)}<div class="notice-label accent">${t[1]}</div><div class="notice-detail">${t[2]}</div>`;
case 'notice_all':return `${documentView(-311)}${timeline(2)}<div class="notice-label accent">${t[1]}</div><div class="notice-detail">${t[2]}</div>`;
case 'notice_rights':return `${documentView(-407)}${timeline(2)}<div class="balance"><span>${t[1]}</span><span>${t[2]}</span></div><div class="notice-detail">${t[3]}</div>`;
case 'notice_limit':return `${documentView(-442)}${timeline(2)}<div class="notice-label">${t[1]}</div><div class="notice-detail accent">${t[2]}</div>`;
case 'counter':return `<div class="counter"><div class="counter-posters"><div class="poster"><div class="play"></div></div><div class="poster noir"><div class="play"></div></div><div class="selection-frame"></div></div><div class="subline">${t[1]}</div></div>`;
case 'quality':return `<div class="quality-list"><div class="quality-row"><span class="minus">−</span>${t[1]}</div><div class="quality-row"><span class="minus">−</span>${t[2]}</div><div class="quality-player"><div class="reward-chip">¥</div><div class="play"></div></div><div class="not-equal">≠</div><div class="quality-conclusion">${t[3]}</div></div>`;
case 'return':return `<div class="return">${photo()}<div class="big-date accent">${t[1]}</div><div class="checks"><div class="check">${t[2]}</div><div class="check">${t[3]}</div></div></div>`;
}}
function sources(b){const nrta=`<a href="https://www.nrta.gov.cn/col/col112/art/2026/art_b3d6552e972a4bdaaf1143659e9e9fd7.html">${tr('原图：国家广播电视总局 · 2026-12-01','Original photo: NRTA · 2026-12-01')}</a>`;const mechanism=`<a href="https://www.nrta.gov.cn/col/col112/art/2026/art_b3d6552e972a4bdaaf1143659e9e9fd7.html">${tr('依据：国家广播电视总局 · 2026-12-01','Policy source: NRTA · 2026-12-01')}</a><br>${tr('机制示意：本片制作 · 非平台实测','Mechanism illustration: This production · Not an app test')}`;const notice=`<a href="https://news.bjd.com.cn/2026/10/21/12003660.shtml">${tr('原公告：红果短剧官方账号 · 2026-10-21','Original notice: Hongguo official account · 2026-10-21')}<br>${tr('图片转引：京报网 · 历史资料','Image reproduced by Beijing Daily · Historical material')}</a>`;let s=b.kind.startsWith('notice')?notice:b.kind==='compare'?`${tr('要点依据：国家广播电视总局','Summary sources: NRTA')}<br>2026-11-06 / 2026-12-01`:['counter','quality'].includes(b.kind)?tr('观点与机制示意：本片整理 · 非用户调查','Editorial judgment and illustration · Not a user survey'):['meeting','return'].includes(b.kind)?nrta:mechanism;return s+`<div class="credit">${tr('截至2026-12-03 · 字体：MiSans','As of 2026-12-03 · Font: MiSans')}</div>`}
const clamp=v=>Math.max(0,Math.min(1,v));
const phase=(p,a,z)=>{let t=clamp((p-a)/(z-a));return t*t*(3-2*t)};
const one=s=>document.querySelector(s);
const all=s=>Array.from(document.querySelectorAll(s));
const reveal=(selector,p,a,z,y=24)=>{all(selector).forEach(e=>{const q=phase(p,a,z);e.style.opacity=q;e.style.transform=`translateY(${y*(1-q)}px)`})};
function motion(b,p){
 switch(b.kind){
 case 'meeting':one('.photo').style.transform=`scale(${.98+.02*phase(p,0,1)})`;reveal('.date-row',p,.08,.32);break;
 case 'phone_intro':all('.art-grid .poster').forEach((e,i)=>{const q=phase(p,.02+i*.12,.34+i*.12);e.style.transform=`translateY(${330*(1-q)}px)`;e.style.opacity=q});reveal('.phone-caption',p,.57,.81,-24);break;
 case 'phone_home':{const before=[[0,0,1],[258,0,1],[0,228,1],[258,228,1],[258,463,.5]],after=[[0,0,1],[258,0,1],[0,463,.5],[0,228,1],[258,228,1]],ranges=[[0,1],[0,1],[.28,.45],[.45,.64],[.64,.83]];all('.reorder-grid .poster').forEach((e,i)=>{const q=phase(p,...ranges[i]),a=before[i],z=after[i],scale=a[2]+(z[2]-a[2])*q;e.style.transform=`translate(${a[0]+(z[0]-a[0])*q}px,${a[1]+(z[1]-a[1])*q}px) scale(${scale})`;e.querySelector('.num').style.fontSize=`${27/scale}px`});all('.priority').forEach(e=>{e.style.opacity=1-phase(p,.12,.3);e.style.transform=`translateX(${-40*phase(p,.12,.3)}px)`});break}
 case 'phone_search':all('.priority').forEach((e,i)=>{const q=phase(p,.12+i*.18,.48+i*.18);e.style.opacity=1-q;e.style.transform=`translateX(${-90*q}px)`});reveal('.drop-labels',p,.18,.55);break;
 case 'phone_categories':all('.chip.off').forEach((e,i)=>{e.style.setProperty('--strike',phase(p,.22+i*.16,.48+i*.16));e.classList.toggle('done',p>.55)});reveal('.phone-caption',p,.55,.78,-24);break;
 case 'compare':reveal('.doc-card:first-child',p,0,.2);reveal('.doc-card:first-child .doc-entry',p,.08,.29);reveal('.comparison-line',p,.29,.43,0);reveal('.doc-card:last-child',p,.43,.62);reveal('.doc-card:last-child .doc-entry',p,.56,.78);break;
 case 'deadline':reveal('.cash',p,0,.24);reveal('.big-date',p,.34,.61);one('.deadline-tick i').style.left=`calc(${phase(p,.18,.68)*100}% - ${27*phase(p,.18,.68)}px)`;reveal('.stamp',p,.60,.83);break;
 case 'notice_full':moveTimeline(0,0,p);reveal('.notice-full-layout .notice-label',p,.57,.82,-24);break;
 case 'notice_new':moveNotice(p,-210,-280,32,80,0,1);reveal('.notice-label',p,.46,.65);reveal('.notice-detail',p,.62,.83);break;
 case 'notice_all':moveNotice(p,-280,-355,32,78,1,2);reveal('.notice-label',p,.46,.65);reveal('.notice-detail',p,.62,.83);break;
 case 'notice_rights':moveNotice(p,-355,-429,31,40,2,2);reveal('.balance span:first-child',p,.42,.62);reveal('.balance span:last-child',p,.63,.83);break;
 case 'notice_limit':moveNotice(p,-429,-465,29,78,2,2);reveal('.notice-label',p,.42,.65);reveal('.notice-detail',p,.68,.87);break;
 case 'counter':{const q=phase(p,.16,.77);one('.selection-frame').style.transform=`translateX(${354*q}px)`;all('.counter-posters .play').forEach((e,i)=>e.style.transform=`scale(${1+.08*(i===1?q:1-q)})`);reveal('.counter .subline',p,.58,.82);break}
 case 'quality':{all('.quality-row .minus').forEach((e,i)=>{const q=phase(p,.08+i*.22,.36+i*.22);e.style.transform=`translateX(${-75*q}px)`;e.style.opacity=1-q});const q=phase(p,.28,.65);one('.reward-chip').style.transform=`translateX(${-175*q}px)`;one('.reward-chip').style.opacity=1-q;reveal('.not-equal',p,.6,.77);reveal('.quality-conclusion',p,.74,.9);break}
 case 'return':reveal('.return .photo-shell',p,0,.15);reveal('.return .big-date',p,.23,.4);reveal('.check:first-child',p,.43,.62);reveal('.check:last-child',p,.69,.9);break;
 }
}
function moveTimeline(from,to,p){const q=phase(p,.12,.47),pos=from+(to-from)*q;const nodes=all('.timeline .node');nodes.forEach((e,i)=>e.classList.toggle('active',i===(q<.5?from:to)));one('.travel-dot').style.left=`${15+35*pos}%`}
function moveNotice(p,from,to,focusTop,focusHeight,nodeFrom,nodeTo){const q=phase(p,.12,.47);one('.notice-scroll').style.top=`${from+(to-from)*q}px`;const f=one('.focus-mark');f.style.top=`${136+focusTop}px`;f.style.height=`${focusHeight}px`;f.style.opacity=phase(p,.3,.52);moveTimeline(nodeFrom,nodeTo,p)}
function render(b,p=1){document.querySelector('#stage').innerHTML=`<div class="topline"><span>${tr('热点响应 / 短剧治理','Current affairs / Microdramas')}</span><span>${b.scene.slice(1)} / 7</span></div><div class="scene-rule" style="--progress:${Number(b.scene.slice(1))/7*100}%"></div><h1 data-check="headline">${b[lang][0]}</h1><div class="identity" data-check="identity">${b.identity[en()?1:0]}</div><main class="content" data-check="content">${content(b)}</main><footer class="source" data-check="source">${sources(b)}${b.kind==='return'?`<div class="narration-credit">${tr('AI配音','AI narration')}</div>`:''}</footer>`;motion(b,p);document.body.dataset.beat=b.id;document.body.dataset.scene=b.scene;return {beat:b.id,scene:b.scene,progress:p,lang}}
window.seek=(input,progress=1)=>{if(typeof input==='string'){const b=BEATS.find(b=>b.id===input);if(!b)throw Error('Unknown beat '+input);return render(b,Math.max(0,Math.min(1,progress)))}if(typeof input==='object'&&input.beat){if(input.lang){lang=input.lang;document.body.className=lang}return window.seek(input.beat,input.progress??1)}const seconds=Number(input);const b=BEATS.find(b=>seconds>=b.at&&seconds<b.at+b.duration)||BEATS[seconds<0?0:BEATS.length-1];return render(b,Math.max(0,Math.min(1,(seconds-b.at)/b.duration)))};
window.designBeats=BEATS;
window.setTimeline=(rows)=>{for(const row of rows){const b=BEATS.find(b=>b.id===row.id);if(!b)throw Error('Unknown beat '+row.id);if(!Number.isFinite(row.start)||!Number.isFinite(row.duration)||row.duration<=0)throw Error('Invalid timing');b.at=row.start;b.duration=row.duration}};
window.designReady=document.fonts.ready.then(()=>window.seek(params.get('beat')||document.body.dataset.defaultBeat||'l01'));
"""


def build() -> None:
    SCENES.mkdir(parents=True, exist_ok=True)
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    colors = ";".join(f"--{k}:{v}" for k, v in TOKENS["color"].items() if isinstance(v, str))
    css = CSS.replace("__COLORS__", colors)
    for weight in (400, 500, 700):
        css = css.replace(f"__FONT{weight}__", relative(ROOT / ".cache/fonts" / TOKENS["font"]["files"][str(weight)]))
    (SCENES / "design.css").write_text(css, encoding="utf-8")
    assets = dict(meeting=relative(SOURCE / "01_recommendation/nrta_governance.png"), notice=relative(SOURCE / "02_cash_rewards/hongguo_notice.png"))
    js = JS.replace("__BEATS__", json.dumps(BEATS, ensure_ascii=False)).replace("__ASSETS__", json.dumps(assets))
    (SCENES / "design.js").write_text(js, encoding="utf-8")
    (SCENES / "motion_plan.json").write_text(json.dumps(dict(revision="visual_r02", adopted=["V01", "V02", "V03"], provisional_timing=True, no_video_rendered=True, beats=MOTION_PLAN), ensure_ascii=False, indent=2), encoding="utf-8")
    for scene in ["index", "s1", "s2", "s3", "s4", "s5", "s6", "s7"]:
        default = next((b["id"] for b in BEATS if b["scene"] == scene), "l01")
        (SCENES / f"{scene}.html").write_text(f'<!doctype html>\n<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=1080,initial-scale=1"><title>短剧治理 · {scene} · Design r02</title><link rel="stylesheet" href="design.css"><body data-default-beat="{default}"><div id="stage"></div><script src="design.js"></script></body></html>\n', encoding="utf-8")
    (SCENES / "design_manifest.json").write_text(json.dumps(dict(schema_version=1, role="visual_author", status="static_design_candidate", resolution=[1080, 1920], subtitle_band_top=1600, timing="Provisional design timings; replace via window.setTimeline after approved audio", deterministic_api=["seek(seconds)", "seek('lNN', progress)", "seek({beat:'lNN',lang:'zh'|'en',progress:0..1})", "setTimeline([{id:'lNN',start:seconds,duration:seconds}])"], boundaries=["No audio generation", "No AI images", "No video rendering or animation recording", "No original news footage available", "Phone screens are mechanism illustrations, never app test results", "No independent review or dynamic pass asserted"], beats=BEATS, source_assets=assets), ensure_ascii=False, indent=2), encoding="utf-8")


def render_previews(beat_ids: list[str] | None = None) -> None:
    from PIL import Image, ImageDraw, ImageFont
    from playwright.sync_api import sync_playwright

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_: object) -> None:
            pass

    handler = functools.partial(QuietHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/" + EPISODE.relative_to(ROOT).as_posix() + "/scenes/index.html"
    selected = set(beat_ids) if beat_ids else {b["id"] for b in BEATS}
    previous = json.loads((PREVIEWS / "author_checks.json").read_text(encoding="utf-8")) if beat_ids else None
    checks = [row for row in previous["generated_images"] if row["beat"] not in selected] if previous else []
    (PREVIEWS / "motion_samples").mkdir(exist_ok=True)
    with sync_playwright() as p:
        shell_candidates = sorted((Path(os.environ["LOCALAPPDATA"]) / "ms-playwright").glob("chromium_headless_shell-*/chrome-headless-shell-win64/chrome-headless-shell.exe"))
        browser = p.chromium.launch(headless=True, executable_path=str(shell_candidates[-1]) if shell_candidates else None)
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        for lang in ("zh", "en"):
            page.goto(base + f"?lang={lang}", wait_until="networkidle")
            page.evaluate("window.designReady")
            for beat in BEATS:
                if beat["id"] not in selected:
                    continue
                for progress in (0.1, 0.5, 0.9, 1.0):
                    page.evaluate("v=>window.seek(v[0],v[1])", [beat["id"], progress])
                    page.evaluate("document.fonts.ready")
                    issues = page.evaluate("""()=>{const bad=[];for(const e of document.querySelectorAll('[data-check]')){let r=e.getBoundingClientRect();if(r.left<60||r.right>1020||r.bottom>1600)bad.push(e.dataset.check+': outside safe area');if(e.scrollWidth>e.clientWidth+2||e.scrollHeight>e.clientHeight+2)bad.push(e.dataset.check+': overflow')}for(const e of document.querySelectorAll('.phone-caption,.notice-label,.notice-detail,.check,.source,.identity,h1')){if(e.scrollWidth>e.clientWidth+2)bad.push(e.className+': horizontal text overflow')}if(!document.fonts.check('700 72px MiSans'))bad.push('MiSans unavailable');return bad}""")
                    target = PREVIEWS / (f"{beat['id']}.{lang}.png" if progress == 1 else f"motion_samples/{beat['id']}.{lang}.p{int(progress*100):02}.png")
                    page.screenshot(path=str(target))
                    checks.append(dict(beat=beat["id"], scene=beat["scene"], lang=lang, progress=progress, image=target.relative_to(PREVIEWS).as_posix(), resolution=[1080, 1920], geometry_issues=issues, sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
                    print(f"{target.relative_to(PREVIEWS)}: {issues or 'geometry clean'}", flush=True)
        browser.close()
    server.shutdown()
    font = ImageFont.truetype(str(ROOT / ".cache/fonts/misans/MiSans-Regular.ttf"), 24)
    for lang in ("zh", "en"):
        sheet = Image.new("RGB", (5 * 240, 3 * 464), TOKENS["color"]["bg"])
        draw = ImageDraw.Draw(sheet)
        for i, beat in enumerate(BEATS):
            thumb = Image.open(PREVIEWS / f"{beat['id']}.{lang}.png").convert("RGB").resize((225, 400))
            x, y = i % 5 * 240 + 7, i // 5 * 464 + 40
            sheet.paste(thumb, (x, y))
            draw.text((x, y - 32), f"{beat['scene']} / {beat['id']} · {lang}", fill=TOKENS["color"]["ink"], font=font)
        sheet.save(PREVIEWS / f"contact_sheet.{lang}.jpg", quality=94)
        for group in range(3):
            if not any(b["id"] in selected for b in BEATS[group * 5:(group + 1) * 5]):
                continue
            sheet = Image.new("RGB", (900, 5 * 565), TOKENS["color"]["bg"])
            draw = ImageDraw.Draw(sheet)
            for row, beat in enumerate(BEATS[group * 5:(group + 1) * 5]):
                for col, progress in enumerate((10, 50, 90)):
                    thumb = Image.open(PREVIEWS / f"motion_samples/{beat['id']}.{lang}.p{progress}.png").convert("RGB").resize((280, 498))
                    x, y = col * 300 + 10, row * 565 + 40
                    sheet.paste(thumb, (x, y))
                    draw.text((x, y - 32), f"{beat['id']} · {lang} · {progress}%", fill=TOKENS["color"]["ink"], font=font)
            sheet.save(PREVIEWS / f"motion_samples/contact_{group+1}.{lang}.jpg", quality=96)
    report = dict(type="author_static_geometry_check", independent_review=False, dynamic_review=False, generated_images=checks, limitations=["Static samples only, no video or audio rendered", "Notice window uses deterministic progress-driven vertical shifts", "Dates in timeline are design labels; approved audio timing is not yet attached", "Document screenshot text remains original Chinese in both languages; English summary labels accompany it"], failures=[c for c in checks if c["geometry_issues"]])
    (PREVIEWS / "author_checks.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--beats", nargs="+", choices=[b["id"] for b in BEATS])
    args = parser.parse_args()
    build()
    if args.render:
        render_previews(args.beats)
