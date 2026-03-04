# LangChain 1.x API 变更说明

本文档说明代码中为适配 LangChain 1.x 所做的 API 变更。

## 📊 主要变更概览

| 组件 | 旧版本 (0.1.x) | 新版本 (1.x) | 状态 |
|------|----------------|--------------|------|
| Documents | `langchain.schema` | `langchain_core.documents` | ✅ 已更新 |
| Prompts | `langchain.prompts` | `langchain_core.prompts` | ✅ 已更新 |
| Text Splitters | `langchain.text_splitter` | `langchain_text_splitters` | ✅ 已更新 |
| OpenAI | `langchain.chat_models` | `langchain_openai` | ✅ 已更新 |
| Chains | `langchain.chains` | `langchain.chains` | ✅ 兼容 |
| LangGraph | `langgraph>=0.1.0` | `langgraph>=1.0.0` | ✅ 已更新 |

## 🔄 详细变更

### 1. Document 导入

**变更前 (0.1.x)**:
```python
from langchain.schema import Document
```

**变更后 (1.x)**:
```python
from langchain_core.documents import Document
```

**影响文件**:
- ✅ `src/rag/document_processor.py`
- ✅ `src/rag/vector_store.py`
- ✅ `src/rag/retriever.py`
- ✅ `src/tools/document_tools.py`
- ✅ `src/tools/tool_manager.py`
- ✅ `src/graph/state.py`
- ✅ `src/graph/nodes.py`

### 2. Text Splitter 导入

**变更前 (0.1.x)**:
```python
from langchain.text_splitter import RecursiveCharacterTextSplitter
```

**变更后 (1.x)**:
```python
from langchain_text_splitters import RecursiveCharacterTextSplitter
```

**影响文件**:
- ✅ `src/rag/document_processor.py`

### 3. Prompts 导入

**变更前 (0.1.x)**:
```python
from langchain.prompts import PromptTemplate
```

**变更后 (1.x)**:
```python
from langchain_core.prompts import PromptTemplate
```

**影响文件**:
- ✅ `src/rag/retriever.py`
- ✅ `src/tools/document_tools.py`

### 4. ChatOpenAI 导入

**变更前 (0.1.x)**:
```python
from langchain.chat_models import ChatOpenAI
```

**变更后 (1.x)**:
```python
from langchain_openai import ChatOpenAI
```

**影响文件**:
- ✅ `src/rag/retriever.py`
- ✅ `src/tools/document_tools.py`
- ✅ `src/tools/tool_manager.py`
- ✅ `src/graph/nodes.py`

### 5. LangGraph 版本

**变更**:
```python
# requirements.txt
langgraph>=0.1.0  →  langgraph>=1.0.0
```

**API 变化**:
- `StateGraph`: API 保持兼容
- `END`: 在 1.x 中仍然可用
- 条件边: API 保持兼容

## 🛠️ 兼容性处理

### Chains 和 Prompts

在 LangChain 1.x 中，这些导入仍然可用：

```python
# 这些在 1.x 中仍可用（向后兼容）
from langchain.chains import RetrievalQA, LLMChain
from langchain.chains.summarize import load_summarize_chain

# 但推荐使用新的导入（未来兼容）
from langchain_core.prompts import PromptTemplate
```

**我们的策略**:
- ✅ Chains: 继续使用 `langchain.chains`（仍然支持）
- ✅ Prompts: 更新为 `langchain_core.prompts`（推荐方式）

## 📋 检查清单

使用此清单验证代码是否已正确迁移：

- [x] 所有 `Document` 导入已更新为 `langchain_core.documents`
- [x] 所有 `RecursiveCharacterTextSplitter` 导入已更新为 `langchain_text_splitters`
- [x] 所有 `PromptTemplate` 导入已更新为 `langchain_core.prompts`
- [x] 所有 `ChatOpenAI` 导入已更新为 `langchain_openai`
- [x] `requirements.txt` 已更新为 1.x 版本
- [x] 移除了旧版本的包声明

## 🧪 测试验证

### 测试导入

运行以下命令验证导入是否正确：

```bash
python -c "
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langgraph.graph import StateGraph
print('✅ All imports successful!')
"
```

### 测试模块加载

```bash
cd smart-research-assistant
python -c "
from src.rag import DocumentProcessor, VectorStoreManager, RAGRetriever
from src.tools import ToolManager
from src.graph import GraphNodes, ResearchWorkflow
print('✅ All modules loaded successfully!')
"
```

## ⚠️ 已知问题

### Issue 1: TypedDict 在 Python 3.9

**问题**: `ResearchState` 使用 `TypedDict`，在某些情况下可能需要 `typing_extensions`

**解决**: requirements.txt 已包含 `typing_extensions`

### Issue 2: Pydantic V2

**问题**: LangChain 1.x 使用 Pydantic V2，可能与其他包冲突

**解决**:
```bash
pip install "pydantic>=2.0.0,<3.0.0"
```

## 📚 参考资源

- [LangChain Migration Guide](https://python.langchain.com/docs/guides/migrating_to_langchain_1/)
- [LangChain 1.x Release Notes](https://blog.langchain.dev/langchain-v0-1-0/)
- [LangGraph 1.x Documentation](https://langchain-ai.github.io/langgraph/)

## 🔄 回滚到旧版本（不推荐）

如果必须使用旧版本：

```bash
# 卸载新版本
pip uninstall langchain langchain-core langchain-community langchain-openai langgraph -y

# 安装旧版本
pip install "langchain==0.1.0" "langchain-community==0.0.13" "langgraph==0.1.0"

# 还原代码中的导入（使用 git）
git checkout -- src/
```

**注意**: 不推荐这样做，因为旧版本缺少新功能且不再维护。

## ✅ 验证完成

如果以上所有测试都通过，说明迁移成功！可以继续使用：

```bash
python main.py --interactive --workflow
```
