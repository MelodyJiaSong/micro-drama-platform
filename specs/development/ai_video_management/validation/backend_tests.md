# 管理应用后端验证

以[应用规格](../final_specs/spec.md)及[项目入口](../../../../projects/ai_video_management/README.md)为准。在项目目录用项目 Python 执行 `python -m pytest tests/` 或选取本次修改涉及的测试。接口定义见 [apps/api/routes](../../../../projects/ai_video_management/apps/api/routes/)。只有隔离的临时剧、下载目录和服务替身可以写入。不要在真实剧中验证破坏性操作。

## 文件边界

按 [公开根](../../../../projects/ai_video_management/libs/common/exposed_roots.py)、[扩展名和排除项](../../../../projects/ai_video_management/libs/common/exposed_tree.py) 与 [路径解析](../../../../projects/ai_video_management/libs/common/safe_resolve.py) 核对以下组别。入口从有效项目子目录解析到正确仓库，未知根或非法路径不读取其他仓库。不能执行的平台项单列原因。
| Group | Severity if fails |
|---|---|
| 1.1 happy paths | `blocker` |
| 1.2 `..` traversal | `critical` (sandbox escape) |
| 1.3 percent-encoded traversal | `critical` |
| 1.4 ADS / colons | `critical` |
| 1.5 Windows reserved names | `critical` (Windows host canonical) |
| 1.6 8.3 short names | `critical` |
| 1.7 Vite CVE-2025-62522 + NUL byte + colon | `critical` |
| 1.8 POSIX symlink | `blocker` (skipped on Windows — see § Cross-platform skip) |
| 1.9 Windows junction | `blocker` (skipped on POSIX) |
| 1.10 outside-tree single-None | `critical` (existence-oracle gap) |
| 1.11 mixed slashes | `critical` |
| 1.12 empty/control input | `blocker` |
| 1.13 absolute paths | `critical` |

## 变更对应的测试

文件名均相对于[项目测试目录](../../../../projects/ai_video_management/tests/)。

| 检查范围 | 现有入口 | 回归重点 |
|---|---|---|
| 启动与路由 | `test_boot_smoke.py`、`test_runtime_port.py`、`test_spa_deeplink.py`、`test_spa_bundle_cache.py` | 本机端口、深链、静态资源版本、已撤销路由不可用且不创建库 |
| 读写与来源 | `test_sandbox_ai_videos_only.py`、`test_api_security_three_shapes.py`、`test_api_write_origin_guard.py` | 文件公开范围、对每个写入接口检查来源、越界无副作用。详见[安全验证](security.md) |
| 左栏 | `test_tree_lazy.py`、`test_tree_obsolete.py`、`test_tree_walker_consumer_walk.py`、`test_file_events.py` | 首页索引、按剧读取、按需展开、过时标记、事件刷新及深链接 |
| 资产身份与显式复用 | `test_asset_navigation.py`、`test_tree_scene_key_labels.py`、`test_series_shared_library.py`、`test_series_shared_asset_import.py` | 依剧登记，明确归属。损坏的审看资料不能改变资产入口。复用登记与物理同名记录冲突时只读索引，失效可查 |
| 逐集与逐镜 | `test_episode_workflow.py`、`test_downloads_import_shots.py`、`test_downloads_import_id_token_boundary.py` | 只允许当前版本的故事保存。完整键、登记来源、试拍与正式输入不跨场、不跨剧。下载歧义不移动 |
| 媒体 | `test_media_purge_deleted.py`、`test_media_glb_preview.py`、`test_character_video_path_guard.py`、`test_character_reel.py` | 回收站范围、模型和人物资料边界、读写隔离 |
| 全局来源 | `test_global_workflow.py`、`test_request_log_api.py` | 编号、脱敏、范围、审计日志分页及只读，源不可读时明确报告 |
| 取材与审查 | `test_game_capture.py`、`test_process_qc.py`、`test_review_run_api.py`、`test_video_review.py` | 隔离取材登记、审批主体、审查依据、版本失效和生成清单的授权边界 |

## 结果判定

对每次读写记录请求、结果和目标范围。前后比较文件摘要，检查错误时原件与审计保持不变。接口注册、返回结构、调用者读取和实际渲染分别核对。复用、登记、路径及服务调用的模拟数据应符合当前 Schema。平台跳过、缺少真实浏览器、未测试的外部服务分别说明。
