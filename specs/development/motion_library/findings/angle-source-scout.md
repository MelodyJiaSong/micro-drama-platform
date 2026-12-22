---
worker_id: researcher-01-source-scout
stage: 3
role: researcher
angle: source-scout
status: complete
blockers: []
confidence: medium
---

## What this angle covers

先用 WebSearch 定位 [Commons 武术视频分类](https://commons.wikimedia.org/wiki/Category:Videos_of_martial_arts)，再用 FetchURL 逐页核验 File 页面、原始页面 wikitext 与 MediaWiki API。以下来源均有“Original file”公开下载入口；未采用 YouTube，也未把既有的 Weng Chun Throw Combinations.ogv、Beijing Wushu Team - 2012 Tour.ogv 计入新发现。动作覆盖仅按页面标题/描述预估；**所有素材均未播放，全身可见性、镜头稳定度均为“待画面检查”**。

## Key findings

| 具体候选 File 页 | 可能覆盖的动作类别 | 时长 / 分辨率 | 作者；来源；许可 |
|---|---|---|---|
| [Alex Chui Quan - drunken form.webm](https://commons.wikimedia.org/wiki/File:Alex_Chui_Quan_-_drunken_form.webm) | 拳/掌、步法/转身、闪避 | 1:42 / 1920×1080 | TMDNE；赛事录像、区域教练授权；CC BY-SA 3.0 |
| [Baal Emir Karate.ogv](https://commons.wikimedia.org/wiki/File:Baal_Emir_Karate.ogv) | 拳/掌、腿法、格挡/闪避、步法 | 3:54 / 640×360 | BaalEmir；自制；CC BY-SA 4.0 |
| [Heian Godan.ogv](https://commons.wikimedia.org/wiki/File:Heian_Godan.ogv) | 拳/掌、格挡、步法/转身 | 3:59 / 720×404 | ColoradoKarateClub；blip.tv 转引；CC BY 2.0 |
| [Kihon for the 6th kyu test.ogv](https://commons.wikimedia.org/wiki/File:Kihon_for_the_6th_kyu_test.ogv) | 拳/掌、腿法、格挡、步法 | 3:51 / 720×412 | ColoradoKarateClub；blip.tv 转引；CC BY 2.0 |
| [Wushu Basics.ogv](https://commons.wikimedia.org/wiki/File:Wushu_Basics.ogv) | 拳/掌、腿法、步法/转身 | 2:58 / 640×480 | Atoomenergie；自制；CC BY-SA 3.0 |
| [TPowell tricking.ogv](https://commons.wikimedia.org/wiki/File:TPowell_tricking.ogv) | 翻腾、腿法、转身 | 7 秒 / 1280×720 | Kixxx；自制；CC0 1.0 |
| [Carole Bo Ram Autret en Quan Khi Dao.ogv](https://commons.wikimedia.org/wiki/File:Carole_Bo_Ram_Autret_en_Quan_Khi_Dao.ogv) | 器械（单扇）、步法/转身 | 36 秒 / 1280×720 | Philippe Saget；自制；CC BY-SA 3.0 |
| [Chen Taiji Push Hands 2.ogv](https://commons.wikimedia.org/wiki/File:Chen_Taiji_Push_Hands_2.ogv) | 双人配合、化劲/格挡、绊摔 | 4.1 秒 / 720×480 | Davidmoerike；自制；CC BY-SA 3.0（多许可） |
| [20150412 French Chanbara Championship 01.webm](https://commons.wikimedia.org/wiki/File:20150412_French_Chanbara_Championship_01.webm) | 器械（Chanbara）、双人配合、格挡/闪避 | 21 秒 / 1920×1080 | Pierre-Yves Beaudouin；自制；CC BY-SA 4.0 |
| [Judo-Tokyo-2016-10-1.webm](https://commons.wikimedia.org/wiki/File:Judo-Tokyo-2016-10-1.webm) | 双人配合、摔投、倒地/起身 | 30 秒 / 1920×1080 | Nesnad；自制；CC BY-SA 4.0（多许可） |
| [C-Regional-Roda-Baden-Aargau.ogv](https://commons.wikimedia.org/wiki/File:C-Regional-Roda-Baden-Aargau.ogv) | 腿法、步法/转身、双人配合、翻腾 | 6:40 / 720×480 | David Moerike；自制；CC BY 2.5（页面另列多许可） |
| [Kung fu at Haikou People's Park.ogv](https://commons.wikimedia.org/wiki/File:Kung_fu_at_Haikou_People%27s_Park.ogv) | 拳/掌、步法/转身 | 5 秒 / 720×480 | Anna Frodesiak；自制；CC0 1.0 |

这 12 个新候选覆盖八类需求；1080p 的醉拳、Chanbara、柔道及 720p 的 tricking、单扇可优先做画面 QC。长片是切片来源而非独立动作段，不能把同片多个切点冒充多个独立来源。

## Implications for the spec

首批 24 段应在观看后按原子动作切分，并记录起止时间、人数、器械、遮挡、全身性与稳定性；候选数不等于合格段数。每段保留 File 页、原始文件 URL、作者、来源、许可、获取日期及改编说明；多许可和署名/相同方式共享要求需随资产传递。

批量补元数据可请求 `https://commons.wikimedia.org/w/api.php`，参数用 `action=query&format=json&formatversion=2&prop=imageinfo&iiprop=url|size|mime|extmetadata`，并以 `titles=File:A|File:B` 合并多个标题；加 `iiextmetadatafilter=Artist|Credit|LicenseShortName|LicenseUrl|ImageDescription` 限制字段。解析 `duration/width/height/size/mime/url/descriptionurl/extmetadata`，保存原始响应与查询时间。API 的许可字段可能只显示多许可中的一项，仍须回查 File 页。本次只查询元数据，未下载。

## Open questions or not researched

未观看画面，动作是否实际出现、起止点、帧率、遮挡与重建适用性均未验证；未运行 toyxyz_RGBMocap。倒地/起身和翻腾的明确短段仍偏少，需定向补源；24 段的类别配额、去重规则与最终许可复核尚待后续阶段完成。
