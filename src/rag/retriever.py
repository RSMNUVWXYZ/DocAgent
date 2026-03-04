"""
RAG Retriever Module
实现检索增强生成（RAG）功能
"""
from typing import List, Optional, Dict, Any
import logging

from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import RetrievalQA
from langchain_openai import ChatOpenAI

from .vector_store import VectorStoreManager
from ..config import get_llm_for_rag

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGRetriever:
    """RAG检索器：整合检索和生成"""

    # 默认提示词模板
    DEFAULT_PROMPT_TEMPLATE = """你是一个智能研究助手。请基于以下提供的上下文来回答问题。

上下文信息：
{context}

问题：{question}

请遵循以下原则：
1. 如果上下文中有相关信息，请基于上下文回答
2. 如果上下文中没有足够信息，请明确说明
3. 回答要准确、简洁、有条理
4. 如果可以，请引用来源文档

回答："""

    def __init__(
        self,
        vector_store_manager: VectorStoreManager,
        llm_model: str = None,
        openai_api_key: Optional[str] = None,
        temperature: float = 0.0,
        retrieval_k: int = 4,
        prompt_template: Optional[str] = None
    ):
        """
        初始化RAG检索器

        Args:
            vector_store_manager: 向量存储管理器
            llm_model: LLM模型名称（可选，从配置读取）
            openai_api_key: API密钥（可选，从配置读取）
            temperature: 生成温度
            retrieval_k: 检索的文档数量
            prompt_template: 自定义提示词模板
        """
        self.vector_store_manager = vector_store_manager
        self.retrieval_k = retrieval_k

        # 初始化LLM - 使用配置系统
        if openai_api_key:
            # 向后兼容：如果提供了 API key，使用传统方式
            self.llm = ChatOpenAI(
                model=llm_model or "gpt-3.5-turbo",
                temperature=temperature,
                openai_api_key=openai_api_key
            )
        else:
            # 使用配置系统（支持豆包等多种模型）
            self.llm = get_llm_for_rag(temperature=temperature)

        # 设置提示词模板
        template = prompt_template or self.DEFAULT_PROMPT_TEMPLATE
        self.prompt = PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )

        # 创建检索器
        self.retriever = self.vector_store_manager.get_retriever(
            search_kwargs={"k": self.retrieval_k}
        )

        # 创建RAG链
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": self.prompt}
        )

        logger.info(f"RAG Retriever initialized with model: {llm_model}")

    def query(self, question: str) -> Dict[str, Any]:
        """
        执行RAG查询

        Args:
            question: 用户问题

        Returns:
            包含答案和来源文档的字典
        """
        try:
            logger.info(f"Processing query: {question[:100]}...")

            result = self.qa_chain.invoke({"query": question})

            response = {
                "question": question,
                "answer": result["result"],
                "source_documents": result["source_documents"],
                "num_sources": len(result["source_documents"])
            }

            logger.info(f"Generated answer with {response['num_sources']} source documents")
            return response

        except Exception as e:
            logger.error(f"Error during query: {e}")
            raise

    def retrieve_documents(
        self,
        query: str,
        k: Optional[int] = None,
        with_scores: bool = False
    ) -> List[Document] | List[tuple[Document, float]]:
        """
        仅执行文档检索（不生成答案）

        Args:
            query: 查询文本
            k: 返回的文档数量
            with_scores: 是否返回相似度分数

        Returns:
            文档列表或(文档, 分数)元组列表
        """
        k = k or self.retrieval_k

        if with_scores:
            return self.vector_store_manager.similarity_search_with_score(
                query=query,
                k=k
            )
        else:
            return self.vector_store_manager.similarity_search(
                query=query,
                k=k
            )

    def format_response(self, response: Dict[str, Any], include_sources: bool = True) -> str:
        """
        格式化响应为可读文本

        Args:
            response: query()方法返回的响应字典
            include_sources: 是否包含来源信息

        Returns:
            格式化的文本
        """
        output = f"问题：{response['question']}\n\n"
        output += f"回答：{response['answer']}\n"

        if include_sources and response['source_documents']:
            output += f"\n来源文档（共{response['num_sources']}个）：\n"

            for i, doc in enumerate(response['source_documents'], 1):
                source = doc.metadata.get('source_file', 'Unknown')
                page = doc.metadata.get('page', 'N/A')
                content_preview = doc.page_content[:150].replace('\n', ' ')

                output += f"\n[{i}] 文件: {source}"
                if page != 'N/A':
                    output += f", 页码: {page}"
                output += f"\n    内容预览: {content_preview}...\n"

        return output

    def update_retrieval_k(self, k: int):
        """
        更新检索的文档数量

        Args:
            k: 新的文档数量
        """
        self.retrieval_k = k
        self.retriever = self.vector_store_manager.get_retriever(
            search_kwargs={"k": k}
        )
        # 重新创建QA链
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": self.prompt}
        )
        logger.info(f"Updated retrieval_k to {k}")


class SimpleRAG:
    """简化的RAG接口，适合快速使用"""

    def __init__(
        self,
        documents: List[Document],
        openai_api_key: str='',
        persist_directory: str = "./data/vector_db",
        use_openai_embeddings: bool = False
    ):
        """
        初始化简化RAG

        Args:
            documents: 文档列表
            openai_api_key: OpenAI API密钥
            persist_directory: 向量数据库目录
            use_openai_embeddings: 是否使用OpenAI嵌入（否则使用本地模型）
        """
        # 创建向量存储
        self.vector_store = VectorStoreManager(
            persist_directory=persist_directory,
            use_openai=use_openai_embeddings,
            openai_api_key=openai_api_key if use_openai_embeddings else None
        )
        self.vector_store.add_documents(documents)

        # 创建RAG检索器
        self.rag = RAGRetriever(
            vector_store_manager=self.vector_store,
            openai_api_key=openai_api_key
        )

    def ask(self, question: str, formatted: bool = True) -> str | Dict[str, Any]:
        """
        提问

        Args:
            question: 问题
            formatted: 是否返回格式化的文本（否则返回字典）

        Returns:
            答案文本或完整响应字典
        """
        response = self.rag.query(question)

        if formatted:
            return self.rag.format_response(response)
        else:
            return response
