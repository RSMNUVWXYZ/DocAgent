"""
Phase 2示例：使用工具进行文档分析
演示如何使用各种文档处理工具
"""
import os
from dotenv import load_dotenv
from src.rag import load_and_process_documents, VectorStoreManager
from src.tools import ToolManager

# 加载环境变量
load_dotenv()
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')


def example_1_document_summarization():
    """示例1：文档总结"""
    print("\n" + "=" * 60)
    print("示例1：文档总结")
    print("=" * 60)

    # 初始化
    documents = load_and_process_documents("./data/documents")
    vector_store = VectorStoreManager(persist_directory="./data/vector_db_tools")
    vector_store.add_documents(documents)

    tool_manager = ToolManager(
        vector_store=vector_store,
        openai_api_key=OPENAI_API_KEY
    )

    # 1. 标准总结
    print("\n1️⃣ 标准总结:")
    summary = tool_manager.summarize_document(
        source_file="ml_intro.md",
        summary_type="standard"
    )
    print(summary)

    # 2. 要点总结
    print("\n2️⃣ 要点总结:")
    bullet_summary = tool_manager.summarize_document(
        source_file="ml_intro.md",
        summary_type="bullet_points"
    )
    print(bullet_summary)

    # 3. 基于查询的总结
    print("\n3️⃣ 基于查询的总结:")
    query_summary = tool_manager.summarize_document(
        query="深度学习",
        summary_type="standard"
    )
    print(query_summary)


def example_2_key_information_extraction():
    """示例2：关键信息提取"""
    print("\n" + "=" * 60)
    print("示例2：关键信息提取")
    print("=" * 60)

    # 初始化
    documents = load_and_process_documents("./data/documents")
    vector_store = VectorStoreManager(persist_directory="./data/vector_db_tools")
    vector_store.add_documents(documents)

    tool_manager = ToolManager(
        vector_store=vector_store,
        openai_api_key=OPENAI_API_KEY
    )

    # 1. 提取关键要点
    print("\n1️⃣ 提取关键要点:")
    key_points = tool_manager.extract_key_points(
        query="机器学习",
        num_points=5
    )
    for i, point in enumerate(key_points, 1):
        print(f"  {i}. {point}")

    # 2. 提取命名实体
    print("\n2️⃣ 提取命名实体:")
    entities = tool_manager.extract_entities(
        query="深度学习框架",
        entity_types=["框架/工具", "技术/方法", "组织"]
    )
    for entity_type, entity_list in entities.items():
        print(f"\n  {entity_type}:")
        for entity in entity_list:
            print(f"    - {entity}")


def example_3_document_comparison():
    """示例3：文档对比"""
    print("\n" + "=" * 60)
    print("示例3：文档对比")
    print("=" * 60)

    # 初始化
    documents = load_and_process_documents("./data/documents")
    vector_store = VectorStoreManager(persist_directory="./data/vector_db_tools")
    vector_store.add_documents(documents)

    tool_manager = ToolManager(
        vector_store=vector_store,
        openai_api_key=OPENAI_API_KEY
    )

    # 使用查询对比（如果有多个文档）
    print("\n📊 对比不同主题:")
    comparison = tool_manager.compare_documents(
        queries=["监督学习", "无监督学习"],
        aspect="方法和应用场景"
    )
    print(comparison)


def example_4_advanced_search():
    """示例4：高级文档搜索"""
    print("\n" + "=" * 60)
    print("示例4：高级文档搜索")
    print("=" * 60)

    # 初始化
    documents = load_and_process_documents("./data/documents")
    vector_store = VectorStoreManager(persist_directory="./data/vector_db_tools")
    vector_store.add_documents(documents)

    tool_manager = ToolManager(
        vector_store=vector_store,
        openai_api_key=OPENAI_API_KEY
    )

    # 1. 基本搜索
    print("\n1️⃣ 搜索 '神经网络':")
    results = tool_manager.search_documents(query="神经网络", k=3)
    for i, result in enumerate(results, 1):
        print(f"\n[{i}] 来源: {result['source']} (相似度: {result['score']:.4f})")
        print(f"内容: {result['content'][:150]}...")

    # 2. 在特定文件中搜索
    print("\n2️⃣ 在特定文件中搜索:")
    results = tool_manager.search_documents(
        query="应用",
        k=3,
        source_file="ml_intro.md"
    )
    for i, result in enumerate(results, 1):
        print(f"\n[{i}] {result['content'][:100]}...")


def example_5_complete_workflow():
    """示例5：完整工作流 - 分析一个研究主题"""
    print("\n" + "=" * 60)
    print("示例5：完整分析工作流")
    print("=" * 60)

    # 初始化
    documents = load_and_process_documents("./data/documents")
    vector_store = VectorStoreManager(persist_directory="./data/vector_db_tools")
    vector_store.add_documents(documents)

    tool_manager = ToolManager(
        vector_store=vector_store,
        openai_api_key=OPENAI_API_KEY
    )

    topic = "深度学习"

    # 步骤1: 搜索相关内容
    print(f"\n📌 步骤1: 搜索 '{topic}' 相关内容")
    search_results = tool_manager.search_documents(query=topic, k=5)
    print(f"找到 {len(search_results)} 个相关段落")

    # 步骤2: 提取关键要点
    print(f"\n📌 步骤2: 提取关键要点")
    key_points = tool_manager.extract_key_points(query=topic, num_points=5)
    print("\n关键要点:")
    for i, point in enumerate(key_points, 1):
        print(f"  {i}. {point}")

    # 步骤3: 提取实体
    print(f"\n📌 步骤3: 提取相关实体")
    entities = tool_manager.extract_entities(
        query=topic,
        entity_types=["技术/方法", "框架/工具"]
    )
    for entity_type, entity_list in entities.items():
        print(f"\n{entity_type}: {', '.join(entity_list)}")

    # 步骤4: 生成总结
    print(f"\n📌 步骤4: 生成主题总结")
    summary = tool_manager.summarize_document(
        query=topic,
        summary_type="bullet_points"
    )
    print(summary)


def example_6_tool_chaining():
    """示例6：工具链式调用"""
    print("\n" + "=" * 60)
    print("示例6：工具链式调用")
    print("=" * 60)

    # 初始化
    documents = load_and_process_documents("./data/documents")
    vector_store = VectorStoreManager(persist_directory="./data/vector_db_tools")
    vector_store.add_documents(documents)

    tool_manager = ToolManager(
        vector_store=vector_store,
        openai_api_key=OPENAI_API_KEY
    )

    # 场景：分析并对比机器学习的不同类型
    print("\n🎯 任务：分析并对比机器学习的三种主要类型\n")

    types = ["监督学习", "无监督学习", "强化学习"]

    # 为每种类型提取关键信息
    analysis = {}
    for ml_type in types:
        print(f"\n分析 {ml_type}...")

        # 1. 搜索相关内容
        results = tool_manager.search_documents(query=ml_type, k=3)

        # 2. 提取关键要点
        points = tool_manager.extract_key_points(query=ml_type, num_points=3)

        analysis[ml_type] = {
            "results_count": len(results),
            "key_points": points
        }

    # 显示分析结果
    print("\n" + "=" * 60)
    print("分析结果")
    print("=" * 60)

    for ml_type, info in analysis.items():
        print(f"\n【{ml_type}】")
        print("关键要点:")
        for i, point in enumerate(info['key_points'], 1):
            print(f"  {i}. {point}")

    # 最后进行对比
    print("\n" + "=" * 60)
    print("综合对比")
    print("=" * 60)
    comparison = tool_manager.compare_documents(
        queries=types,
        aspect="特点和应用场景"
    )
    print(comparison)


if __name__ == "__main__":
    if not OPENAI_API_KEY:
        print("错误：请先配置OPENAI_API_KEY环境变量")
        exit(1)

    print("\n" + "=" * 60)
    print("Phase 2 工具示例")
    print("=" * 60)
    print("\n选择要运行的示例：")
    print("1. 文档总结")
    print("2. 关键信息提取")
    print("3. 文档对比")
    print("4. 高级搜索")
    print("5. 完整分析工作流")
    print("6. 工具链式调用")
    print("7. 运行所有示例")

    choice = input("\n请输入选项 (1-7): ").strip()

    examples = {
        "1": example_1_document_summarization,
        "2": example_2_key_information_extraction,
        "3": example_3_document_comparison,
        "4": example_4_advanced_search,
        "5": example_5_complete_workflow,
        "6": example_6_tool_chaining
    }

    if choice == "7":
        for example_func in examples.values():
            try:
                example_func()
                print("\n" + "=" * 60 + "\n")
            except Exception as e:
                print(f"\n错误：{e}")
    elif choice in examples:
        try:
            examples[choice]()
        except Exception as e:
            print(f"\n错误：{e}")
    else:
        print("无效选项")
