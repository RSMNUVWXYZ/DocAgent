"""
Phase 3示例：LangGraph工作流演示
展示智能意图识别和自动路由的能力
"""
import os
from dotenv import load_dotenv
from src.rag import load_and_process_documents, VectorStoreManager
from src.tools import ToolManager
from src.graph import GraphNodes, ResearchWorkflow

# 加载环境变量
load_dotenv()
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')


def setup_workflow():
    """初始化工作流"""
    print("\n" + "=" * 60)
    print("初始化系统...")
    print("=" * 60)

    # 加载文档
    documents = load_and_process_documents("./data/documents")
    print(f"✓ 加载了 {len(documents)} 个文档块")

    # 创建向量存储
    vector_store = VectorStoreManager(persist_directory="./data/vector_db_phase3")
    vector_store.add_documents(documents)
    print(f"✓ 向量数据库已建立")

    # 创建工具管理器
    tool_manager = ToolManager(
        vector_store=vector_store,
        openai_api_key=OPENAI_API_KEY
    )
    print(f"✓ 工具管理器已初始化")

    # 创建图节点和工作流
    graph_nodes = GraphNodes(
        vector_store=vector_store,
        tool_manager=tool_manager,
        openai_api_key=OPENAI_API_KEY
    )
    workflow = ResearchWorkflow(graph_nodes=graph_nodes)
    print(f"✓ LangGraph工作流已创建\n")

    return workflow


def example_1_automatic_intent_recognition():
    """示例1：自动意图识别"""
    print("\n" + "=" * 60)
    print("示例1：自动意图识别")
    print("=" * 60)

    workflow = setup_workflow()

    # 测试不同类型的问题
    questions = [
        "什么是深度学习？",  # 应识别为QA
        "总结一下机器学习的主要内容",  # 应识别为SUMMARIZE
        "对比CNN和RNN的特点",  # 应识别为COMPARE
        "列出深度学习的关键要点",  # 应识别为KEYPOINTS
        "提取文档中提到的深度学习框架",  # 应识别为ENTITIES
    ]

    for i, question in enumerate(questions, 1):
        print(f"\n{'─' * 60}")
        print(f"问题 {i}: {question}")
        print('─' * 60)

        result = workflow.run(question, verbose=False)

        print(f"\n识别意图: {result['intent']} (置信度: {result['intent_confidence']:.2f})")
        print(f"\n回答:\n{result['answer'][:300]}...")

        if result.get('sources'):
            print(f"\n来源: {', '.join(result['sources'])}")


def example_2_workflow_steps():
    """示例2：工作流步骤追踪"""
    print("\n" + "=" * 60)
    print("示例2：工作流步骤追踪")
    print("=" * 60)

    workflow = setup_workflow()

    question = "Transformer架构有哪些关键创新？"

    print(f"\n问题: {question}\n")

    result = workflow.run(question, verbose=True)

    print(f"\n{'─' * 60}")
    print("工作流执行步骤:")
    print('─' * 60)
    for i, step in enumerate(result['steps'], 1):
        print(f"{i}. {step}")

    print(f"\n{'─' * 60}")
    print("最终结果:")
    print('─' * 60)
    print(result['answer'])


def example_3_compare_with_phase2():
    """示例3：对比Phase 2和Phase 3的处理方式"""
    print("\n" + "=" * 60)
    print("示例3：Phase 2 vs Phase 3 对比")
    print("=" * 60)

    workflow = setup_workflow()

    question = "对比监督学习和无监督学习的应用场景"

    print(f"\n问题: {question}\n")

    print("【Phase 2方式】需要手动指定工具:")
    print("  tool_manager.compare_documents(")
    print("    queries=['监督学习', '无监督学习'],")
    print("    aspect='应用场景'")
    print("  )")

    print("\n【Phase 3方式】自动识别和处理:")
    print("  workflow.run(question)")

    print(f"\n{'─' * 60}")
    print("执行Phase 3工作流...")
    print('─' * 60)

    result = workflow.run(question, verbose=True)

    print(f"\n意图识别: {result['intent']}")
    print(f"自动选择工具: {result.get('selected_tool', 'N/A')}")
    print(f"\n回答:\n{result['answer']}")


def example_4_complex_workflow():
    """示例4：复杂问题的智能路由"""
    print("\n" + "=" * 60)
    print("示例4：复杂问题的智能路由")
    print("=" * 60)

    workflow = setup_workflow()

    # 复杂问题：需要多步骤处理
    complex_questions = [
        {
            "question": "深度学习中使用了哪些优化器？列出主要的几个。",
            "expected_intent": "keypoints或entities"
        },
        {
            "question": "GAN是如何工作的？请总结其核心思想。",
            "expected_intent": "summarize或qa"
        },
        {
            "question": "PyTorch和TensorFlow各有什么特点？",
            "expected_intent": "compare"
        }
    ]

    for i, item in enumerate(complex_questions, 1):
        question = item['question']
        expected = item['expected_intent']

        print(f"\n{'─' * 60}")
        print(f"复杂问题 {i}:")
        print(f"问题: {question}")
        print(f"预期意图: {expected}")
        print('─' * 60)

        result = workflow.run(question, verbose=False)

        print(f"\n实际识别意图: {result['intent']}")
        print(f"执行路径: {' → '.join(result['steps'])}")
        print(f"\n回答:\n{result['answer'][:250]}...")


def example_5_streaming_workflow():
    """示例5：流式工作流（查看每个节点的输出）"""
    print("\n" + "=" * 60)
    print("示例5：流式工作流（逐节点展示）")
    print("=" * 60)

    workflow = setup_workflow()

    question = "列出深度学习的三个主要应用领域"

    print(f"\n问题: {question}\n")
    print('─' * 60)
    print("流式执行中...\n")

    for i, output in enumerate(workflow.stream(question), 1):
        node_name = list(output.keys())[0]
        node_result = output[node_name]

        print(f"[节点 {i}] {node_name}")

        if node_name == "intent_classifier":
            print(f"  → 意图: {node_result.get('intent')}")
            print(f"  → 关键词: {node_result.get('keywords')}")
        elif node_name == "retrieval":
            print(f"  → 检索到 {len(node_result.get('retrieved_docs', []))} 个文档")
        elif node_name == "tool_selector":
            print(f"  → 选择工具: {node_result.get('selected_tool')}")
        elif node_name == "tool_executor":
            result = node_result.get('tool_result')
            if result:
                print(f"  → 工具执行完成")
        elif node_name == "synthesis":
            print(f"  → 生成最终答案")

        print()


def example_6_error_handling():
    """示例6：错误处理和降级"""
    print("\n" + "=" * 60)
    print("示例6：错误处理")
    print("=" * 60)

    workflow = setup_workflow()

    # 可能导致问题的查询
    edge_case_questions = [
        "这是一个完全不相关的问题about quantum physics",
        "",  # 空问题
        "对比文件A和文件B",  # 不存在的文件
    ]

    for i, question in enumerate(edge_case_questions, 1):
        if not question:
            question = "(空字符串)"

        print(f"\n{'─' * 60}")
        print(f"边界情况 {i}: {question}")
        print('─' * 60)

        try:
            result = workflow.run(question, verbose=False)

            if result.get('error'):
                print(f"⚠️  检测到错误: {result['error']}")

            print(f"\n回答: {result.get('answer', '无回答')[:200]}...")

        except Exception as e:
            print(f"❌ 异常: {str(e)}")


if __name__ == "__main__":
    if not OPENAI_API_KEY:
        print("错误：请先配置OPENAI_API_KEY环境变量")
        exit(1)

    print("\n" + "=" * 60)
    print("Phase 3: LangGraph工作流示例")
    print("=" * 60)
    print("\n选择要运行的示例：")
    print("1. 自动意图识别")
    print("2. 工作流步骤追踪")
    print("3. Phase 2 vs Phase 3 对比")
    print("4. 复杂问题的智能路由")
    print("5. 流式工作流展示")
    print("6. 错误处理")
    print("7. 运行所有示例")

    choice = input("\n请输入选项 (1-7): ").strip()

    examples = {
        "1": example_1_automatic_intent_recognition,
        "2": example_2_workflow_steps,
        "3": example_3_compare_with_phase2,
        "4": example_4_complex_workflow,
        "5": example_5_streaming_workflow,
        "6": example_6_error_handling,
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
