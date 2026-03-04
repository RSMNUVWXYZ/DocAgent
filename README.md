# 智能研究助手 (Smart Research Assistant)

[![LangChain](https://img.shields.io/badge/LangChain-1.x-blue)](https://python.langchain.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.x-green)](https://langchain-ai.github.io/langgraph/)
[![Python](https://img.shields.io/badge/Python-3.9+-blue)](https://www.python.org/)

基于 RAG（检索增强生成）+ LangGraph 的智能文档分析系统，支持自动意图识别和智能工作流编排。

## 🎯 当前版本：Phase 3

**最新更新**: 已升级到 LangChain 1.x 和 LangGraph 1.x

## ✨ 核心功能

- 📄 **多格式文档支持**: PDF、TXT、Markdown
- 🔍 **智能检索**: 基于向量相似度的语义搜索
- 🧠 **意图识别**: 自动理解用户问题类型
- 🔀 **智能路由**: 自动选择最佳处理流程
- 🛠️ **丰富工具集**: 总结、对比、信息提取等
- 💾 **持久化存储**: 向量数据库自动保存
- 📊 **工作流编排**: LangGraph 多步骤任务自动化
- 🎛️ **多模型支持**: 支持 OpenAI、豆包等多种 LLM

## 🚀 快速开始

### 1. 克隆/下载项目

```bash
git clone <your-repo-url>
cd smart-research-assistant
```

### 2. 安装依赖

```bash
# 使用 conda (推荐)
conda create -n rag-assistant python=3.11 -y
conda activate rag-assistant

# 或使用 venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt
```

### 3. 验证环境

```bash
python verify_env.py
```

### 4. 配置 API 密钥

```bash
cp .env.example .env
# 编辑 .env 文件，配置模型提供商
# 支持 OpenAI 或豆包（Doubao）
```

**使用豆包（推荐）**：参考 [DOUBAO_CONFIG.md](DOUBAO_CONFIG.md) 获取详细配置指南

**使用 OpenAI**：在 `.env` 中设置 `MODEL_PROVIDER=openai` 和 `OPENAI_API_KEY`

### 5. 索引文档

```bash
python main.py --index ./data/documents
```

### 6. 开始使用

```bash
# Phase 3 工作流模式（推荐）
python main.py --interactive --workflow

# 或单次查询
python main.py --query "对比CNN和RNN的特点" --workflow
```

## 📖 功能演进

### Phase 1: 基础 RAG
- ✅ 文档问答
- ✅ 向量检索
- ✅ 来源追踪

### Phase 2: 工具集成
- ✅ 文档总结
- ✅ 文档对比
- ✅ 引用提取
- ✅ 关键信息提取
- ✅ 命名实体识别

### Phase 3: 智能工作流（当前）
- ✅ 自动意图识别
- ✅ 智能路由决策
- ✅ LangGraph 工作流编排
- ✅ 多步骤任务自动化
- ✅ 流式执行支持

## 💡 使用示例

### 自然语言交互（Phase 3）

```python
# 自动识别为"问答"
"什么是深度学习？"

# 自动识别为"总结"
"总结一下机器学习的主要内容"

# 自动识别为"对比"
"CNN和RNN有什么区别？"

# 自动识别为"关键要点提取"
"列出Transformer的主要创新"
```

### 编程接口

```python
from src.rag import load_and_process_documents, VectorStoreManager
from src.tools import ToolManager
from src.graph import GraphNodes, ResearchWorkflow
import os

# 初始化
documents = load_and_process_documents("./data/documents")
vector_store = VectorStoreManager()
vector_store.add_documents(documents)

tool_manager = ToolManager(
    vector_store=vector_store,
    openai_api_key=os.getenv('OPENAI_API_KEY')
)

# 创建工作流
graph_nodes = GraphNodes(
    vector_store=vector_store,
    tool_manager=tool_manager,
    openai_api_key=os.getenv('OPENAI_API_KEY')
)
workflow = ResearchWorkflow(graph_nodes=graph_nodes)

# 使用（自动识别意图并路由）
result = workflow.run("对比监督学习和无监督学习", verbose=True)
print(result['answer'])
```

## 📂 项目结构

```
smart-research-assistant/
├── src/
│   ├── rag/              # Phase 1: RAG 模块
│   ├── tools/            # Phase 2: 工具模块
│   └── graph/            # Phase 3: LangGraph 工作流
├── data/
│   ├── documents/        # 文档目录
│   └── vector_db/        # 向量数据库
├── main.py               # 主程序
├── examples_phase*.py    # 示例代码
├── requirements.txt      # 依赖列表
├── verify_env.py         # 环境验证脚本
└── docs/                 # 文档
```

## 📚 文档

- **[INSTALLATION.md](INSTALLATION.md)**: 详细安装指南
- **[DOUBAO_CONFIG.md](DOUBAO_CONFIG.md)**: 豆包模型配置指南
- **[VERSION_UPDATE.md](VERSION_UPDATE.md)**: 版本更新说明
- **[API_CHANGES.md](API_CHANGES.md)**: API 变更详情
- **[README_PHASE3.md](README_PHASE3.md)**: Phase 3 完整文档
- **[PHASE_COMPARISON.md](PHASE_COMPARISON.md)**: 各阶段对比

## 🔧 技术栈

| 组件 | 版本 | 用途 |
|------|------|------|
| LangChain | 1.x | RAG 框架 |
| LangGraph | 1.x | 工作流编排 |
| ChromaDB | 0.4.x | 向量数据库 |
| Sentence Transformers | 2.3.x | 嵌入模型 |
| OpenAI | 2.x | LLM |
| FastAPI | 0.109.x | API 服务器 |

## 🎓 运行示例

```bash
# Phase 1 示例
python examples.py

# Phase 2 示例
python examples_phase2.py

# Phase 3 示例（推荐）
python examples_phase3.py
```

## 🐛 常见问题

### Q: ImportError 错误？
A: 运行 `python verify_env.py` 检查环境，确保使用 LangChain 1.x

### Q: 安装依赖失败？
A: 查看 [INSTALLATION.md](INSTALLATION.md) 的常见问题部分

### Q: API 密钥配置？
A: 在 `.env` 文件中设置 `OPENAI_API_KEY`

更多问题请查看 [INSTALLATION.md](INSTALLATION.md)

## 🚧 开发路线图

- [x] Phase 1: 基础 RAG
- [x] Phase 2: 工具集成
- [x] Phase 3: LangGraph 工作流
- [ ] Phase 4: Memory 系统
- [ ] Phase 5: MCP 集成

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提 Issue 和 PR！

---

**当前版本**: Phase 3 (LangChain 1.x + LangGraph 1.x)
**最后更新**: 2026-02-28
