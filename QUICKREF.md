# 🚀 快速参考

## 📦 立即开始（5步）

```bash
# 1. 激活环境
conda activate py311

# 2. 安装依赖
pip install -r requirements.txt

# 3. 验证环境
python verify_env.py

# 4. 配置密钥
cp .env.example .env
# 编辑 .env，填入 OPENAI_API_KEY

# 5. 开始使用
python main.py --index ./data/documents
python main.py --interactive --workflow
```

## ✅ 核心依赖版本

```
langchain             >= 1.2.0
langchain-core        >= 1.2.0
langchain-community   >= 0.4.0
langchain-openai      >= 1.1.0
langgraph             >= 1.0.0
```

## 🔍 快速诊断

```bash
# 检查环境
python verify_env.py

# 测试导入
python -c "from langchain_core.documents import Document; print('OK')"

# 测试模块
python -c "from src.rag import DocumentProcessor; print('OK')"
```

## 💡 常用命令

```bash
# Phase 3 工作流（推荐）
python main.py --interactive --workflow

# 单次查询
python main.py --query "你的问题" --workflow

# 运行示例
python examples_phase3.py

# 索引新文档
python main.py --index ./path/to/documents
```

## 🐛 快速修复

### ImportError
```bash
pip uninstall langchain* -y
pip install -r requirements.txt
```

### 版本冲突
```bash
pip install --upgrade pip
pip install -r requirements.txt --upgrade
```

### 下载慢
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 📚 文档快速链接

- 安装问题 → `INSTALLATION.md`
- API变更 → `API_CHANGES.md`
- 版本更新 → `VERSION_UPDATE.md`
- 功能对比 → `PHASE_COMPARISON.md`
- Phase 3详情 → `README_PHASE3.md`

## 🎯 关键API变更

```python
# ✅ 新版本 (1.x)
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

# ❌ 旧版本 (0.1.x) - 不要使用
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
```

## 📊 系统要求

- Python: 3.9 - 3.12
- RAM: 8GB+ 推荐
- 磁盘: 5GB+ 可用空间

## ⚡ 性能优化

```bash
# 使用 CPU 版 PyTorch（更小）
pip install torch --index-url https://download.pytorch.org/whl/cpu

# 禁用警告
export TOKENIZERS_PARALLELISM=false
```

---

**遇到问题？运行**: `python verify_env.py`
