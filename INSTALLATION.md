# 环境安装指南

## 📋 系统要求

- **Python**: 3.9 - 3.12
- **包管理器**: pip 或 conda
- **操作系统**: Windows / macOS / Linux

## 🚀 快速安装

### 方法1: 使用 pip（推荐）

```bash
# 1. 进入项目目录
cd smart-research-assistant

# 2. 创建虚拟环境（可选但推荐）
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 4. 升级 pip
pip install --upgrade pip

# 5. 安装依赖
pip install -r requirements.txt
```

### 方法2: 使用 conda

```bash
# 1. 创建 conda 环境
conda create -n rag-assistant python=3.11 -y

# 2. 激活环境
conda activate rag-assistant

# 3. 安装依赖
pip install -r requirements.txt
```

## ⚙️ 版本说明

本项目使用 **LangChain 1.x** 和 **LangGraph 1.x** 系列：

### 核心依赖版本

```
langchain >= 1.2.0
langchain-core >= 1.2.0
langchain-community >= 0.4.0
langchain-openai >= 1.1.0
langchain-text-splitters >= 1.1.0
langgraph >= 1.0.0
```

### 为什么选择 1.x 版本？

- ✅ **最新稳定版本**: 当前主流版本
- ✅ **更好的类型支持**: 完善的类型提示
- ✅ **模块化设计**: 更清晰的模块划分
- ✅ **长期支持**: 官方主要维护版本

## 🔧 常见问题

### Q1: 提示版本冲突怎么办？

**方案1**: 清理环境重装
```bash
# 卸载所有 langchain 相关包
pip uninstall langchain langchain-core langchain-community langchain-openai langchain-text-splitters langgraph -y

# 重新安装
pip install -r requirements.txt
```

**方案2**: 使用干净的虚拟环境
```bash
# 删除旧环境
conda env remove -n rag-assistant

# 重新创建
conda create -n rag-assistant python=3.11 -y
conda activate rag-assistant
pip install -r requirements.txt
```

### Q2: 安装很慢怎么办？

使用国内镜像源：

```bash
# 清华镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或阿里镜像
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
```

### Q3: torch 安装失败？

sentence-transformers 依赖 PyTorch。如果安装失败：

```bash
# CPU版本（更小）
pip install torch --index-url https://download.pytorch.org/whl/cpu

# 然后继续安装其他依赖
pip install -r requirements.txt
```

### Q4: 某个包安装失败？

尝试单独安装问题包：

```bash
# 例如 unstructured 安装失败
pip install unstructured --no-deps
pip install -r requirements.txt
```

### Q5: ImportError 怎么办？

确保导入路径正确：

```python
# ✅ 正确 (LangChain 1.x)
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

# ❌ 错误 (旧版本)
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
```

## 🔍 验证安装

### 验证关键包

```bash
python -c "
import langchain
import langchain_core
import langchain_openai
import langgraph
print('LangChain version:', langchain.__version__)
print('LangGraph installed: OK')
print('All imports successful!')
"
```

### 验证向量数据库

```bash
python -c "
import chromadb
import sentence_transformers
print('ChromaDB version:', chromadb.__version__)
print('Sentence-Transformers installed: OK')
"
```

### 完整测试

```bash
# 运行测试脚本
cd smart-research-assistant
python -c "
from src.rag import DocumentProcessor, VectorStoreManager
from src.tools import ToolManager
from src.graph import ResearchWorkflow
print('✓ All modules loaded successfully!')
"
```

## 📊 推荐配置

### 最小配置（仅测试）

```
RAM: 4GB
磁盘: 2GB 可用空间
```

### 推荐配置

```
RAM: 8GB+
磁盘: 5GB 可用空间
GPU: 可选（加速embedding）
```

### 生产环境

```
RAM: 16GB+
磁盘: 10GB+ 可用空间
GPU: 推荐（NVIDIA with CUDA）
```

## 🐛 已知问题

### Issue 1: Protobuf 版本警告

**症状**:
```
WARNING: protobuf version mismatch
```

**解决**:
```bash
pip install protobuf>=4.21.0,<6.0.0
```

### Issue 2: NumPy 兼容性

**症状**:
```
ImportError: numpy.core.multiarray failed to import
```

**解决**:
```bash
pip install numpy==1.26.4
```

### Issue 3: Tokenizers 警告

**症状**:
```
WARNING: tokenizers parallelism is disabled
```

**解决**: 设置环境变量
```bash
# Windows
set TOKENIZERS_PARALLELISM=false

# macOS/Linux
export TOKENIZERS_PARALLELISM=false
```

## 📝 环境变量配置

创建 `.env` 文件：

```bash
# 复制示例文件
cp .env.example .env

# 编辑并添加你的API密钥
# OPENAI_API_KEY=sk-your-key-here
```

必需的环境变量：
- `OPENAI_API_KEY`: OpenAI API 密钥

可选的环境变量：
- `TOKENIZERS_PARALLELISM=false`: 禁用tokenizers警告
- `HF_ENDPOINT=https://hf-mirror.com`: 使用 HuggingFace 镜像

## 🎯 下一步

安装完成后：

1. **配置 API 密钥**: 编辑 `.env` 文件
2. **索引文档**: `python main.py --index ./data/documents`
3. **开始使用**: `python main.py --interactive --workflow`

## 🆘 需要帮助？

如果遇到问题：

1. 检查 Python 版本: `python --version`
2. 检查 pip 版本: `pip --version`
3. 查看已安装包: `pip list | grep langchain`
4. 查看详细错误: 运行时添加 `-v` 参数

## 📚 参考资源

- [LangChain 文档](https://python.langchain.com/)
- [LangGraph 文档](https://langchain-ai.github.io/langgraph/)
- [项目 README](./README_PHASE3.md)
