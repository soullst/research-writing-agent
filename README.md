# 工程科研资料智能写作与任务协同 Agent

面向科研项目申报、结项验收与技术报告撰写的本地化文档协同 Agent。项目目标是把分散的指南、历史申报书、技术报告、专利论文和结题材料组织成可检索、可追溯、可复核的知识库，并通过 `Planner -> Retriever -> Writer -> Reviewer -> Formatter` 工作流生成可审校的材料初稿。

当前版本是 GitHub-ready 的离线 MVP，不依赖外部大模型即可运行。后续可替换为 LangGraph 编排、RAGFlow/Haystack 文档检索、Dify 工作流或企业私有 LLM。

## 功能

- 本地知识库：支持 `.txt`、`.md`、`.docx` 资料读取。
- 结构化模板：按申报书章节计划生成研究内容、技术路线、创新点、进度计划、考核指标等初稿。
- 混合检索雏形：内置 BM25 风格关键词检索，保留向量检索/Rerank 扩展接口。
- Agent 工作流：Planner、Retriever、Writer、Reviewer、Formatter 分工明确。
- 审查闭环：检查引用缺失、章节缺失、术语不一致、时间/指标待确认。
- 可追溯输出：生成 Markdown、DOCX、运行日志和待人工确认项。
- GitHub 准备：包含测试、CI、贡献说明、路线图和开源参考文档。

## 快速开始

```bash
cd 写作agent_v2
PYTHONPATH=src python3 -m research_writing_agent.cli demo
```

生成文件：

- `outputs/demo/申报书初稿.md`
- `outputs/demo/申报书初稿.docx`
- `outputs/demo/run_log.json`

自定义生成：

```bash
PYTHONPATH=src python3 -m research_writing_agent.cli generate \
  --topic "面向工程机器人的端侧智能感知与科研资料协同管理" \
  --knowledge data/sample_knowledge \
  --template data/templates/project_application.json \
  --out outputs/custom
```

运行测试：

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## 项目结构

```text
写作agent_v2/
  src/research_writing_agent/
    agents.py          # Planner/Retriever/Writer/Reviewer/Formatter
    chunking.py        # 文档切分
    cli.py             # CLI 入口
    config.py          # 配置
    document_io.py     # 文档读取
    export.py          # Markdown/DOCX 输出
    llm.py             # LLM Provider 接口和离线规则生成器
    models.py          # 数据模型
    retrieval.py       # BM25 检索
    template.py        # 章节模板解析
    workflow.py        # 端到端工作流
  data/
    sample_knowledge/  # 样例知识库
    templates/         # 样例申报书模板 JSON
  docs/                # 架构、路线图、开源参考
  tests/               # 标准库 unittest
```

## 技术路线

短期采用标准库 + `python-docx` 构建离线 MVP：

1. 文档解析：先支持 TXT/MD/DOCX，后续引入 RAGFlow、Docling、MinerU、PyMuPDF。
2. 检索：先实现 BM25 风格检索，后续接入 Embedding、pgvector/Milvus/Qdrant、Reranker。
3. 编排：先用自研状态机，后续迁移到 LangGraph 以支持持久化、人机协同和失败恢复。
4. 应用层：CLI 先行，后续补 FastAPI + Web 工作台，或用 Dify 快速搭建工作流。
5. 输出：先支持 Markdown/DOCX，后续支持模板占位符、批注、审查报告和版本归档。

## 开源项目参考

详见 [docs/open_source_references.md](docs/open_source_references.md)。

