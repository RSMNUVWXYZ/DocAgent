"""
示例脚本：演示如何使用RAG系统的编程接口
"""
import os
from dotenv import load_dotenv
from src.rag import (
    DocumentProcessor,
    VectorStoreManager,
    RAGRetriever,
    SimpleRAG,
    load_and_process_documents
)

# 加载环境变量
load_dotenv()
OPENAI_API_KEY=None

def example_1_simple_usage():
    """示例1：最简单的使用方式"""
    print("\n" + "=" * 60)
    print("示例1：使用SimpleRAG快速开始")
    print("=" * 60)

    # 加载文档
    documents = load_and_process_documents("./data/documents")
    if not documents:
        return

    # 创建RAG系统
    rag = SimpleRAG(
        documents=documents,
        use_openai_embeddings=False  # 使用免费的本地模型
    )

    # 提问
    questions = [
        "什么是机器学习？",
        "监督学习有哪些主要算法？",
        "深度学习的主要架构有哪些？"
    ]

    for question in questions:
        print(f"\n问题：{question}")
        answer = rag.ask(question)
        print(answer)
        print("-" * 60)


def example_2_step_by_step():
    """示例2：分步骤使用，更灵活"""
    print("\n" + "=" * 60)
    print("示例2：分步骤构建RAG系统")
    print("=" * 60)

    # 步骤1：处理文档
    print("\n步骤1：加载和处理文档...")
    doc_processor = DocumentProcessor(
        chunk_size=800,
        chunk_overlap=150
    )
    documents = doc_processor.process_documents("./data/documents")

    # 显示统计
    stats = doc_processor.get_document_stats(documents)
    print(f"  文档数量: {stats['total_documents']}")
    print(f"  总字符数: {stats['total_characters']}")
    print(f"  平均块大小: {stats['average_chunk_size']}")

    # 步骤2：创建向量存储
    print("\n步骤2：创建向量数据库...")
    vector_store = VectorStoreManager(
        persist_directory="./data/vector_db_example",
        collection_name="my_documents"
    )
    vector_store.add_documents(documents)

    # 步骤3：创建RAG检索器
    print("\n步骤3：初始化RAG检索器...")
    rag = RAGRetriever(
        vector_store_manager=vector_store,
        openai_api_key=OPENAI_API_KEY,
        retrieval_k=3
    )

    # 步骤4：提问
    print("\n步骤4：执行查询...")
    question = "机器学习的三种主要类型是什么？"
    response = rag.query(question)

    print(f"\n问题：{response['question']}")
    print(f"\n回答：{response['answer']}")
    print(f"\n来源文档数量：{response['num_sources']}")


def example_3_retrieval_only():
    """示例3：仅检索文档（不生成答案）"""
    print("\n" + "=" * 60)
    print("示例3：仅检索相关文档")
    print("=" * 60)

    # 加载文档
    documents = load_and_process_documents("./data/documents")

    # 创建向量存储
    vector_store = VectorStoreManager(
        persist_directory="./data/vector_db_retrieval"
    )
    vector_store.add_documents(documents)

    # 执行检索
    query = "深度学习"
    results = vector_store.similarity_search_with_score(query, k=3)

    print(f"\n查询：{query}")
    print(f"找到 {len(results)} 个相关文档：\n")

    for i, (doc, score) in enumerate(results, 1):
        print(f"[{i}] 相似度分数: {score:.4f}")
        print(f"来源: {doc.metadata.get('source_file', 'Unknown')}")
        print(f"内容预览: {doc.page_content[:200]}...")
        print("-" * 60)


def example_4_advanced_retrieval():
    """示例4：高级检索配置"""
    print("\n" + "=" * 60)
    print("示例4：高级检索配置")
    print("=" * 60)

    # 加载文档
    documents = load_and_process_documents("./data/documents")

    # 创建向量存储
    vector_store = VectorStoreManager(
        persist_directory="./data/vector_db_advanced"
    )
    vector_store.add_documents(documents)

    # 创建RAG检索器
    rag = RAGRetriever(
        vector_store_manager=vector_store,
        openai_api_key=OPENAI_API_KEY,
        llm_model="gpt-3.5-turbo",
        temperature=0.1,
        retrieval_k=5
    )

    # 自定义提示词
    custom_prompt = """你是一个机器学习专家。基于以下上下文回答问题。

上下文：
{context}

问题：{question}

请用简洁、专业的语言回答，并在适当时使用要点列表。

回答："""

    # 更新提示词（需要重新初始化）
    # 这里演示如何查询
    question = "解释什么是过拟合以及如何解决"
    response = rag.query(question)

    formatted = rag.format_response(response, include_sources=True)
    print(formatted)


def example_5_batch_questions():
    """示例5：批量问题处理"""
    print("\n" + "=" * 60)
    print("示例5：批量问题处理")
    print("=" * 60)

    # 创建RAG系统
    documents = load_and_process_documents("./data/documents")
    rag = SimpleRAG(
        documents=documents,
        openai_api_key=OPENAI_API_KEY
    )

    # 批量问题
    questions = [
        "什么是监督学习？",
        "列举3个机器学习的应用案例",
        "TensorFlow和PyTorch有什么区别？",
        "如何防止模型过拟合？"
    ]

    for i, question in enumerate(questions, 1):
        print(f"\n[{i}/{len(questions)}] {question}")
        answer = rag.ask(question, formatted=False)
        print(f"回答：{answer['answer']}\n")


if __name__ == "__main__":

    # 运行示例
    print("\n" + "=" * 60)
    print("RAG系统编程接口示例")
    print("=" * 60)
    print("\n选择要运行的示例：")
    print("1. 简单使用（推荐新手）")
    print("2. 分步骤构建")
    print("3. 仅检索文档")
    print("4. 高级配置")
    print("5. 批量问题处理")
    print("6. 运行所有示例")

    choice = input("\n请输入选项 (1-6): ").strip()

    examples = {
        "1": example_1_simple_usage,
        "2": example_2_step_by_step,
        "3": example_3_retrieval_only,
        "4": example_4_advanced_retrieval,
        "5": example_5_batch_questions
    }

    if choice == "6":
        for example_func in examples.values():
            try:
                example_func()
            except Exception as e:
                print(f"\n错误：{e}")
    elif choice in examples:
        try:
            examples[choice]()
        except Exception as e:
            print(f"\n错误：{e}")
    else:
        print("无效选项")
