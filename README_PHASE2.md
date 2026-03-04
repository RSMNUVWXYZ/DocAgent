# 智能研究助手 - Phase 2: RAG + Tools

基于RAG（检索增强生成）技术的智能文档分析系统，现在支持丰富的文档处理工具！

## ✨ Phase 2 新增功能

### 🛠️ 文档处理工具

1. **📝 文档总结** - 自动生成文档摘要
   - 标准总结
   - 要点式总结
   - 基于查询的总结

2. **🔍 文档对比** - 比较多个文档
   - 内容对比
   - 观点对比
   - 表格式对比

3. **📚 引用提取** - 提取学术引用
   - 支持APA、MLA、IEEE格式
   - 自动识别参考文献

4. **🎯 关键信息提取**
   - 关键要点提取
   - 命名实体识别
   - 方法论提取

5. **🔎 高级搜索** - 强大的文档检索
   - 语义搜索
   - 文件内搜索
   - 多查询搜索

## 🚀 快速开始

### 1. 安装依赖

```bash
cd smart-research-assistant
pip install -r requirements.txt
```

### 2. 配置API密钥

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 OpenAI API 密钥
```

### 3. 索引文档

```bash
python main.py --index ./data/documents
```

### 4. 使用工具

**方式一：交互模式**

```bash
python main.py --interactive
```

交互模式支持的命令：

```bash
# 基本问答
什么是深度学习？

# 文档总结
/summarize ml_intro.md

# 文档对比
/compare ml_intro.md deep_learning.md

# 提取关键要点
/keypoints 深度学习

# 提取引用
/citations ml_intro.md

# 提取实体
/entities 神经网络

# 搜索文档
/search Transformer

# 列出所有工具
tools

# 显示统计信息
stats
```

**方式二：Python编程接口**

```python
from src.rag import load_and_process_documents, VectorStoreManager
from src.tools import ToolManager
import os

# 初始化
documents = load_and_process_documents("./data/documents")
vector_store = VectorStoreManager(persist_directory="./data/vector_db")
vector_store.add_documents(documents)

tool_manager = ToolManager(
    vector_store=vector_store,
    openai_api_key=os.getenv('OPENAI_API_KEY')
)

# 使用工具
# 1. 总结文档
summary = tool_manager.summarize_document(source_file="ml_intro.md")
print(summary)

# 2. 提取关键要点
key_points = tool_manager.extract_key_points(query="深度学习", num_points=5)
for point in key_points:
    print(f"• {point}")

# 3. 对比文档
comparison = tool_manager.compare_documents(
    source_files=["ml_intro.md", "deep_learning.md"],
    aspect="主要内容和重点"
)
print(comparison)

# 4. 搜索文档
results = tool_manager.search_documents(query="神经网络", k=5)
for result in results:
    print(f"来源: {result['source']}")
    print(f"内容: {result['content'][:200]}...")
```

## 📖 使用示例

### 示例1：分析研究主题

```bash
python examples_phase2.py
# 选择 5 - 完整分析工作流
```

这将：
1. 搜索相关内容
2. 提取关键要点
3. 识别实体
4. 生成总结

### 示例2：对比多篇文档

```python
# 对比机器学习的不同类型
tool_manager.compare_documents(
    queries=["监督学习", "无监督学习", "强化学习"],
    aspect="方法和应用场景"
)
```

### 示例3：文档总结

```python
# 要点式总结
summary = tool_manager.summarize_document(
    source_file="deep_learning.md",
    summary_type="bullet_points"
)
```

## 🏗️ 项目结构

```
smart-research-assistant/
├── src/
│   ├── rag/
│   │   ├── document_processor.py  # 文档加载和分块
│   │   ├── vector_store.py        # 向量数据库管理
│   │   └── retriever.py           # RAG检索器
│   └── tools/                      # 🆕 工具模块
│       ├── document_tools.py      # 文档处理工具
│       └── tool_manager.py        # 工具管理器
├── data/
│   ├── documents/                 # 文档目录
│   │   ├── ml_intro.md           # 机器学习介绍
│   │   └── deep_learning.md      # 深度学习详解
│   └── vector_db/                # 向量数据库
├── main.py                        # 主程序（支持工具调用）
├── examples.py                    # Phase 1 示例
├── examples_phase2.py             # 🆕 Phase 2 示例
└── requirements.txt
```

## 🛠️ 工具详解

### 1. DocumentSummarizer（文档总结器）

```python
# 标准总结
summary = tool_manager.summarize_document(
    source_file="paper.pdf",
    summary_type="standard"
)

# 要点总结
summary = tool_manager.summarize_document(
    query="深度学习",
    summary_type="bullet_points"
)
```

### 2. DocumentComparer（文档对比器）

```python
# 对比文件
comparison = tool_manager.compare_documents(
    source_files=["doc1.pdf", "doc2.pdf"],
    aspect="研究方法"
)

# 对比查询结果
comparison = tool_manager.compare_documents(
    queries=["方法A", "方法B"],
    aspect="优缺点"
)
```

### 3. CitationExtractor（引用提取器）

```python
# 提取APA格式引用
citations = tool_manager.extract_citations(
    source_file="paper.pdf",
    format="APA"
)
```

### 4. KeyInfoExtractor（关键信息提取器）

```python
# 提取关键要点
points = tool_manager.extract_key_points(
    query="机器学习",
    num_points=5
)

# 提取命名实体
entities = tool_manager.extract_entities(
    query="深度学习",
    entity_types=["技术/方法", "框架/工具", "组织"]
)
```

### 5. DocumentSearchTool（文档搜索工具）

```python
# 搜索文档
results = tool_manager.search_documents(
    query="神经网络",
    k=5
)

# 在特定文件中搜索
results = tool_manager.search_documents(
    query="应用",
    source_file="ml_intro.md",
    k=3
)
```

## 💡 高级用法

### 工具链式调用

```python
# 完整分析流程
topic = "Transformer"

# 1. 搜索
results = tool_manager.search_documents(query=topic, k=5)

# 2. 提取要点
points = tool_manager.extract_key_points(query=topic, num_points=5)

# 3. 提取实体
entities = tool_manager.extract_entities(query=topic)

# 4. 生成总结
summary = tool_manager.summarize_document(query=topic)
```

### 自定义工具参数

```python
# 使用execute_tool通用接口
result = tool_manager.execute_tool(
    "summarize_document",
    source_file="paper.pdf",
    summary_type="bullet_points"
)
```

## 📊 Phase 1 vs Phase 2

| 功能 | Phase 1 | Phase 2 |
|------|---------|---------|
| 文档问答 | ✅ | ✅ |
| 向量检索 | ✅ | ✅ |
| 文档总结 | ❌ | ✅ |
| 文档对比 | ❌ | ✅ |
| 引用提取 | ❌ | ✅ |
| 关键信息提取 | ❌ | ✅ |
| 高级搜索 | ❌ | ✅ |
| 工具管理器 | ❌ | ✅ |

## 🎯 应用场景

1. **学术研究**
   - 文献综述
   - 论文对比
   - 引用管理

2. **知识管理**
   - 文档摘要
   - 知识提取
   - 信息检索

3. **内容分析**
   - 主题分析
   - 实体识别
   - 趋势发现

## 🔧 技术栈

- **LangChain**: RAG框架和工具链
- **ChromaDB**: 向量数据库
- **Sentence Transformers**: 嵌入模型
- **OpenAI GPT**: 大语言模型
- **PyPDF**: PDF处理

## 🚧 后续阶段预览

- **Phase 3**: LangGraph工作流（复杂多步骤任务编排）
- **Phase 4**: Memory系统（会话记忆、用户偏好）
- **Phase 5**: MCP集成（外部API、文件系统访问）

## 🐛 常见问题

### Q: 工具调用失败
A: 确保已经索引文档，且文档名称正确

### Q: 对比功能效果不佳
A: 尝试调整对比的aspect参数，或使用更具体的source_files

### Q: 提取的实体不准确
A: 可以自定义entity_types参数，指定需要的实体类型

## 📝 更新日志

### Phase 2 (当前版本)
- ✨ 添加5大类文档处理工具
- ✨ 工具管理器统一接口
- ✨ 交互模式支持工具命令
- ✨ 完整的示例代码
- 📚 新增深度学习示例文档

### Phase 1
- ✅ 基础RAG功能
- ✅ 向量检索
- ✅ 文档问答

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提Issue和PR！
