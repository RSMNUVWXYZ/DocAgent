"""
Smart Research Assistant - Phase 3: RAG + Tools + LangGraph
主程序入口
"""
import os
from pathlib import Path
from dotenv import load_dotenv
import argparse
import logging

from src.rag import (
    DocumentProcessor,
    VectorStoreManager,
    RAGRetriever
)
from src.tools import ToolManager
from src.graph import GraphNodes, ResearchWorkflow
from src.memory import ConversationMemory, ContextManager, SessionManager
from src.config import get_current_provider, get_model_info

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ResearchAssistant:
    """研究助手主类"""

    def __init__(
        self,
        openai_api_key: str,
        data_dir: str = "./data/documents",
        vector_db_dir: str = "./data/vector_db",
        use_openai_embeddings: bool = False,
        enable_memory: bool = False,
        memory_dir: str = "./data/memory",
        max_turns: int = 10
    ):
        """
        初始化研究助手

        Args:
            openai_api_key: OpenAI API密钥
            data_dir: 文档目录
            vector_db_dir: 向量数据库目录
            use_openai_embeddings: 是否使用OpenAI嵌入
            enable_memory: 是否启用Memory系统（Phase 4）
            memory_dir: Memory存储目录
            max_turns: 保留的最大对话轮数
        """
        self.openai_api_key = openai_api_key
        self.data_dir = Path(data_dir)
        self.vector_db_dir = Path(vector_db_dir)
        self.enable_memory = enable_memory

        # 初始化组件
        self.doc_processor = DocumentProcessor()
        self.vector_store = VectorStoreManager(
            persist_directory=str(self.vector_db_dir),
            use_openai=use_openai_embeddings,
            openai_api_key=openai_api_key if use_openai_embeddings else None
        )
        self.rag = None
        self.tool_manager = None
        self.workflow = None  # LangGraph工作流

        # Memory组件（Phase 4）
        self.session_manager = None
        self.conversation_memory = None
        self.context_manager = None

        if enable_memory:
            self.session_manager = SessionManager(
                storage_dir=memory_dir,
                max_turns=max_turns,
                enable_summarization=False
            )
            logger.info(f"Memory system enabled (dir={memory_dir}, max_turns={max_turns})")

        # 显示模型配置信息
        model_info = get_model_info()
        logger.info(f"Model provider: {model_info['provider']}")
        if model_info.get('model'):
            logger.info(f"Model: {model_info['model']}")

        logger.info("Research Assistant initialized")

    def index_documents(self, path: str = None):
        """
        索引文档

        Args:
            path: 文档路径（文件或目录），默认使用data_dir
        """
        path = path or str(self.data_dir)

        logger.info(f"Processing documents from: {path}")

        # 加载和处理文档
        documents = self.doc_processor.process_documents(path)

        if not documents:
            logger.warning("No documents found!")
            return

        # 显示统计信息
        stats = self.doc_processor.get_document_stats(documents)
        logger.info(f"Document stats: {stats}")

        # 添加到向量数据库
        self.vector_store.add_documents(documents)

        logger.info("✓ Documents indexed successfully!")

        # 初始化RAG检索器
        self._init_rag()

    def _init_rag(self):
        """初始化RAG检索器、工具管理器和LangGraph工作流"""
        if self.vector_store.vectorstore is None:
            logger.warning("Vector store is empty. Please index documents first.")
            return

        self.rag = RAGRetriever(
            vector_store_manager=self.vector_store,
            openai_api_key=self.openai_api_key
        )
        logger.info("RAG retriever initialized")

        # 初始化工具管理器
        self.tool_manager = ToolManager(
            vector_store=self.vector_store,
            openai_api_key=self.openai_api_key
        )
        logger.info("Tool manager initialized")

        # 初始化LangGraph工作流
        graph_nodes = GraphNodes(
            vector_store=self.vector_store,
            tool_manager=self.tool_manager,
            openai_api_key=self.openai_api_key
        )

        # Phase 4: 添加Memory支持
        if self.enable_memory and self.session_manager:
            if not self.session_manager.current_session_id:
                # 创建新会话
                self.session_manager.create_session()
            self.conversation_memory, self.context_manager = self.session_manager.get_current_session()
            self.workflow = ResearchWorkflow(
                graph_nodes=graph_nodes,
                conversation_memory=self.conversation_memory,
                context_manager=self.context_manager
            )
            logger.info("LangGraph workflow initialized with Memory support")
        else:
            self.workflow = ResearchWorkflow(graph_nodes=graph_nodes)
            logger.info("LangGraph workflow initialized")

    def ask(self, question: str) -> str:
        """
        提问

        Args:
            question: 用户问题

        Returns:
            格式化的答案
        """
        if self.rag is None:
            self._init_rag()

        if self.rag is None:
            return "错误：请先索引文档（使用 --index 参数）"

        response = self.rag.query(question)
        return self.rag.format_response(response)

    def ask_with_workflow(self, question: str, verbose: bool = False) -> str:
        """
        使用LangGraph工作流回答问题（Phase 3新功能）

        Args:
            question: 用户问题
            verbose: 是否显示详细步骤

        Returns:
            格式化的答案
        """
        if self.workflow is None:
            self._init_rag()

        if self.workflow is None:
            return "错误：请先索引文档"

        # 执行工作流
        result = self.workflow.run(question, verbose=verbose)

        # 格式化输出
        output = f"问题：{question}\n\n"

        if verbose:
            output += f"识别意图：{result.get('intent', 'unknown')} "
            output += f"(置信度: {result.get('intent_confidence', 0.0):.2f})\n"
            if result.get('keywords'):
                output += f"关键词：{', '.join(result['keywords'])}\n"
            if result.get('target_files'):
                output += f"目标文件：{', '.join(result['target_files'])}\n"
            output += "\n"

        output += f"回答：{result.get('answer', '无法生成回答')}\n"

        if result.get('sources'):
            output += f"\n来源文档：\n"
            for source in result['sources']:
                output += f"  - {source}\n"

        if verbose and result.get('steps'):
            output += f"\n执行步骤：\n"
            for i, step in enumerate(result['steps'], 1):
                output += f"  {i}. {step}\n"

        if result.get('error'):
            output += f"\n⚠️  警告：{result['error']}\n"

        return output

    def use_tool(self, tool_name: str, **kwargs) -> str:
        """
        使用工具

        Args:
            tool_name: 工具名称
            **kwargs: 工具参数

        Returns:
            工具执行结果
        """
        if self.tool_manager is None:
            self._init_rag()

        if self.tool_manager is None:
            return "错误：请先索引文档"

        result = self.tool_manager.execute_tool(tool_name, **kwargs)

        # 格式化结果
        if isinstance(result, list):
            if not result:
                return "未找到结果。"
            return "\n".join([f"{i+1}. {item}" for i, item in enumerate(result)])
        elif isinstance(result, dict):
            formatted = ""
            for key, value in result.items():
                if isinstance(value, list):
                    formatted += f"\n{key}:\n"
                    formatted += "\n".join([f"  - {item}" for item in value])
                    formatted += "\n"
                else:
                    formatted += f"{key}: {value}\n"
            return formatted
        else:
            return str(result)

    def list_tools(self):
        """列出所有可用工具"""
        if self.tool_manager is None:
            self._init_rag()

        if self.tool_manager is None:
            print("错误：请先索引文档")
            return

        print("\n" + "=" * 60)
        print("可用工具列表")
        print("=" * 60)

        tools = self.tool_manager.get_available_tools()
        for i, tool in enumerate(tools, 1):
            description = self.tool_manager.get_tool_description(tool)
            print(f"{i}. {tool}")
            print(f"   {description}\n")

        print("=" * 60)

    def interactive_mode(self, use_workflow: bool = False):
        """
        交互模式

        Args:
            use_workflow: 是否使用LangGraph工作流（Phase 3）
        """
        phase = "Phase 4 (Memory系统)" if self.enable_memory else "Phase 3"
        mode_name = "LangGraph工作流" if use_workflow else "标准模式"
        print("\n" + "=" * 60)
        print(f"智能研究助手 - 交互模式 ({phase} - {mode_name})")
        print("=" * 60)
        print("输入问题开始对话，输入 'quit' 或 'exit' 退出")
        print("特殊命令：")
        print("  stats - 显示统计信息")
        print("  tools - 列出所有可用工具")
        if self.enable_memory:
            print("  memory - 显示Memory统计")
            print("  save - 保存当前会话")
        if not use_workflow:
            print("  /summarize <file> - 总结文档")
            print("  /compare <file1> <file2> - 对比文档")
            print("  /keypoints <query> - 提取关键要点")
        else:
            print("\n📊 工作流模式：自动识别意图，智能路由到合适的处理流程")
        if self.enable_memory:
            print("💾 Memory系统：已启用多轮对话记忆")
        print("=" * 60 + "\n")

        if self.rag is None:
            self._init_rag()

        if self.rag is None:
            print("错误：向量数据库为空。请先索引文档。")
            return

        # 显示数据库统计
        stats = self.vector_store.get_stats()
        print(f"📚 已索引文档数量: {stats.get('total_documents', 0)}")
        print(f"💾 向量数据库: {stats.get('persist_directory', 'N/A')}")

        # 显示Memory状态（Phase 4）
        if self.enable_memory and self.session_manager:
            print(f"🧠 会话ID: {self.session_manager.current_session_id}")
            if self.conversation_memory:
                mem_stats = self.conversation_memory.get_statistics()
                print(f"💬 对话轮数: {mem_stats['turns']}")
        print()

        while True:
            try:
                question = input("\n🤔 你的问题: ").strip()

                if not question:
                    continue

                if question.lower() in ['quit', 'exit', 'q']:
                    # Phase 4: 退出前保存会话
                    if self.enable_memory and self.session_manager:
                        print("\n💾 保存会话中...")
                        self.session_manager.save_current_session()
                        print("✅ 会话已保存")
                    print("\n再见！")
                    break

                # 特殊命令
                if question.lower() == 'stats':
                    print(f"\n📊 统计信息:")
                    for key, value in stats.items():
                        print(f"  {key}: {value}")
                    continue

                if question.lower() == 'tools':
                    self.list_tools()
                    continue

                # Phase 4: Memory统计命令
                if question.lower() == 'memory':
                    if self.enable_memory:
                        self._show_memory_stats()
                    else:
                        print("⚠️  Memory系统未启用")
                    continue

                # Phase 4: 保存会话命令
                if question.lower() == 'save':
                    if self.enable_memory and self.session_manager:
                        self.session_manager.save_current_session()
                        print("✅ 会话已保存")
                    else:
                        print("⚠️  Memory系统未启用")
                    continue

                # 工具命令处理
                if question.startswith('/'):
                    if use_workflow:
                        print("⚠️  工作流模式下无需使用/命令，直接提问即可自动识别意图")
                        continue
                    self._handle_tool_command(question)
                    continue

                # 执行查询
                print("\n🔍 处理中...\n")
                if use_workflow:
                    # 使用LangGraph工作流
                    response = self.ask_with_workflow(question, verbose=True)
                else:
                    # 使用传统RAG
                    response = self.ask(question)
                print(response)

            except KeyboardInterrupt:
                print("\n\n再见！")
                break
            except Exception as e:
                logger.error(f"Error: {e}")
                print(f"\n❌ 错误: {e}")

    def show_stats(self):
        """显示统计信息"""
        stats = self.vector_store.get_stats()
        print("\n" + "=" * 60)
        print("数据库统计信息")
        print("=" * 60)
        for key, value in stats.items():
            print(f"{key}: {value}")
        print("=" * 60)

    def _show_memory_stats(self):
        """显示Memory统计信息（Phase 4）"""
        if not self.enable_memory:
            print("Memory系统未启用")
            return

        print("\n" + "=" * 60)
        print("Memory系统统计")
        print("=" * 60)

        # 会话信息
        if self.session_manager:
            print(f"会话ID: {self.session_manager.current_session_id}")

        # 对话记忆统计
        if self.conversation_memory:
            print("\n[对话记忆]")
            mem_stats = self.conversation_memory.get_statistics()
            for key, value in mem_stats.items():
                print(f"  {key}: {value}")

        # 上下文管理器统计
        if self.context_manager:
            print("\n[上下文管理]")
            ctx_stats = self.context_manager.get_statistics()
            for key, value in ctx_stats.items():
                print(f"  {key}: {value}")

            print("\n[用户偏好]")
            for key, value in self.context_manager.preferences.items():
                print(f"  {key}: {value}")

            if self.context_manager.metadata.get("active_documents"):
                print("\n[活跃文档]")
                for doc in self.context_manager.metadata["active_documents"]:
                    print(f"  - {doc}")

        # 存储统计
        if self.session_manager:
            print("\n[存储统计]")
            store_stats = self.session_manager.store.get_statistics()
            for key, value in store_stats.items():
                print(f"  {key}: {value}")

        print("=" * 60)

    def _handle_tool_command(self, command: str):
        """处理工具命令"""
        parts = command[1:].split()  # 去掉开头的 /
        if not parts:
            print("错误：无效命令")
            return

        tool_cmd = parts[0].lower()

        try:
            if tool_cmd == 'summarize':
                if len(parts) < 2:
                    print("用法: /summarize <file_name>")
                    return
                file_name = ' '.join(parts[1:])
                print(f"\n📝 正在总结文档: {file_name}...\n")
                result = self.use_tool('summarize_document', source_file=file_name)
                print(result)

            elif tool_cmd == 'compare':
                if len(parts) < 3:
                    print("用法: /compare <file1> <file2> [file3...]")
                    return
                files = parts[1:]
                print(f"\n🔍 正在对比 {len(files)} 个文档...\n")
                result = self.use_tool('compare_documents', source_files=files)
                print(result)

            elif tool_cmd == 'keypoints':
                if len(parts) < 2:
                    print("用法: /keypoints <query_or_file>")
                    return
                query = ' '.join(parts[1:])
                print(f"\n🎯 正在提取关键要点: {query}...\n")
                result = self.use_tool('extract_key_points', query=query, num_points=5)
                print(result)

            elif tool_cmd == 'citations':
                if len(parts) < 2:
                    print("用法: /citations <file_name>")
                    return
                file_name = ' '.join(parts[1:])
                print(f"\n📚 正在提取引用: {file_name}...\n")
                result = self.use_tool('extract_citations', source_file=file_name)
                print(result)

            elif tool_cmd == 'entities':
                if len(parts) < 2:
                    print("用法: /entities <query_or_file>")
                    return
                query = ' '.join(parts[1:])
                print(f"\n🏷️  正在提取实体: {query}...\n")
                result = self.use_tool('extract_entities', query=query)
                print(result)

            elif tool_cmd == 'search':
                if len(parts) < 2:
                    print("用法: /search <query>")
                    return
                query = ' '.join(parts[1:])
                print(f"\n🔍 正在搜索: {query}...\n")
                results = self.tool_manager.search_documents(query, k=5)
                for i, res in enumerate(results, 1):
                    print(f"[{i}] 来源: {res['source']} (相似度: {res['score']:.4f})")
                    print(f"内容: {res['content'][:200]}...")
                    print("-" * 60)

            else:
                print(f"未知命令: /{tool_cmd}")
                print("可用命令: summarize, compare, keypoints, citations, entities, search")

        except Exception as e:
            logger.error(f"Tool command error: {e}")
            print(f"❌ 错误: {e}")


def main():
    """主函数"""
    # 加载环境变量
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="智能研究助手 - Phase 3: RAG + Tools + LangGraph"
    )

    parser.add_argument(
        '--index',
        type=str,
        help='索引文档（提供文件或目录路径）'
    )

    parser.add_argument(
        '--query',
        type=str,
        help='执行单次查询'
    )

    parser.add_argument(
        '--interactive',
        action='store_true',
        help='进入交互模式'
    )

    parser.add_argument(
        '--workflow',
        action='store_true',
        help='使用LangGraph工作流（智能意图识别和路由）'
    )

    parser.add_argument(
        '--stats',
        action='store_true',
        help='显示数据库统计信息'
    )

    parser.add_argument(
        '--use-openai-embeddings',
        action='store_true',
        help='使用OpenAI嵌入（默认使用本地模型）'
    )

    parser.add_argument(
        '--data-dir',
        type=str,
        default='./data/documents',
        help='文档目录（默认: ./data/documents）'
    )

    parser.add_argument(
        '--vector-db-dir',
        type=str,
        default='./data/vector_db',
        help='向量数据库目录（默认: ./data/vector_db）'
    )

    args = parser.parse_args()

    # 获取OpenAI API密钥
    openai_api_key = os.getenv('OPENAI_API_KEY')
    if not openai_api_key:
        print("错误：未找到OPENAI_API_KEY环境变量")
        print("请创建 .env 文件并添加: OPENAI_API_KEY=your-api-key")
        return

    # 初始化助手
    assistant = ResearchAssistant(
        openai_api_key=openai_api_key,
        data_dir=args.data_dir,
        vector_db_dir=args.vector_db_dir,
        use_openai_embeddings=args.use_openai_embeddings
    )

    # 执行操作
    if args.index:
        assistant.index_documents(args.index)

    if args.query:
        if args.workflow:
            response = assistant.ask_with_workflow(args.query, verbose=True)
        else:
            response = assistant.ask(args.query)
        print(response)

    if args.stats:
        assistant.show_stats()

    if args.interactive:
        assistant.interactive_mode(use_workflow=args.workflow)

    # 如果没有任何参数，显示帮助
    if not any([args.index, args.query, args.stats, args.interactive]):
        parser.print_help()
        print("\n💡 快速开始:")
        print("  1. 创建 .env 文件并添加 OPENAI_API_KEY")
        print("  2. 将文档放入 ./data/documents 目录")
        print("  3. 运行: python main.py --index ./data/documents")
        print("  4. 运行: python main.py --interactive")
        print("\n🚀 Phase 3新功能:")
        print("  使用LangGraph工作流（智能意图识别和自动路由）：")
        print("  python main.py --interactive --workflow")


if __name__ == "__main__":
    main()
