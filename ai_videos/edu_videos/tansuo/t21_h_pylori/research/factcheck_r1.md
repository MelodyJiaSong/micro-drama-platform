---
worker_id: t21-medical-factcheck-r1
stage: 3
role: researcher
angle: medical-factcheck
status: complete
blockers: []
confidence: high
---
# t21 独立医学事实核查 r1

verdict: **pass_with_changes**

仅核查研究档案，未审讲稿或画面。未发现 critical / major 问题或明确医学事实错误。三项 minor 已由作者按建议修正；修正后的讲稿仍须按句核查。

## 核查时材料指纹

- `research/dossier.md`: `dda9588834d4d18965dbf517d5c25bb1808165502d907c711a90c95dd3fb19eb`
- `research/angles/biology.md`: `02bd6018048b124017ff13799d61c78a3eb1e9ea8e734a9288f182b7ac0a4761`
- `research/angles/diseases.md`: `dfb6013414b5a0b4b0ed17d5fa8351e4b8530a471303c7dc8c92ed6745c15c56`
- `research/angles/diagnosis.md`: `19c6a1e23d547ffa5a5c668524e1a1eea1967ff11eb068a694dc6bd695bf59a9`
- `research/angles/treatment.md`: `9a63d98ae4c3edb6d486b86dd2f873b0af47621dfe46bf6d2bbf447d4c1dd34c`

## minor 1：铋剂颜色反应缺直接来源

- 原句：`diseases.md` D06“铋剂也可能使大便或舌面发黑”。
- 类型：证据不足，不是事实错误。
- 证据：[MedlinePlus: Bismuth subsalicylate](https://medlineplus.gov/druginfo/meds/a607040.html)；[DailyMed 药品标签](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=252b143f-eee8-f407-e063-6394a90a0a08)。
- 处理：D06 已补 MedlinePlus 直接来源，保留“黑便也可能是出血，应联系医生判断”。

## minor 2：“尿素酶只改变局部环境”过于绝对

- 原句：`biology.md` B03 标题。
- 类型：表述风险。“只改变”可能掩盖尿素酶其他生物学作用。
- 证据：[NCI](https://www.cancer.gov/about-cancer/causes-prevention/risk/infectious-agents/h-pylori-fact-sheet)支持局部中和而非整个胃；[Reyes 2023 §3.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10220541/)记载尿素酶的其他致病作用。
- 处理：改为“尿素酶在细菌周围形成局部保护，不会中和整个胃”；本期不展开其他毒力作用。

## minor 3：ACG 推荐需限定初治与经治

- 原句：`treatment.md` M03“ACG 2024 在药敏未知时优先十四天优化铋剂四联”。
- 类型：表述风险。对经治患者还需考虑既往是否用过优化铋剂四联。
- 证据：[ACG 2024](https://pubmed.ncbi.nlm.nih.gov/39626064/)。
- 处理：已明确“初治患者药敏未知时优先；经治患者结合既往方案”。

## 已核实的关键边界

- 胃黏液—碳酸氢盐屏障形成 pH 梯度；细菌主要位于黏液层并靠近、黏附上皮。约 3 × 0.5 µm、一端 4–6 根鞭毛与所引论文一致。来源：[Forssell](https://pubmed.ncbi.nlm.nih.gov/3072665/)、[NCI](https://www.cancer.gov/about-cancer/causes-prevention/risk/infectious-agents/h-pylori-fact-sheet)、[PMC8567857](https://pmc.ncbi.nlm.nih.gov/articles/PMC8567857/)。
- “标记尿素 → 尿素酶 → 标记二氧化碳 → 血液 → 肺 → 呼气”链路正确，检测的是标记二氧化碳。来源：[Graham & Miftahussurur 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6077137/)、[MedlinePlus](https://medlineplus.gov/lab-tests/helicobacter-pylori-h-pylori-tests/)。
- 多数感染者无症状；症状不能自行诊断感染。幽门螺杆菌与 NSAIDs 都是溃疡常见原因；感染增加胃癌风险，但大多数感染者不会发展成胃癌。来源：[NIDDK](https://www.niddk.nih.gov/health-information/digestive-diseases/peptic-ulcers-stomach-ulcers/symptoms-causes)、[NCI](https://www.cancer.gov/about-cancer/causes-prevention/risk/infectious-agents/h-pylori-fact-sheet)。
- 中国 2022 指南的十四天铋剂四联、既往抗菌药史、耐药、不良反应及 24 项 RCT 平均根除率 81.3% 对 71.3% 均与原文相符；数字只能作为既往研究平均值。来源：[中国2022治疗指南](https://csg.cma.org.cn/csg/a/t0pdo0)。
- 治疗后须确认根除，完成治疗至少四周后复查；PPI/P-CAB 停两周、铋剂和抗生素停四周。血清抗体不用于现症诊断或根除复查。来源：[第六次全国共识摘要](https://apps.medtrib.cn/media/phone/post/app/157/c546fb0f-e76f-4bc3-9f82-f624b82a603f.html)、[ACG 2024](https://pubmed.ncbi.nlm.nih.gov/39626064/)。
- 微生态“短期改变、长期影响较小”符合共识原意，不等于永久伤害，也不承诺完全无长期影响。

## 实际读取

本地：研究总档及四个角度文件完整读取；系列与 edu README 仅用于确认范围。外部：上述中国指南、第六次共识、ACG 2024 及官方 Highlights、NCI、NIDDK、MedlinePlus、DailyMed、Forssell、Graham 2018、Reyes 2023、PMC8567857、PMC2682300；另以 [Emory ACG 教学摘要](https://med.emory.edu/departments/medicine/_documents/hein-acg-h-pylori-infection-guideline.pdf)交叉核对停药间隔。NCBI Bookshelf NBK2444 本次仅取得元数据，未用于实质结论。

审稿运行时：Kimi 独立上下文（explore agent-0）；作者未代审。
