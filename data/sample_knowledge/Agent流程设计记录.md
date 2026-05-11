---
title: 科研资料写作 Agent 流程设计记录
document_type: design_note
year: 2025
department: 工程机器人研发中心
---

# 科研资料写作 Agent 流程设计记录

工程科研资料智能写作 Agent 可以拆解为 Planner、Retriever、Writer、Reviewer、Formatter 五类角色。Planner 负责解析任务、指南和模板，生成章节计划和检索问题；Retriever 负责从本地知识库召回证据；Writer 负责基于证据生成章节初稿；Reviewer 负责事实核验、术语一致性、指标冲突、时间节点和章节缺失检查；Formatter 负责按 DOCX 模板输出文档。

系统应引入“检索-生成-反思-修订”闭环。初稿生成后，Reviewer 依据检查清单输出问题，Writer 根据问题进行修订。对于缺少来源的内容、冲突指标和需要负责人确认的承诺项，系统应输出待人工确认项。

该系统的关键约束是可追溯和可复核。所有关键事实应尽量绑定引用来源，生成内容应保留引用编号、来源文件、章节信息和待确认列表。

