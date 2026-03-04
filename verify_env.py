"""
环境验证脚本
检查依赖是否正确安装和版本是否兼容
"""
import sys


def check_python_version():
    """检查Python版本"""
    print("=" * 60)
    print("检查 Python 版本...")
    print("=" * 60)

    version = sys.version_info
    print(f"Python 版本: {version.major}.{version.minor}.{version.micro}")

    if version.major == 3 and version.minor >= 9:
        print("✅ Python 版本符合要求 (>= 3.9)")
        return True
    else:
        print("❌ Python 版本过低，需要 >= 3.9")
        return False


def check_core_dependencies():
    """检查核心依赖"""
    print("\n" + "=" * 60)
    print("检查核心依赖...")
    print("=" * 60)

    dependencies = [
        ("langchain", "1.0.0"),
        ("langchain_core", "1.0.0"),
        ("langchain_community", "0.4.0"),
        ("langchain_openai", "1.0.0"),
        ("langchain_text_splitters", "1.0.0"),
        ("langgraph", "1.0.0"),
    ]

    all_ok = True

    for package, min_version in dependencies:
        try:
            module = __import__(package)
            version = getattr(module, "__version__", "unknown")

            if version == "unknown":
                print(f"⚠️  {package}: 已安装（版本未知）")
            else:
                print(f"✅ {package}: {version}")

                # 检查版本号
                if package == "langchain_community":
                    # langchain_community 从 0.4.x 开始
                    if not version.startswith("0.4") and not version.startswith("0.5"):
                        print(f"   ⚠️  建议版本 >= {min_version}")
                else:
                    # 其他包从 1.x 开始
                    if not version.startswith("1."):
                        print(f"   ⚠️  建议版本 >= {min_version}")
        except ImportError:
            print(f"❌ {package}: 未安装")
            all_ok = False

    return all_ok


def check_optional_dependencies():
    """检查可选依赖"""
    print("\n" + "=" * 60)
    print("检查可选依赖...")
    print("=" * 60)

    dependencies = [
        "chromadb",
        "sentence_transformers",
        "openai",
        "pypdf",
        "unstructured",
    ]

    for package in dependencies:
        try:
            module = __import__(package)
            version = getattr(module, "__version__", "installed")
            print(f"✅ {package}: {version}")
        except ImportError:
            print(f"⚠️  {package}: 未安装（可选）")


def test_imports():
    """测试关键导入"""
    print("\n" + "=" * 60)
    print("测试关键导入...")
    print("=" * 60)

    tests = [
        ("langchain_core.documents", "Document"),
        ("langchain_core.prompts", "PromptTemplate"),
        ("langchain_openai", "ChatOpenAI"),
        ("langchain_text_splitters", "RecursiveCharacterTextSplitter"),
        ("langchain.chains", "RetrievalQA"),
        ("langgraph.graph", "StateGraph"),
    ]

    all_ok = True

    for module_name, class_name in tests:
        try:
            module = __import__(module_name, fromlist=[class_name])
            getattr(module, class_name)
            print(f"✅ from {module_name} import {class_name}")
        except ImportError as e:
            print(f"❌ from {module_name} import {class_name}")
            print(f"   错误: {e}")
            all_ok = False

    return all_ok


def test_project_modules():
    """测试项目模块"""
    print("\n" + "=" * 60)
    print("测试项目模块...")
    print("=" * 60)

    try:
        from src.rag import DocumentProcessor, VectorStoreManager, RAGRetriever
        print("✅ src.rag 模块加载成功")
    except ImportError as e:
        print(f"❌ src.rag 模块加载失败: {e}")
        return False

    try:
        from src.tools import ToolManager
        print("✅ src.tools 模块加载成功")
    except ImportError as e:
        print(f"❌ src.tools 模块加载失败: {e}")
        return False

    try:
        from src.graph import GraphNodes, ResearchWorkflow
        print("✅ src.graph 模块加载成功")
    except ImportError as e:
        print(f"❌ src.graph 模块加载失败: {e}")
        return False

    return True


def check_env_file():
    """检查环境变量文件"""
    print("\n" + "=" * 60)
    print("检查环境配置...")
    print("=" * 60)

    import os
    from pathlib import Path

    env_file = Path(".env")
    env_example = Path(".env.example")

    if env_example.exists():
        print("✅ .env.example 存在")
    else:
        print("⚠️  .env.example 不存在")

    if env_file.exists():
        print("✅ .env 文件存在")

        # 检查是否配置了API密钥
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()
            if 'OPENAI_API_KEY' in content and 'your-openai-api-key-here' not in content:
                print("✅ OPENAI_API_KEY 已配置")
            else:
                print("⚠️  请在 .env 文件中配置 OPENAI_API_KEY")
    else:
        print("⚠️  .env 文件不存在，请从 .env.example 复制并配置")


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("智能研究助手 - 环境验证")
    print("=" * 60)

    results = []

    # 检查Python版本
    results.append(("Python版本", check_python_version()))

    # 检查核心依赖
    results.append(("核心依赖", check_core_dependencies()))

    # 检查可选依赖
    check_optional_dependencies()

    # 测试导入
    results.append(("导入测试", test_imports()))

    # 测试项目模块
    results.append(("项目模块", test_project_modules()))

    # 检查环境文件
    check_env_file()

    # 总结
    print("\n" + "=" * 60)
    print("验证总结")
    print("=" * 60)

    all_passed = all(result for _, result in results)

    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name}: {status}")

    print("=" * 60)

    if all_passed:
        print("\n🎉 所有检查通过！环境配置正确。\n")
        print("下一步：")
        print("1. 配置 .env 文件中的 OPENAI_API_KEY")
        print("2. 索引文档: python main.py --index ./data/documents")
        print("3. 开始使用: python main.py --interactive --workflow")
    else:
        print("\n⚠️  部分检查未通过，请根据上述提示修复问题。\n")
        print("常见解决方案：")
        print("1. 重新安装依赖: pip install -r requirements.txt")
        print("2. 升级 pip: pip install --upgrade pip")
        print("3. 使用干净的虚拟环境")
        print("\n详细安装指南请查看: INSTALLATION.md")


if __name__ == "__main__":
    main()
