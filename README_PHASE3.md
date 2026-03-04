# 智能研究助手 - Phase 3: LangGraph工作流

集成LangGraph的智能文档分析系统，支持**自动意图识别**和**智能路由**！

## ✨ Phase 3 核心特性

### 🧠 智能意图识别

系统自动分析用户问题，识别意图类型：

- **QA** - 普通问答
- **SUMMARIZE** - 文档总结
- **COMPARE** - 文档对比
- **KEYPOINTS** - 关键要点提取
- **ENTITIES** - 命名实体识别
- **CITATIONS** - 引用提取
- **SEARCH** - 文档搜索

### 🔀 自动工作流路由

根据识别的意图，自动选择最佳处理路径：

```
START
  ↓
意图识别 (Intent Classifier)
  ↓
文档检索 (Retrieval)
  ↓
[条件路由]
  ├─ QA/SEARCH → 直接合成答案
  └─ 其他意图 → 工具选择 → 工具执行 → 合成答案
  ↓
END
```

### 📊 Phase 3 vs Phase 2

| 特性 | Phase 2 | Phase 3 |
|------|---------|---------|
| 使用方式 | 手动指定工具和参数 | 自动识别意图和路由 |
| 问题理解 | 需要用特定命令 | 自然语言理解 |
| 工作流 | 单步工具调用 | 多步骤自动编排 |
| 复杂任务 | 需要多次手动调用 | 一次完成 |
| 错误处理 | 手动检查 | 自动降级处理 |

## 🚀 快速开始

### 1. 安装依赖

确保已安装Phase 3的新依赖：

```bash
pip install -r requirements.txt
# 新增：langgraph>=0.1.0
```

### 2. 使用工作流模式

**命令行（推荐）：**

```bash
# 单次查询
python main.py --query "对比CNN和RNN的特点" --workflow

# 交互模式
python main.py --interactive --workflow
```

**Python编程接口：**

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

# 使用工作流（自动识别意图和路由）
result = workflow.run(
    "总结深度学习的主要应用",
    verbose=True  # 显示详细步骤
)

print(result['answer'])
```

## 💡 使用示例

### 示例1：自动意图识别

**Phase 2方式** - 需要手动指定：
```python
# 需要知道使用什么工具
tool_manager.summarize_document(query="深度学习")
```

**Phase 3方式** - 自动识别：
```python
# 直接提问，自动识别为"总结"意图
workflow.run("总结一下深度学习的内容")
```

### 示例2：对比不同方法

```bash
# 命令行
python main.py --query "PyTorch和TensorFlow有什么区别？" --workflow

# 自动识别为"对比"意图
# 自动路由到文档对比工具
# 返回结构化对比结果
```

### 示例3：提取信息

```python
# 问题：提取关键要点
result = workflow.run("Transformer架构的关键创新有哪些？")

# 自动识别为"关键要点提取"
# → 检索相关文档
# → 调用key_points工具
# → 返回要点列表
```

### 示例4：查看执行步骤

```python
result = workflow.run(
    "对比CNN和RNN",
    verbose=True  # 显示详细执行步骤
)

# 输出示例：
# 1. 意图识别: compare
# 2. 检索到6个文档
# 3. 选择工具: compare_documents
# 4. 执行工具: compare_documents
# 5. 合成最终答案
```

## 🏗️ 工作流架构

### 核心组件

```
src/graph/
├── state.py          # 定义图的状态（ResearchState）
├── nodes.py          # 各个处理节点
├── workflow.py       # LangGraph工作流定义
└── __init__.py
```

### 节点说明

1. **intent_classifier_node** - 意图分类
   - 输入：用户问题
   - 输出：意图类型、关键词、目标文件

2. **retrieval_node** - 文档检索
   - 输入：问题、关键词
   - 输出：相关文档列表

3. **tool_selector_node** - 工具选择
   - 输入：意图类型
   - 输出：选中的工具和参数

4. **tool_executor_node** - 工具执行
   - 输入：工具名称和参数
   - 输出：工具执行结果

5. **synthesis_node** - 结果合成
   - 输入：检索文档、工具结果
   - 输出：最终答案

### 条件路由逻辑

```python
def route_after_retrieval(state):
    intent = state['intent']

    # 需要工具的意图
    if intent in ['summarize', 'compare', 'keypoints', 'entities', 'citations']:
        return "tool_selector"

    # 直接回答的意图
    else:  # qa, search
        return "synthesis"
```

## 📖 高级用法

### 1. 流式工作流

逐节点查看执行过程：

```python
for output in workflow.stream("什么是深度学习？"):
    node_name = list(output.keys())[0]
    print(f"节点: {node_name}")
    print(f"输出: {output[node_name]}")
```

### 2. 自定义节点

扩展工作流：

```python
def custom_node(state: ResearchState) -> Dict[str, Any]:
    # 自定义处理逻辑
    return {
        "custom_field": "custom_value",
        "steps": state["steps"] + ["自定义步骤"]
    }

# 添加到工作流
workflow.add_node("custom", custom_node)
```

### 3. 状态追踪

```python
result = workflow.run(question)

# 查看状态
print(f"意图: {result['intent']}")
print(f"置信度: {result['intent_confidence']}")
print(f"关键词: {result['keywords']}")
print(f"检索文档数: {len(result['retrieved_docs'])}")
print(f"使用的工具: {result['selected_tool']}")
print(f"执行步骤: {result['steps']}")
```

## 🎯 实际应用场景

### 1. 学术研究助手

```python
# 自动处理各种研究任务
questions = [
    "总结这篇论文的贡献",           # → SUMMARIZE
    "对比这两个方法的优缺点",        # → COMPARE
    "提取论文中的关键创新点",        # → KEYPOINTS
    "列出参考文献",                   # → CITATIONS
]

for q in questions:
    result = workflow.run(q)
    # 自动路由到正确的处理流程
```

### 2. 知识库问答

```python
# 智能理解用户意图
workflow.run("PyTorch有什么特点？")        # QA
workflow.run("给我总结一下PyTorch")          # SUMMARIZE
workflow.run("PyTorch和Keras哪个好？")      # COMPARE
```

### 3. 文档分析

```python
# 复杂文档分析任务
workflow.run(
    "分析deep_learning.md文件，提取主要技术和应用"
)
# 自动：识别文件 → 检索 → 提取实体 → 总结
```

## 🔧 配置和调优

### 调整意图识别

修改 `src/graph/nodes.py` 中的提示词：

```python
prompt = f"""分析以下用户问题...
# 自定义意图类型和判断规则
"""
```

### 调整路由策略

修改 `src/graph/workflow.py` 中的路由函数：

```python
def _route_after_retrieval(self, state):
    # 自定义路由逻辑
    if custom_condition:
        return "custom_node"
    # ...
```

### 添加新工具

1. 在 `src/tools/document_tools.py` 添加工具
2. 在 `src/graph/nodes.py` 的 `tool_selector_node` 添加映射
3. 在 `state.py` 添加新的Intent类型（如需要）

## 📊 性能对比

**复杂任务处理效率：**

| 任务类型 | Phase 2 | Phase 3 |
|---------|---------|---------|
| 简单问答 | 1步 | 1步（自动） |
| 文档总结 | 手动2-3步 | 1步（自动识别） |
| 多文档对比 | 手动3-4步 | 1步（自动路由） |
| 复合任务 | 手动5+步 | 1步（自动编排） |

**用户体验：**

- Phase 2：需要记忆命令和工具名称
- Phase 3：自然语言直接提问

## 🐛 常见问题

### Q: 意图识别不准确？
A: 可以调整置信度阈值，或在提示词中添加更多示例

### Q: 想强制使用特定工具？
A: 在Phase 3中，可以继续使用Phase 2的直接工具调用方式

### Q: 如何查看具体执行了哪些步骤？
A: 使用 `workflow.run(question, verbose=True)` 或查看 `result['steps']`

### Q: 工作流可以并行执行吗？
A: 当前设计是串行的。如需并行，可以使用LangGraph的并行节点功能

## 🚧 未来增强

- **Phase 4**: Memory系统（记住对话历史和用户偏好）
- **Phase 5**: MCP集成（外部API和服务）
- 更多意图类型（如：重写、扩展、翻译）
- 多轮对话支持
- 自适应学习（根据用户反馈优化路由）

## 📝 完整示例运行

```bash
# 1. 运行示例代码
python examples_phase3.py

# 选择示例：
# 1 - 自动意图识别
# 2 - 工作流步骤追踪
# 3 - Phase 2 vs Phase 3 对比
# 4 - 复杂问题的智能路由
# 5 - 流式工作流展示
# 6 - 错误处理

# 2. 或直接使用交互模式
python main.py --interactive --workflow
```

## 🎓 学习路径

1. **了解Phase 1-2基础** - 确保理解RAG和Tools
2. **理解LangGraph概念** - StateGraph、Nodes、Edges
3. **运行示例3** - 对比Phase 2和Phase 3的差异
4. **自定义意图** - 添加新的意图类型
5. **扩展工作流** - 添加自定义节点和路由

## 📄 许可证

MIT License

---

**Phase 3让AI助手真正"智能"起来 - 不再需要告诉它用什么工具，它会自己判断！** 🚀
