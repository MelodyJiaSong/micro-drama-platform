# 即梦非声音 API 接续

生成后端统一由 `C:/workspace/media_generation_service` 管理；本仓库只使用 HTTP 客户端。此页只记录图片、视频、数字人与动作模仿 的非声音任务。配音、音乐、音效、视频原声及音频预览不在此入口处理，统一走媒体生成服务。

## 入口与边界

即梦 Agent 文字任务及 harness 已按用户要求移除（follow-up 414）。故事推演、文字分镜、资产文字设计及语义检查由当前 Kimi/Codex 会话按现有技能处理；格式、引用、连续性等可确定检查使用本地工具。需要独立审稿时继续使用规定的独立上下文，不调用外部 Agent 文字接口，不恢复 Claude 制作或 QC 入口。历史审计保留，不从旧记录恢复调用。

- Python：`tools.jimeng_api.py:JimengAPI`
- CLI：`tools/jimeng.py`
- 登录：`python tools/jimeng_session.py login`
- 能力以当前服务返回为准；网页配置存在不等于参数已封装或组合已验收。

新任务使用独立 `target`。先 `prepare` 检查参数，再按实际授权提交一次，最后用原 ID 查询、下载。提交超时、结果未知或下载失败都不是重新提交的理由。

```python
from pathlib import Path
from tools.jimeng_api import JimengAPI

api = JimengAPI(Path('.audit/service_requests/my_jimeng_task/result.json'))
request = api.prepare('image', text='一只坐在窗边的橘猫', ratio='16:9', resolution='2k', quality='medium', count=1)
result = api.submit('image', request, authorization='填写实际用户授权说明')
result = api.query(result['submit_id'], wait_s=600, download=True)
```

## 非声音模式

| 模式 | 当前输入 | 边界 |
|---|---|---|
| `image` | `text`, `ratio`, `resolution`, `quality`, `count`, `seed`, `negative_prompt` | 图片任务现行出图规则仍优先于本入口 |
| `video` | `text`, `duration_s`, `ratio`, `seed` | 扣积分视频须用户明确授权；出片清单与参考规则不变 |
| `avatar` | `image`、已有 `audio`、`text`、`seed` | 只使用已有音频，不在本模式合成声音 |
| `action` | `image`, `template_id`, `duration_s`, `seed` | 模板与时长须匹配 |

素材串联只传服务端已存在的素材标识，不上传第三方秘密或许可未确认的媒体。所有外部调用按归属写 RequestLog；Cookie、签名和令牌不进入仓库或日志。

会话失效时由用户在正常浏览器完成登录或验证，不绕过验证、不读取日常浏览器数据库。接口变更后重新核对配置、计费和真实回执，不从历史记录推断当前所有模型与选项仍可用。
