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
TOKENS = json.loads((ROOT / "edu_videos/_shared/design/tokens.json").read_text(encoding="utf-8"))


def relative(path: Path) -> str:
    return os.path.relpath(path, SCENES).replace("\\", "/")


BEATS = [
    dict(id="l01", scene="s1", kind="meeting", at=0, duration=5, zh=["短剧治理再部署", "2026年12月1日", "国家广播电视总局"], en=["Microdrama rules", "1 December 2026", "China’s broadcasting regulator"], identity=["真实会议照片", "Real meeting photograph"]),
    dict(id="l02", scene="s1", kind="phone_intro", at=5, duration=4, zh=["哪些剧更容易被看见", "首页 → 搜索 → 分类"], en=["Which stories get seen?", "Home → Search → Categories"], identity=["机制示意 · 非平台实测", "Mechanism illustration · Not an app test"]),
    dict(id="l03", scene="s2", kind="phone_home", at=9, duration=6, zh=["同质套路降低占比", "降低占比 ≠ 全部禁播"], en=["Less repetitive content", "Lower share ≠ blanket ban"], identity=["文件要求 × 机制示意", "Policy requirement × Mechanism illustration"]),
    dict(id="l04", scene="s2", kind="phone_search", at=15, duration=6, zh=["额外优先撤下来", "推荐加权", "搜索优先", "作品仍保留"], en=["Remove the extra priority", "Recommendation boost", "Search priority", "Works remain available"], identity=["机制示意 · 非平台实测", "Mechanism illustration · Not an app test"]),
    dict(id="l05", scene="s2", kind="phone_categories", at=21, duration=5, zh=["分类也在范围内", "指定同质关键词", "其他分类保留"], en=["Categories are covered too", "Named repetitive keywords", "Other categories remain"], identity=["机制示意 · 非平台实测", "Mechanism illustration · Not an app test"]),
    dict(id="l06", scene="s3", kind="compare", at=26, duration=8, zh=["已有治理，要求更细", "11月6日", "首页 · 榜单", "12月1日", "搜索 · 分类"], en=["Existing rules, finer detail", "6 November", "Home · Rankings", "1 December", "Search · Categories"], identity=["文件对照 · 两份原文", "Document comparison · Two notices"]),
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
"""

JS = r"""
const BEATS=__BEATS__;
const assets=__ASSETS__;
const params=new URLSearchParams(location.search);
let lang=params.get('lang')==='en'?'en':'zh';
document.body.className=lang;
const en=()=>lang==='en';
const tr=(a,b)=>en()?b:a;
const photo=()=>`<img class="photo" src="${assets.meeting}" alt="${tr('广电总局微短剧专项治理推进会原图','NRTA microdrama governance meeting photograph')}">`;
const posters=(priority=false)=>Array.from({length:4},(_,i)=>`<div class="poster"><span class="num">0${i+1}</span>${priority&&i<2?`<span class="priority">${tr('优先','Priority')}</span>`:''}</div>`).join('');
function phone(active,klass='',priority=false){return `<div class="phone ${klass}"><div class="notch"></div><div class="tabs">${[tr('首页','Home'),tr('搜索','Search'),tr('分类','Categories')].map((v,i)=>`<span class="${i===active?'active':''}">${v}</span>`).join('')}</div>${active===1?`<div class="search-box">${tr('短剧','Microdramas')}</div>`:''}<div class="art-grid">${posters(priority)}</div></div>`}
function timeline(active){return `<div class="timeline">${[tr('10月21日','21 Oct'),tr('11月1日','1 Nov'),tr('12月31日','31 Dec')].map((v,i)=>`<div class="node ${i===active?'active':''}">${v}</div>`).join('')}</div>`}
function documentView(y){return `<div class="notice-frame"><div class="notice-header"><img src="${assets.notice}" alt="${tr('红果公告标题、官方账号与2026年10月21日发布日期','Hongguo notice title, official account, publication date 21 October 2026')}"></div><div class="notice-window"><img class="notice-scroll" style="--notice-y:${y}px" src="${assets.notice}" alt="${tr('历史原公告分段视窗','Historical notice segment')}" data-base-y="${y}"></div><div class="focus-mark"></div></div>`}
function content(b){let t=b[lang];switch(b.kind){
case 'meeting':return `${photo()}<div class="date-row"><span>${t[1]}</span><span class="org">${t[2]}</span></div>`;
case 'phone_intro':return `${phone(0,'short',true)}<div class="phone-caption">${t[1]}</div>`;
case 'phone_home':return `${phone(0,'short',true)}<div class="phone-caption">${t[1]}</div>`;
case 'phone_search':return `${phone(1,'short search',true)}<div class="drop-labels"><span>${t[1]}</span><span>${t[2]}</span></div><div class="phone-caption">${t[3]}</div>`;
case 'phone_categories':return `<div class="phone short"><div class="notch"></div><div class="tabs"><span>${tr('首页','Home')}</span><span>${tr('搜索','Search')}</span><span class="active">${tr('分类','Categories')}</span></div><div class="categories-label">${t[1]}</div><div class="chips">${[tr('霸总','CEO romance'),tr('重生','Rebirth'),tr('都市','Urban'),tr('悬疑','Mystery')].map((v,i)=>`<div class="chip ${i<2?'off':''}">${v}</div>`).join('')}</div><div class="tile-lines"><i></i><i></i><i></i></div></div><div class="phone-caption">${t[2]}</div>`;
case 'compare':return `<div class="compare"><div class="doc-card"><div class="doc-date">${t[1]}</div><div class="doc-entry">${t[2]}</div><div class="doc-link">${tr('广电总局 · 2026-11-06','NRTA · 2026-11-06')}</div></div><div class="comparison-line"></div><div class="doc-card"><div class="doc-date accent">${t[3]}</div><div class="doc-entry">${t[4]}</div><div class="doc-link">${tr('广电总局 · 2026-12-01','NRTA · 2026-12-01')}</div></div></div>`;
case 'deadline':return `<div class="deadline"><div class="big-date accent">${t[2]}</div><div class="cash"><div class="cash-text">${t[1]}</div><div class="coin">¥</div></div><div class="stamp">${t[3]}</div></div>`;
case 'notice_full':return `<div class="notice-full-layout">${timeline(0)}<div class="notice-frame"><img class="notice-full" src="${assets.notice}" alt="${tr('红果2026年10月21日完整历史公告','Full historical Hongguo notice dated 21 October 2026')}"></div><div class="notice-label">${t[2]}</div></div>`;
case 'notice_new':return `${documentView(-237)}${timeline(1)}<div class="notice-label accent">${t[1]}</div><div class="notice-detail">${t[2]}</div>`;
case 'notice_all':return `${documentView(-311)}${timeline(2)}<div class="notice-label accent">${t[1]}</div><div class="notice-detail">${t[2]}</div>`;
case 'notice_rights':return `${documentView(-407)}<div class="balance"><span>${t[1]}</span><span>${t[2]}</span></div><div class="notice-detail">${t[3]}</div>`;
case 'notice_limit':return `${documentView(-442)}<div class="notice-label">${t[1]}</div><div class="notice-detail accent">${t[2]}</div>`;
case 'counter':return `<div class="counter"><div class="counter-posters"><div class="poster"><div class="play"></div></div><div class="poster"><div class="play"></div></div></div><div class="subline">${t[1]}</div></div>`;
case 'quality':return `<div class="quality-list"><div class="quality-row"><span class="minus">−</span>${t[1]}</div><div class="quality-row"><span class="minus">−</span>${t[2]}</div><div class="not-equal">≠</div><div class="quality-conclusion">${t[3]}</div></div>`;
case 'return':return `<div class="return">${photo()}<div class="big-date accent">${t[1]}</div><div class="checks"><div class="check">${t[2]}</div><div class="check">${t[3]}</div></div></div>`;
}}
function sources(b){const nrta=`<a href="https://www.nrta.gov.cn/col/col112/art/2026/art_b3d6552e972a4bdaaf1143659e9e9fd7.html">${tr('文 / 图：国家广播电视总局 · 2026-12-01','Text / photo: NRTA · 2026-12-01')}</a>`;const notice=`<a href="https://news.bjd.com.cn/2026/10/21/12003660.shtml">${tr('原公告：红果短剧官方账号 · 2026-10-21','Original notice: Hongguo official account · 2026-10-21')}<br>${tr('图片转引：京报网 · 历史资料','Image reproduced by Beijing Daily · Historical material')}</a>`;let s=b.kind.startsWith('notice')?notice:b.kind==='compare'?`${tr('文件：国家广播电视总局','Documents: NRTA')}<br>2026-11-06 / 2026-12-01`:['counter','quality'].includes(b.kind)?tr('观点与机制示意：本片整理 · 非用户调查','Editorial judgment and illustration · Not a user survey'):nrta;return s+`<div class="credit">${tr('截至2026-12-03 · 字体：MiSans','As of 2026-12-03 · Font: MiSans')}</div>`}
function render(b,p=1){document.querySelector('#stage').innerHTML=`<div class="topline"><span>${tr('热点响应 / 短剧治理','Current affairs / Microdramas')}</span><span>${b.scene.slice(1)} / 7</span></div><div class="scene-rule" style="--progress:${Number(b.scene.slice(1))/7*100}%"></div><h1 data-check="headline">${b[lang][0]}</h1><div class="identity" data-check="identity">${b.identity[en()?1:0]}</div><main class="content" data-check="content">${content(b)}</main><footer class="source" data-check="source">${sources(b)}</footer>`;const scroll=document.querySelector('.notice-scroll');if(scroll){scroll.style.top=(Number(scroll.dataset.baseY)-12*p)+'px'}if(b.kind==='phone_search'){document.querySelectorAll('.priority').forEach((e,i)=>{e.style.opacity=1-Math.max(0,Math.min(1,(p-i*.2)*2));e.style.transform=`translateY(${-18*p}px)`})}if(b.kind==='phone_categories'){document.querySelectorAll('.chip.off').forEach(e=>e.style.opacity=1-.65*p)}document.body.dataset.beat=b.id;document.body.dataset.scene=b.scene;return {beat:b.id,scene:b.scene,progress:p,lang}}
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
    for scene in ["index", "s1", "s2", "s3", "s4", "s5", "s6", "s7"]:
        default = next((b["id"] for b in BEATS if b["scene"] == scene), "l01")
        (SCENES / f"{scene}.html").write_text(f'<!doctype html>\n<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=1080,initial-scale=1"><title>短剧治理 · {scene} · Design v1</title><link rel="stylesheet" href="design.css"><body data-default-beat="{default}"><div id="stage"></div><script src="design.js"></script></body></html>\n', encoding="utf-8")
    (SCENES / "design_manifest.json").write_text(json.dumps(dict(schema_version=1, role="visual_author", status="static_design_candidate", resolution=[1080, 1920], subtitle_band_top=1600, timing="Provisional design timings; replace via window.setTimeline after approved audio", deterministic_api=["seek(seconds)", "seek('lNN', progress)", "seek({beat:'lNN',lang:'zh'|'en',progress:0..1})", "setTimeline([{id:'lNN',start:seconds,duration:seconds}])"], boundaries=["No audio generation", "No AI images", "No video rendering or animation recording", "No original news footage available", "Phone screens are mechanism illustrations, never app test results", "No independent review or dynamic pass asserted"], beats=BEATS, source_assets=assets), ensure_ascii=False, indent=2), encoding="utf-8")


def render_previews() -> None:
    from PIL import Image, ImageDraw, ImageFont
    from playwright.sync_api import sync_playwright

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_: object) -> None:
            pass

    handler = functools.partial(QuietHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/" + EPISODE.relative_to(ROOT).as_posix() + "/scenes/index.html"
    checks = []
    with sync_playwright() as p:
        shell_candidates = sorted((Path(os.environ["LOCALAPPDATA"]) / "ms-playwright").glob("chromium_headless_shell-*/chrome-headless-shell-win64/chrome-headless-shell.exe"))
        browser = p.chromium.launch(headless=True, executable_path=str(shell_candidates[-1]) if shell_candidates else None)
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        for lang in ("zh", "en"):
            page.goto(base + f"?lang={lang}", wait_until="networkidle")
            page.evaluate("window.designReady")
            for beat in BEATS:
                page.evaluate("b=>window.seek(b,1)", beat["id"])
                page.evaluate("document.fonts.ready")
                issues = page.evaluate("""()=>{const bad=[];for(const e of document.querySelectorAll('[data-check]')){let r=e.getBoundingClientRect();if(r.left<60||r.right>1020||r.bottom>1600)bad.push(e.dataset.check+': outside safe area');if(e.scrollWidth>e.clientWidth+2||e.scrollHeight>e.clientHeight+2)bad.push(e.dataset.check+': overflow')}for(const e of document.querySelectorAll('.phone-caption,.notice-label,.notice-detail,.check,.source,.identity,h1')){if(e.scrollWidth>e.clientWidth+2)bad.push(e.className+': horizontal text overflow')}if(!document.fonts.check('700 72px MiSans'))bad.push('MiSans unavailable');return bad}""")
                target = PREVIEWS / f"{beat['id']}.{lang}.png"
                page.screenshot(path=str(target))
                checks.append(dict(beat=beat["id"], scene=beat["scene"], lang=lang, image=target.name, resolution=[1080, 1920], geometry_issues=issues, sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
                print(f"{target.name}: {issues or 'geometry clean'}", flush=True)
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
    report = dict(type="author_static_geometry_check", independent_review=False, dynamic_review=False, generated_images=checks, limitations=["Static samples only, no video or audio rendered", "Notice window uses deterministic progress-driven vertical shifts", "Dates in timeline are design labels; approved audio timing is not yet attached", "Document screenshot text remains original Chinese in both languages; English summary labels accompany it"], failures=[c for c in checks if c["geometry_issues"]])
    (PREVIEWS / "author_checks.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    build()
    if args.render:
        render_previews()
