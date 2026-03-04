"""
Vector Store Module
管理向量数据库和嵌入
"""
from typing import List, Optional, Dict, Any
from pathlib import Path
import logging

from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorStoreManager:
    """向量存储管理器"""

    def __init__(
        self,
        persist_directory: str = "./data/vector_db",
        collection_name: str = "research_documents",
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        use_openai: bool = False,
        openai_api_key: Optional[str] = None
    ):
        """
        初始化向量存储管理器

        Args:
            persist_directory: 持久化目录
            collection_name: 集合名称
            embedding_model: 嵌入模型名称
            use_openai: 是否使用OpenAI嵌入
            openai_api_key: OpenAI API密钥
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name

        # 初始化嵌入模型
        if use_openai:
            if not openai_api_key:
                raise ValueError("OpenAI API key is required when use_openai=True")
            self.embeddings = OpenAIEmbeddings(openai_api_key=openai_api_key)
            logger.info("Using OpenAI embeddings")
        else:
            # 使用本地的sentence-transformers模型
            self.embeddings = HuggingFaceEmbeddings(
                model_name=embedding_model,
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )
            logger.info(f"Using local embeddings: {embedding_model}")

        # 初始化或加载向量存储
        self.vectorstore: Optional[Chroma] = None
        self._load_or_create_vectorstore()

    def _load_or_create_vectorstore(self):
        """加载现有的向量存储或创建新的"""
        try:
            # 尝试加载现有的向量存储
            self.vectorstore = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=str(self.persist_directory)
            )
            logger.info(f"Loaded existing vectorstore from {self.persist_directory}")
        except Exception as e:
            logger.info(f"Creating new vectorstore: {e}")
            self.vectorstore = None

    def add_documents(self, documents: List[Document]) -> List[str]:
        """
        添加文档到向量存储

        Args:
            documents: Document对象列表

        Returns:
            文档ID列表
        """
        if not documents:
            logger.warning("No documents to add")
            return []

        try:
            if self.vectorstore is None:
                # 如果向量存储不存在，创建新的
                self.vectorstore = Chroma.from_documents(
                    documents=documents,
                    embedding=self.embeddings,
                    collection_name=self.collection_name,
                    persist_directory=str(self.persist_directory)
                )
                logger.info(f"Created new vectorstore with {len(documents)} documents")
            else:
                # 添加到现有向量存储
                ids = self.vectorstore.add_documents(documents)
                logger.info(f"Added {len(documents)} documents to vectorstore")
                return ids

            return []

        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            raise

    def similarity_search(
        self,
        query: str,
        k: int = 4,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """
        相似度搜索

        Args:
            query: 查询文本
            k: 返回的文档数量
            filter: 元数据过滤条件

        Returns:
            相关文档列表
        """
        if self.vectorstore is None:
            logger.warning("Vectorstore is empty")
            return []

        try:
            results = self.vectorstore.similarity_search(
                query=query,
                k=k,
                filter=filter
            )
            logger.info(f"Found {len(results)} similar documents for query: {query[:50]}...")
            return results

        except Exception as e:
            logger.error(f"Error during similarity search: {e}")
            raise

    def similarity_search_with_score(
        self,
        query: str,
        k: int = 4,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[tuple[Document, float]]:
        """
        带相似度分数的搜索

        Args:
            query: 查询文本
            k: 返回的文档数量
            filter: 元数据过滤条件

        Returns:
            (文档, 相似度分数)元组列表
        """
        if self.vectorstore is None:
            logger.warning("Vectorstore is empty")
            return []

        try:
            results = self.vectorstore.similarity_search_with_score(
                query=query,
                k=k,
                filter=filter
            )
            logger.info(f"Found {len(results)} similar documents with scores")
            return results

        except Exception as e:
            logger.error(f"Error during similarity search with score: {e}")
            raise

    def get_retriever(self, search_kwargs: Optional[Dict[str, Any]] = None):
        """
        获取检索器对象

        Args:
            search_kwargs: 搜索参数

        Returns:
            VectorStoreRetriever对象
        """
        if self.vectorstore is None:
            raise ValueError("Vectorstore is empty. Add documents first.")

        search_kwargs = search_kwargs or {"k": 4}

        retriever = self.vectorstore.as_retriever(
            search_kwargs=search_kwargs
        )

        logger.info(f"Created retriever with search_kwargs: {search_kwargs}")
        return retriever

    def delete_collection(self):
        """删除整个集合"""
        if self.vectorstore is not None:
            try:
                self.vectorstore.delete_collection()
                self.vectorstore = None
                logger.info(f"Deleted collection: {self.collection_name}")
            except Exception as e:
                logger.error(f"Error deleting collection: {e}")
                raise

    def get_stats(self) -> Dict[str, Any]:
        """
        获取向量存储统计信息

        Returns:
            统计信息字典
        """
        if self.vectorstore is None:
            return {
                'total_documents': 0,
                'collection_name': self.collection_name,
                'persist_directory': str(self.persist_directory)
            }

        try:
            collection = self.vectorstore._collection
            count = collection.count()

            return {
                'total_documents': count,
                'collection_name': self.collection_name,
                'persist_directory': str(self.persist_directory),
                'embedding_model': getattr(self.embeddings, 'model_name', 'openai')
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {'error': str(e)}


# 便捷函数
def create_vectorstore_from_documents(
    documents: List[Document],
    persist_directory: str = "./data/vector_db",
    use_openai: bool = False,
    openai_api_key: Optional[str] = None
) -> VectorStoreManager:
    """
    从文档创建向量存储

    Args:
        documents: Document对象列表
        persist_directory: 持久化目录
        use_openai: 是否使用OpenAI嵌入
        openai_api_key: OpenAI API密钥

    Returns:
        VectorStoreManager对象
    """
    manager = VectorStoreManager(
        persist_directory=persist_directory,
        use_openai=use_openai,
        openai_api_key=openai_api_key
    )
    manager.add_documents(documents)
    return manager
