"""
Phase 4 示例：Memory系统 - 多轮对话和上下文管理

展示如何使用对话记忆和会话上下文：
1. 多轮对话连续性
2. 会话持久化和恢复
3. 用户偏好管理
4. 上下文感知的查询
"""

import os
from dotenv import load_dotenv

from src.rag import DocumentProcessor, VectorStoreManager
from src.tools import ToolManager
from src.graph import GraphNodes, ResearchWorkflow
from src.memory import ConversationMemory, ContextManager, SessionManager

# 加载环境变量
load_dotenv()

# 配置
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
VECTOR_DB_DIR = "./data/vector_db_phase4"
MEMORY_DIR = "./data/memory"


def example1_basic_memory():
    """示例1：基础对话记忆 - 多轮对话"""
    print("\n" + "="*70)
    print("示例 1: 基础对话记忆 - 多轮连续对话")
    print("="*70)

    # 初始化组件
    print("\n[1] 初始化系统...")
    vector_store = VectorStoreManager(
        persist_directory=VECTOR_DB_DIR,
        use_openai=False
    )

    tool_manager = ToolManager(
        vector_store=vector_store,
        openai_api_key=OPENAI_API_KEY
    )

    graph_nodes = GraphNodes(
        vector_store=vector_store,
        tool_manager=tool_manager,
        openai_api_key=OPENAI_API_KEY
    )

    # 创建Memory组件
    conversation = ConversationMemory(max_turns=5)  # 保留最近5轮对话
    context = ContextManager()

    # 创建带Memory的工作流
    workflow = ResearchWorkflow(
        graph_nodes=graph_nodes,
        conversation_memory=conversation,
        context_manager=context
    )

    # 多轮对话
    questions = [
        "什么是机器学习？",
        "它有哪些主要类型？",  # 引用前文"机器学习"
        "给我详细解释第一种",  # 引用前文"类型"
    ]

    print("\n[2] 开始多轮对话...")
    for i, question in enumerate(questions, 1):
        print(f"\n--- 轮次 {i} ---")
        print(f"用户: {question}")

        result = workflow.run(question, verbose=False)

        print(f"助手: {result['answer'][:200]}...")
        print(f"来源: {', '.join(result['sources'])}")

    # 查看对话历史
    print("\n[3] 对话历史统计:")
    stats = conversation.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    # 查看上下文信息
    print("\n[4] 会话上下文:")
    context_info = context.get_context_info()
    print(f"  会话ID: {context_info['session_id']}")
    print(f"  查询次数: {context_info['total_queries']}")
    print(f"  活跃文档: {context_info['active_documents']}")


def example2_session_persistence():
    """示例2：会话持久化 - 保存和恢复会话"""
    print("\n" + "="*70)
    print("示例 2: 会话持久化 - 保存和恢复")
    print("="*70)

    # 创建SessionManager
    session_mgr = SessionManager(
        storage_dir=MEMORY_DIR,
        max_turns=10,
        enable_summarization=False
    )

    # 场景1：创建新会话并进行对话
    print("\n[场景1] 创建新会话...")
    session_id = session_mgr.create_session()
    print(f"会话ID: {session_id}")

    conversation, context = session_mgr.get_current_session()

    # 初始化工作流组件
    vector_store = VectorStoreManager(persist_directory=VECTOR_DB_DIR, use_openai=False)
    tool_manager = ToolManager(vector_store=vector_store, openai_api_key=OPENAI_API_KEY)
    graph_nodes = GraphNodes(vector_store=vector_store, tool_manager=tool_manager, openai_api_key=OPENAI_API_KEY)

    workflow = ResearchWorkflow(
        graph_nodes=graph_nodes,
        conversation_memory=conversation,
        context_manager=context
    )

    # 进行一些对话
    questions = [
        "总结一下深度学习的主要内容",
        "它和传统机器学习有什么区别？"
    ]

    for question in questions:
        print(f"\n用户: {question}")
        result = workflow.run(question, verbose=False)
        print(f"助手: {result['answer'][:150]}...")

    # 保存会话
    print(f"\n[保存会话] 保存到: {MEMORY_DIR}")
    session_mgr.save_current_session()
    session_mgr.close_session(save=False)  # 已经保存过了

    # 场景2：恢复之前的会话
    print(f"\n[场景2] 恢复会话 {session_id}...")
    success = session_mgr.load_session(session_id)

    if success:
        conversation, context = session_mgr.get_current_session()

        print(f"恢复成功！")
        print(f"  历史消息数: {conversation.total_messages}")
        print(f"  查询次数: {context.metadata['total_queries']}")

        # 继续对话（带上下文）
        print(f"\n继续之前的对话...")
        workflow = ResearchWorkflow(
            graph_nodes=graph_nodes,
            conversation_memory=conversation,
            context_manager=context
        )

        result = workflow.run("那神经网络的核心原理是什么？", verbose=False)
        print(f"用户: 那神经网络的核心原理是什么？")
        print(f"助手: {result['answer'][:150]}...")

        # 再次保存
        session_mgr.save_current_session()


def example3_context_awareness():
    """示例3：上下文感知 - 用户偏好和活跃文档"""
    print("\n" + "="*70)
    print("示例 3: 上下文感知 - 偏好和活跃文档管理")
    print("="*70)

    # 创建Memory组件
    conversation = ConversationMemory(max_turns=10)
    context = ContextManager()

    # 设置用户偏好
    print("\n[1] 设置用户偏好...")
    context.update_preferences({
        "summary_style": "bullet_points",  # 偏好要点式总结
        "citation_format": "IEEE",         # IEEE引用格式
        "max_context_turns": 5,            # 上下文包含5轮对话
    })
    print(f"  总结风格: {context.get_preference('summary_style')}")
    print(f"  引用格式: {context.get_preference('citation_format')}")

    # 管理活跃文档
    print("\n[2] 管理活跃文档...")
    context.add_active_document("ml_intro.md")
    context.add_active_document("deep_learning.md")
    print(f"  活跃文档: {context.get_active_documents()}")

    # 添加讨论主题
    context.add_topic("机器学习基础")
    context.add_topic("深度学习")

    # 查看完整上下文
    print("\n[3] 上下文字符串（用于LLM）:")
    print(context.get_context_string())

    # 使用临时变量（跨轮对话共享数据）
    print("\n[4] 临时变量（跨对话共享）...")
    context.set_variable("last_search_topic", "CNN")
    context.set_variable("comparison_items", ["CNN", "RNN"])

    print(f"  last_search_topic: {context.get_variable('last_search_topic')}")
    print(f"  comparison_items: {context.get_variable('comparison_items')}")

    # 统计信息
    print("\n[5] 上下文统计:")
    stats = context.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")


def example4_memory_management():
    """示例4：Memory管理 - 查看和清理会话"""
    print("\n" + "="*70)
    print("示例 4: Memory管理 - 会话列表和清理")
    print("="*70)

    session_mgr = SessionManager(storage_dir=MEMORY_DIR)

    # 查看所有会话
    print("\n[1] 所有会话列表:")
    sessions = session_mgr.store.list_sessions()

    if sessions:
        for i, session in enumerate(sessions, 1):
            print(f"\n会话 {i}:")
            print(f"  ID: {session['session_id']}")
            print(f"  创建时间: {session['created_at']}")
            print(f"  更新时间: {session['updated_at']}")
            print(f"  查询次数: {session.get('total_queries', 0)}")
            print(f"  消息数: {session.get('message_count', 0)}")
    else:
        print("  暂无会话")

    # 存储统计
    print("\n[2] 存储统计:")
    stats = session_mgr.store.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    # 清理旧会话（可选）
    # print("\n[3] 清理30天前的会话...")
    # deleted = session_mgr.store.cleanup_old_sessions(days=30)
    # print(f"  删除了 {deleted} 个会话")


def example5_conversation_context():
    """示例5：对话上下文字符串 - 用于LLM Prompt"""
    print("\n" + "="*70)
    print("示例 5: 对话上下文格式化 - 用于LLM")
    print("="*70)

    conversation = ConversationMemory(max_turns=5)

    # 模拟一些对话
    conversation.add_user_message("什么是CNN？")
    conversation.add_assistant_message("CNN是卷积神经网络...")

    conversation.add_user_message("它有什么优点？")
    conversation.add_assistant_message("CNN的优点包括：1. 参数共享 2. 局部连接...")

    conversation.add_user_message("和RNN比较呢？")
    conversation.add_assistant_message("CNN适合处理空间数据，RNN适合序列数据...")

    # 获取上下文字符串（用于LLM）
    print("\n[对话上下文字符串]（最近2轮）:")
    context_str = conversation.get_context_string(last_n_turns=2)
    print(context_str)

    # 查看对话对
    print("\n[对话对列表]:")
    pairs = conversation.get_conversation_pairs()
    for i, (user_msg, asst_msg) in enumerate(pairs, 1):
        print(f"\n轮次 {i}:")
        print(f"  用户: {user_msg.content[:50]}...")
        print(f"  助手: {asst_msg.content[:50]}...")


if __name__ == "__main__":
    print("\n" + "🚀 Phase 4 Memory系统示例".center(70))
    print("=" * 70)

    try:
        # 运行所有示例
        example1_basic_memory()
        example2_session_persistence()
        example3_context_awareness()
        example4_memory_management()
        example5_conversation_context()

        print("\n" + "="*70)
        print("✅ 所有示例运行完成！".center(70))
        print("="*70)

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
