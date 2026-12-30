---
worker_id: base129
stage: 2
role: validator
level: character
work_unit_id: c6_base-01
status: complete
blockers: []
confidence: high
---

# 醉道士（酒剑仙）基准造型复核

**五项原件通过本次选包核验。** 适用范围为 J43 当前身份、基准服装及讨酒声气参考。声样含配乐，不能直接当作净对白。未审动作，未替用户签字或改登记。

2026-12-29，独立 Codex 审阅员 base129。先逐张查看登记原图并听完原始 MP3，写入同目录 `blind.md` 后才查定案与身份设定。首看记录 SHA-256 为 `288bc8b736b0f51a9f77dca16eec91242738ce82a6001afa454dc8014b6f1a06`。

## 分项结论

| 项目 | 判断 | 可复核依据 |
| --- | --- | --- |
| 定妆 | 通过 | 中年长脸，眼尾有纹，灰布高髻与散发，细长八字髭、尖长下须。正脸指纹与 J43 定案一致。 |
| 三视图与身份 | 通过 | 从左到右为正面、朝画左的侧面、背面。肩宽、腰腹厚度、袍长和髻高相称。深灰磨旧长袍、浅内领、褐腰带、绑腿、深鞋相符。暗红绳越本人左肩至左腰，仅一个带塞双节葫芦，正视画右、背视画左。侧视贴近身前，仍在左侧。 |
| 三种表情 | 通过 | 左开心，眼角收紧、颊抬嘴角扬，比定妆笑得略深。中悲伤，内眉抬起、眼缘泛红湿润、嘴角下沉。右愤怒，眉头内压、目光集中、唇抿紧。三张的发际、须形、衣领、肩绳与正脸相符。 |
| 整卡 | 通过 | 上左正侧背、上右定妆、下排开心悲伤愤怒，对应本包三个原图来源。无错人、换装、加件或次序误置。身份依据仍为 J43 正脸与三视图，原选角大版及神态页仅供审看。 |
| 声样回听 | 通过，限音色与表演参考 | 实听约 7.07 秒，前约 3 秒“我不是要钱”，稍停再说“我只想讨些酒喝”。成熟男声清楚，先辩白，后一句放轻，讨酒带点讨好，符合人物。对白有空间尾音和伴乐，后段有乐声与几下摩擦、碰响。未做 ASR。 |

声样混响、配乐与较长非对白尾段对辨认音色影响较小，对直接剪为净对白影响大。如需净声，优先另取同一声线的无配乐对白原轨。定案及角色文档均写明保留声线 A，未给 A 原声的独立摘要，本次仅确认在用声样与登记一致、听感适配，不作声纹同一性认定。旧试镜与既拍镜头的 J39 外观未纳入本次核验。

侧视两鞋轮廓重合，葫芦较正、背视略靠前。此处不影响辨认造型，精确挂位以本人左腰及正、背视为准。若需区分绳结前后层次，可另补左胯细节图。

## 证据

剧根为 `ai_videos/xianjian_retake/`。按 `_internal/asset_registry.json` 的当前设定、基准造型、`base-01` 定位。经 `tools.asset_registry.fingerprint` 核得包指纹 `985563c0fb0d0d6319ca81492359297135d9e3d8821afbcb5fd05be31a704644`。五项均归属 c6，版本 1，指针、用途、实测摘要及派生来源一致。

| 用途 | ID | 剧根相对路径 | 字节 | 实测 SHA-256 |
| --- | --- | --- | ---: | --- |
| voice | `asset_5a6a84a59a785ba5` | `2_世界观人设/characters/c6_醉道士/views/c6_醉道士_audio.mp3` | 171580 | `ee5d6f9affe083c84ecec0632c02c04f666f90e9417c51e89ccfdc1e7a118d60` |
| card | `c6_base-01_card` | `2_世界观人设/_internal/asset_library/c6/base-01/card.jpg` | 1479275 | `bd31c4205e376366bfab19c6441b5fdac5b70dc87e6d7a846ae154b010de42b6` |
| portrait | `asset_c84558a1398a8b70` | `2_世界观人设/characters/c6_醉道士/_internal/J43_selected/identity.png` | 331562 | `df0aad5ea7cc7560d1ce81d9a26bfd1de3e269dd626bcf241d71267e59dadd7b` |
| views | `asset_af5ac94abd3de855` | `2_世界观人设/characters/c6_醉道士/_internal/J43_selected/J43_views.png` | 1249375 | `4c6ff7d7af3d95fca78d77678522d5bd063844103f0ad55e81f43b82efb6c8bc` |
| expressions | `c6_base-01_expressions` | `2_世界观人设/_internal/asset_library/c6/base-01/expressions.png` | 2680987 | `1b0be7257dbcfbdaf8aaf6c0985ef4c937cf08558f096e4cd767e9f918d31d0e` |

| 定案和设定 | 审阅时文件 SHA-256 |
| --- | --- |
| `2_世界观人设/characters/c6_醉道士/_internal/J43_selected/decision.json` | `cd1fe4bfd810d48363692fb4fca7d0683f75481ef3fb2bab985e96a0d75291a8` |
| `2_世界观人设/characters/c6_醉道士/c6_醉道士.md` | `28721f8c7edbe8e7ff12fbfb3c06aaf33774f92ec7a326ee809c1327d1f12006` |
| `README.md`（资产验收、选角与声线） | `ebe59ec7f06933d490221024f1193fd4e584c0de5c36ddd9f242e37429a57674` |

复核时 `python tools/char_assets.py status xianjian_retake --only c6_base-01` 返回 1，登记仍缺身份、三表情及声样回听三项验收记录。本报告提供这三项的独立证据，不代表登记已经完成。
