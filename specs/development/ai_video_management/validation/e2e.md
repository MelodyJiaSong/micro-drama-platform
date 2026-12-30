# 管理站浏览器回归

[Playwright 配置](../../../../projects/ai_video_management/apps/ui/e2e/playwright.config.ts)定义两个运行入口。生产模式默认访问 `http://127.0.0.1:8766`，开发模式访问 `http://127.0.0.1:5174` 并经过 Vite 代理。按[项目运行说明](../../../../projects/ai_video_management/README.md#run)确认服务，避免重启正在使用的实例。在 `projects/ai_video_management/apps/ui/` 中执行 `npm run test:e2e`。局部回归可传文件名以及 `--project=prod-mode` 或 `--project=dev-mode`。报告中分开记录两个入口。

## 现有用例

| [用例文件](../../../../projects/ai_video_management/apps/ui/e2e/) | 观察点 |
|---|---|
| `golden_path.spec.ts` | 首屏、导航展开折叠、来源检查、路径限制与临时页面归属 |
| `lazy_tree.spec.ts` | 首页索引、目标剧分支、子目录和刷新请求 |
| `global_workflow.spec.ts` | 分类、来源选中、脱敏、目录不可用时的六模块导航 |
| `episode_workflow.spec.ts` | 剧内工作流、独立调研与资产入口、全局知识、分集定位及返回 |
| `episode_scenes.spec.ts` | 同号不同场的镜头、刷新和正式输入定位 |
| `reader_links.spec.ts` | 目录延迟时已加载文档的相对图片、解码和失效链接 |
| `request_logs.spec.ts` | 按范围只读检查完整日志 |
| `eval_suite.spec.ts` | 用例和运行分开、证据、版本、布局及历史记录 |

## 资产回归

按 [FR-111](../final_specs/spec.md#fr-111) 在测试剧选择地点、实例、房间和机位，往返并刷新。核对单一选中项、面包屑、下载所属实例及内容摘要。切到人物后分别直接打开两个造型，检查缺件、声样和版本。模拟卡片错误及未登记剧，按[行为场景](bdd_scenarios.md)验证隔离。

把控制台错误、未匹配请求、脚本和样式加载失败与测试超时分开记录。检查可解码的页面结果及下载文件，不能只验 HTTP 状态。模拟页面与真实剧只读走查分别记录。写入只用临时目录与受控替身，测试不触发外部生成。
