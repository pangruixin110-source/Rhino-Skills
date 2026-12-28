---
name: rhino-cad-review-beta
description: Rhino 建筑建模试用流程，按原 CAD 做图框和图层盘点、原坐标保持、回读 Rhino 8 成品并生成平立剖双向矢量叠图，登记前三次实跑。用户下一轮相关 Rhino CAD 建模默认使用。
---

# Rhino CAD 叠图验收试用版

## Rhino 9 执行入口

Rhino 9 的文档读写、建模脚本、命令、视口、Grasshopper 与保存统一走官方 MCP。先用 `list_slots` 和 `get_context` 核对目标，后续显式传入同一 slot。需要 RhinoCommon 时用 MCP 的 `run_python` 或 `run_csharp`，以注入的文档句柄绑定目标。连接恢复与例外授权见 [Rhino 9 官方指南](../../skills/rhino9-official-guide/SKILL.md)。CAD 数据分析和离线报表可在 Rhino 外执行。


版本 `rhino-cad-review-beta-v1`，当前为试用默认。收到适用的实际 Rhino CAD 建模或图纸一致性验收任务时先执行本技能，并按范围继续调用 `rhino-operation` 和相应构件技能。常规保存、发件、技能维护、静态检查和演示不计为项目实跑。

1. 保存源 CAD 哈希、图号、平/立/剖图框及角色映射，分别确定单位、图纸朝向、基准点与标高零点。在 Rhino 中保留源曲线、块变换和世界坐标。使用本机原有构件技能建模。
2. 保存并回读最终 Rhino 8 文件，记录其哈希。对计划验收的部位做正确标高的平切和有方向的立面/剖面投影。每张图用同一毫米图面坐标比较，保留两组矢量及状态。围墙试点核查各向墙顶、柱墩、开口、网面与分隔。缺尺寸的项目把假设从实测结果单独记录。
3. 按 [叠图输入契约](references/overlay.md) 生成 JSON，再运行 `python3 <本技能目录>/scripts/overlay.py input.json report.json overlay.svg`。打开 SVG 查看差异，抽查关键端点、洞口和标高，记录已确认差异、误报、未覆盖项。叠图长度统计是诊断结果，验收结论以图纸、模型和针对性量测为准。
4. 每个实际任务终态登记一次。用稳定任务 ID，同任务重试、过程版共用该 ID。运行 `python3 <本技能目录>/scripts/trial_runs.py record --trial rhino-cad-review-beta-v1 --id ID --outcome passed|partial|failed --evidence /绝对路径/核验记录 --notes '收益、偏差、用户反馈和已知问题'`。真实运行遇到失败同样登记。第三次登记会生成前三次 Markdown 总结，助手当轮须读总结、补充综合判断并告知用户是否建议合入、哪些模块可合入、哪些需继续试用。写回同一总结文件，并在正式合入前等待用户决定。
5. 已满三次且等待结论时，已启用试用版继续用于适用任务，后续运行照常登记，原前三次总结保持同一批次。用户另有版本指定时按指定执行。
