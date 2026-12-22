---
worker_id: v2_bathymetry
stage: research
role: researcher
angle: official-bathymetry
status: complete
blockers: []
confidence: high
---

# 挑战者深渊区域地形栅格准备证据

已从 NOAA/NCEI 官方服务取得可商用的 ETOPO 2022 地形导出，未生成音视频。入口与许可核查日为 2026-12-06，状态入口为 `prepared.json`。

| 项目 | 实际结果 |
|---|---|
| 产品 | ETOPO 2022 v1，15角秒 Ice Surface elevation；本区不涉及冰盖 |
| 服务 | `DEM_mosaics/DEM_all/ImageServer`，不是不存在的 `ETOPO_2022/ImageServer` |
| 数据选择 | NOAA Grid Extract 的公开 `datasets.json` 给出上述端点与 `Name='ETOPO_2022_v1_15s_surface_elev'`；查询确认 OBJECTID=2527、产品格距15角秒 |
| 输出 | F32单波段GeoTIFF，360列×240行，332881字节 |
| 实际边界 | 西141.5°、东143°、南10.8°、北11.8°；TIFF tiepoint及pixel scale与导出响应一致 |
| 坐标 | EPSG:4326；数组行由北到南、列由西到东；JSON附显式像元中心经纬度 |
| 高程 | 米、向上为正；EGM2008高程基准，近似平均海平面；全部86400格为有限负值，无空洞 |
| 栅格极值 | 最低−10581.1337890625m；最高−2845.00048828125m |
| 最低样本中心 | 142.43541666666667°E、11.35625°N |
| 格距 | 经/纬15角秒；中心处约东454.84m、北463.83m，格距不等于测量精度 |
| 原始SHA256 | `ab15902da04a8b68074982c94151749e7e7086efdc8bfed4127873d4235fa94b` |
| 数组 | `grid_native15s.json`保留全部输出值；`grid_mesh30s.json`每隔一行一列抽样为180×120；`grid_mesh_metric.json`提供近似本地米制XY，Z不变 |
| 本地验证 | `python .../bathymetry/verify.py`通过，结果见`verification.json`；未安装新依赖，使用既有NumPy/Pillow |

**使用边界**：这是官方综合地形栅格，能作为区域三维地形的真实数据依据；不能称本项目采得的原始声呐点云、完整实测覆盖或全海深精测。显示点阵时称“由地形栅格派生的点阵”。导出最低样本约10.58km，不能将它改成10935m；10.935km极值须另用原测深研究与误差说明。未提取逐像元Source ID，也未与原始NetCDF逐值交叉核对。文件名中的native15s只表示按产品标称原生格距导出，不构成独立精度保证。

三维几何默认纵向不夸大，明确按米制建立XY/Z；若另设纵向夸大需标倍数。色彩、照明、点阵显现和网格建构均为可视化表现，不能包装为真实海底可见光外观或实时声呐处理实录。没有从AI概念图反推地形。

许可和来源：

- [NOAA产品页](https://www.ncei.noaa.gov/products/etopo-global-relief-model)列出 ETOPO 2022、15角秒产品与正式引用 DOI `10.25921/fd45-gt74`。
- [官方用户指南](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/docs/1.2%20ETOPO%202022%20User%20Guide.pdf)第2.1节说明WGS84经纬度、EGM2008基准米；第4节明确私人、学术、商业用途均可免费使用；第6节说明综合海底地形的精度限制。
- [官方Grid Extract数据配置](https://www.ncei.noaa.gov/maps/grid-extract/js/app/datasets.json)已原样保存为`official_grid_extract_datasets.json`；服务描述、选中产品、导出响应、完整公开请求与结果分别保存，见同目录JSON。

失败候选精确记录在`prepared.json`：候选ETOPO_2022专用ImageServer返回HTTP200但JSON内部404；官方THREDDS ASCII坐标子集返回500错误页、DAS返回503维护页，均未接纳为数据。成功取得的是上述DEM_all官方公开导出。THREDDS目录描述含旧ETOPO1模板文字，未将该模板当作ETOPO2022的许可或基准依据。

原始二进制在本期`assets/references/bathymetry_v2/`，已由本期`.gitignore`忽略。四项共用收尾检查已运行：MCP一致、8项技能检查、目录11组260源编号连续、followup本子任务无待收尾；后者仍提示其他会话历史待补及父会话284进行中，未擅改。
