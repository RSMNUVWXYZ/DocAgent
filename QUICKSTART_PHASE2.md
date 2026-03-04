# Phase 2 快速开始指南

## 🚀 5分钟上手

### 1. 安装依赖（2分钟）

```bash
cd smart-research-assistant
pip install -r requirements.txt
```

首次运行会下载嵌入模型（~90MB），请耐心等待。

### 2. 配置API密钥（1分钟）

```bash
# 复制示例配置
cp .env.example .env

# 编辑 .env 文件，填入你的OpenAI API密钥
# 在Windows上可以用: notepad .env
# 在Mac/Linux上可以用: nano .env
```

在 `.env` 文件中设置：
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 3. 索引示例文档（1分钟）

```bash
python main.py --index ./data/documents
```

这会索引两个示例文档：
- `ml_intro.md` - 机器学习介绍
- `deep_learning.md` - 深度学习详解

### 4. 开始使用（1分钟）

```bash
python main.py --interactive
```

## 💡 试试这些命令

进入交互模式后，尝试以下操作：

### 基本问答
```
什么是深度学习？
监督学习和无监督学习有什么区别？
Transformer架构的特点是什么？
```

### 文档总结
```
/summarize ml_intro.md
/summarize deep_learning.md
```

### 文档对比
```
/compare ml_intro.md deep_learning.md
```

### 提取关键要点
```
/keypoints 神经网络
/keypoints CNN和RNN
```

### 搜索文档
```
/search Transformer
/search 应用案例
```

### 提取实体
```
/entities 深度学习框架
```

### 查看工具列表
```
tools
```

### 查看统计信息
```
stats
```

## 🎓 运行示例代码

```bash
# 运行Phase 2工具示例
python examples_phase2.py

# 选择一个示例运行：
# 1 - 文档总结
# 2 - 关键信息提取
# 3 - 文档对比
# 4 - 高级搜索
# 5 - 完整分析工作流（推荐）
# 6 - 工具链式调用
# 7 - 运行所有示例
```

推荐先运行示例5（完整分析工作流），能看到所有工具的协同使用。

## 📚 添加你自己的文档

1. 将PDF、TXT或MD文件放入 `data/documents/` 目录
2. 重新索引：
   ```bash
   python main.py --index ./data/documents
   ```
3. 开始使用新文档

## 🔧 编程接口使用

创建一个 `my_test.py` 文件：

```python
import os
from dotenv import load_dotenv
from src.rag import load_and_process_documents, VectorStoreManager
from src.tools import ToolManager

# 加载配置
load_dotenv()

# 初始化
documents = load_and_process_documents("./data/documents")
vector_store = VectorStoreManager(persist_directory="./data/vector_db")
vector_store.add_documents(documents)

tool_manager = ToolManager(
    vector_store=vector_store,
    openai_api_key=os.getenv('OPENAI_API_KEY')
)

# 使用工具
print("=== 文档总结 ===")
summary = tool_manager.summarize_document(
    source_file="deep_learning.md",
    summary_type="bullet_points"
)
print(summary)

print("\n=== 关键要点 ===")
points = tool_manager.extract_key_points(
    query="Transformer",
    num_points=5
)
for i, point in enumerate(points, 1):
    print(f"{i}. {point}")

print("\n=== 搜索文档 ===")
results = tool_manager.search_documents(query="应用", k=3)
for i, result in enumerate(results, 1):
    print(f"\n[{i}] {result['source']}")
    print(f"相似度: {result['score']:.4f}")
    print(f"内容: {result['content'][:100]}...")
```

运行：
```bash
python my_test.py
```

## ❓ 常见问题

### Q: 提示 "OPENAI_API_KEY not found"
A: 确保创建了 `.env` 文件并正确设置了API密钥

### Q: 命令不识别
A:
- 工具命令需要以 `/` 开头，如 `/summarize`
- 确保文档名称正确（包括扩展名）

### Q: 找不到文档
A:
- 检查文档是否在 `data/documents/` 目录
- 确保已运行索引命令
- 文件名是否正确（区分大小写）

### Q: 对比功能没有结果
A: 确保提供了至少2个文档或查询

## 🎯 下一步

1. **尝试所有工具**：运行 `examples_phase2.py` 查看完整示例
2. **添加自己的文档**：索引你的研究资料
3. **组合使用工具**：参考示例6的工具链式调用
4. **查看完整文档**：阅读 `README_PHASE2.md`

## 🚀 准备好进入Phase 3了吗？

Phase 3将引入LangGraph，实现复杂的多步骤工作流编排。敬请期待！
