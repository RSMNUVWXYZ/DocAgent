# 豆包（Doubao）模型配置指南

本项目现已支持字节跳动的豆包（Doubao）大语言模型。豆包兼容 OpenAI API 格式，配置简单。

## 📋 前提条件

1. 拥有豆包（火山引擎）账号
2. 已创建推理接入点（Endpoint）
3. 获取了 API Key

## 🔑 获取 API Key 和 Endpoint

### 1. 登录火山引擎控制台

访问: https://console.volcengine.com/ark

### 2. 创建推理接入点

1. 进入"推理接入点"页面
2. 点击"创建推理接入点"
3. 选择模型（如：Doubao-pro-32k）
4. 记录生成的 **Endpoint ID**（格式如：ep-20241228xxx）

### 3. 获取 API Key

1. 进入"API Key 管理"
2. 创建新的 API Key
3. 复制保存（只会显示一次）

## ⚙️ 配置步骤

### 1. 编辑 .env 文件

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```bash
# 模型选择（使用豆包）
MODEL_PROVIDER=doubao

# 豆包配置
DOUBAO_API_KEY=你的豆包API密钥
DOUBAO_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
DOUBAO_MODEL=你的endpoint-id  # 例如: ep-20241228xxx

# Embedding 模型（使用本地模型，免费）
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_PROVIDER=local
```

### 2. 验证配置

```bash
python verify_env.py
```

应该看到：
```
✓ Model provider: doubao
✓ Model: ep-20241228xxx
✓ API key configured: True
```

## 🚀 使用示例

配置完成后，直接使用即可：

```bash
# 索引文档
python main.py --index ./data/documents

# 开始使用（会自动使用豆包模型）
python main.py --interactive --workflow
```

## 🔄 切换模型

### 切换到 OpenAI

编辑 `.env`:
```bash
MODEL_PROVIDER=openai
OPENAI_API_KEY=sk-your-openai-key
```

### 切换回豆包

编辑 `.env`:
```bash
MODEL_PROVIDER=doubao
```

## 💡 编程接口

### 方式 1: 自动使用配置（推荐）

```python
from src.rag import VectorStoreManager
from src.tools import ToolManager

# 不需要传入 API key，自动从配置读取
tool_manager = ToolManager(
    vector_store=vector_store
    # openai_api_key 参数可选，不传则使用配置
)
```

### 方式 2: 手动指定

```python
from src.config import LLMConfig

# 使用配置系统
llm = LLMConfig.get_llm(temperature=0.0)

# 或手动指定
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="ep-20241228xxx",  # 你的 endpoint ID
    openai_api_key="你的豆包API密钥",
    openai_api_base="https://ark.cn-beijing.volces.com/api/v3",
    temperature=0.0
)
```

## 📊 豆包模型推荐

| 模型 | Endpoint 前缀 | 适用场景 | 说明 |
|------|--------------|---------|------|
| Doubao-pro-32k | ep-xxx | 复杂任务 | 推理能力强，上下文长 |
| Doubao-pro-4k | ep-xxx | 一般任务 | 性价比高 |
| Doubao-lite-32k | ep-xxx | 简单任务 | 速度快，成本低 |

## 🐛 常见问题

### Q: 提示 "DOUBAO_API_KEY not found"
A: 检查 `.env` 文件是否存在，且配置正确

### Q: 提示 "DOUBAO_MODEL not found"
A: 确保在 `.env` 中配置了 Endpoint ID

### Q: API 调用失败
A: 检查：
1. API Key 是否正确
2. Endpoint ID 是否正确
3. Base URL 是否正确
4. Endpoint 是否已启动（在火山引擎控制台确认）

### Q: 如何查看当前使用的模型？
A: 运行程序时会在日志中显示：
```bash
INFO - Model provider: doubao
INFO - Model: ep-20241228xxx
```

### Q: 豆包和 OpenAI 可以混用吗？
A: 可以。在代码中手动指定 API key 即可：
```python
# 使用豆包
tool_manager1 = ToolManager(vector_store, openai_api_key=None)  # 读取配置

# 同时使用 OpenAI（手动指定）
tool_manager2 = ToolManager(vector_store, openai_api_key="sk-openai-key")
```

## 💰 成本优化

### 使用本地 Embedding（免费）

```bash
# .env 文件
EMBEDDING_PROVIDER=local
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

优点：
- ✅ 完全免费
- ✅ 速度快（本地计算）
- ✅ 隐私保护

### 只在必要时调用 LLM

```python
# 仅检索，不调用 LLM
results = tool_manager.search_documents("查询", k=5)

# 需要时才调用 LLM
summary = tool_manager.summarize_document(source_file="file.pdf")
```

## 🔒 安全建议

1. **不要提交 API Key 到代码仓库**
   - `.env` 文件已在 `.gitignore` 中
   - 使用 `.env.example` 作为模板

2. **定期轮换 API Key**
   - 在火山引擎控制台定期更新

3. **监控 API 使用量**
   - 在控制台查看调用统计
   - 设置使用额度提醒

## 📚 参考资源

- [豆包官方文档](https://www.volcengine.com/docs/82379)
- [火山引擎控制台](https://console.volcengine.com/ark)
- [API 参考](https://www.volcengine.com/docs/82379/1099455)

## ✅ 配置检查清单

- [ ] 已登录火山引擎控制台
- [ ] 已创建推理接入点
- [ ] 已获取 Endpoint ID
- [ ] 已创建并保存 API Key
- [ ] 已配置 `.env` 文件
- [ ] `MODEL_PROVIDER=doubao`
- [ ] `DOUBAO_API_KEY` 已填写
- [ ] `DOUBAO_MODEL` 已填写
- [ ] 运行 `python verify_env.py` 通过
- [ ] 成功运行示例

---

**配置完成后，即可享受豆包模型的强大能力！** 🚀
