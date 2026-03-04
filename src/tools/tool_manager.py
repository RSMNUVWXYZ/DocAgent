"""
Tool Manager Module
工具管理器 - 统一管理和调用所有工具
"""
from typing import Dict, Any, List, Optional
import logging

from langchain_openai import ChatOpenAI
from langchain_core.documents import Document

from .document_tools import (
    DocumentSummarizer,
    DocumentComparer,
    CitationExtractor,
    KeyInfoExtractor,
    DocumentSearchTool
)
from ..rag.vector_store import VectorStoreManager
from ..config import get_llm_for_tools

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ToolManager:
    """工具管理器 - 集中管理所有文档处理工具"""

    def __init__(
        self,
        vector_store: VectorStoreManager,
        openai_api_key: str = None,
        llm_model: str = None
    ):
        """
        初始化工具管理器

        Args:
            vector_store: 向量存储管理器
            openai_api_key: API密钥（可选，从配置读取）
            llm_model: LLM模型名称（可选，从配置读取）
        """
        self.vector_store = vector_store
        self.openai_api_key = openai_api_key

        # 初始化LLM - 使用配置系统
        if openai_api_key:
            # 向后兼容
            self.llm = ChatOpenAI(
                model=llm_model or "gpt-3.5-turbo",
                temperature=0.0,
                openai_api_key=openai_api_key
            )
        else:
            # 使用配置系统（支持豆包等）
            self.llm = get_llm_for_tools(temperature=0.0)

        # 初始化所有工具
        self.summarizer = DocumentSummarizer(llm=self.llm)
        self.comparer = DocumentComparer(llm=self.llm)
        self.citation_extractor = CitationExtractor(llm=self.llm)
        self.key_info_extractor = KeyInfoExtractor(llm=self.llm)
        self.search_tool = DocumentSearchTool(vector_store=vector_store)

        logger.info("ToolManager initialized with all tools")

    def summarize_document(
        self,
        source_file: Optional[str] = None,
        query: Optional[str] = None,
        summary_type: str = "standard"
    ) -> str:
        """
        总结文档

        Args:
            source_file: 指定来源文件（可选）
            query: 搜索查询（可选）
            summary_type: 总结类型 (standard, bullet_points)

        Returns:
            总结文本
        """
        # 获取文档
        if source_file:
            documents = self.search_tool.search_by_source(
                source_file=source_file,
                k=100  # 获取该文件的所有内容
            )
        elif query:
            documents = self.search_tool.search_by_keyword(
                keyword=query,
                k=10,
                with_scores=False
            )
        else:
            return "错误：请提供source_file或query参数"

        if not documents:
            return "未找到相关文档。"

        # 执行总结
        if summary_type == "bullet_points":
            return self.summarizer.bullet_point_summary(documents)
        else:
            return self.summarizer.summarize(documents)

    def compare_documents(
        self,
        source_files: List[str] = None,
        queries: List[str] = None,
        aspect: str = "内容和观点",
        format: str = "text"
    ) -> str:
        """
        对比文档

        Args:
            source_files: 来源文件列表
            queries: 查询列表（每个查询获取一组文档）
            aspect: 对比方面
            format: 输出格式 (text, table)

        Returns:
            对比结果
        """
        documents = []

        # 根据来源文件获取文档
        if source_files:
            for source_file in source_files:
                docs = self.search_tool.search_by_source(
                    source_file=source_file,
                    k=5
                )
                if docs:
                    # 合并同一文件的所有块为一个文档
                    combined_content = "\n".join([d.page_content for d in docs])
                    combined_doc = Document(
                        page_content=combined_content,
                        metadata={"source_file": source_file}
                    )
                    documents.append(combined_doc)

        # 根据查询获取文档
        elif queries:
            for query in queries:
                docs = self.search_tool.search_by_keyword(
                    keyword=query,
                    k=3,
                    with_scores=False
                )
                if docs:
                    # 取第一个最相关的文档
                    documents.append(docs[0])
        else:
            return "错误：请提供source_files或queries参数"

        if len(documents) < 2:
            return "错误：需要至少2个文档才能进行对比"

        # 执行对比
        if format == "table":
            aspects = [aspect] if isinstance(aspect, str) else aspect
            return self.comparer.compare_table(documents, aspects)
        else:
            return self.comparer.compare(documents, aspect)

    def extract_citations(
        self,
        source_file: Optional[str] = None,
        query: Optional[str] = None,
        format: str = "APA"
    ) -> List[str]:
        """
        提取引用

        Args:
            source_file: 来源文件
            query: 搜索查询
            format: 引用格式 (APA, MLA, IEEE)

        Returns:
            引用列表
        """
        # 获取文档
        if source_file:
            documents = self.search_tool.search_by_source(source_file=source_file, k=100)
        elif query:
            documents = self.search_tool.search_by_keyword(keyword=query, k=10, with_scores=False)
        else:
            return ["错误：请提供source_file或query参数"]

        if not documents:
            return ["未找到相关文档"]

        return self.citation_extractor.extract_citations(documents, format=format)

    def extract_key_points(
        self,
        source_file: Optional[str] = None,
        query: Optional[str] = None,
        num_points: int = 5
    ) -> List[str]:
        """
        提取关键要点

        Args:
            source_file: 来源文件
            query: 搜索查询
            num_points: 要点数量

        Returns:
            关键要点列表
        """
        # 获取文档
        if source_file:
            documents = self.search_tool.search_by_source(source_file=source_file, k=100)
        elif query:
            documents = self.search_tool.search_by_keyword(keyword=query, k=10, with_scores=False)
        else:
            return ["错误：请提供source_file或query参数"]

        if not documents:
            return ["未找到相关文档"]

        return self.key_info_extractor.extract_key_points(documents, num_points=num_points)

    def extract_entities(
        self,
        source_file: Optional[str] = None,
        query: Optional[str] = None,
        entity_types: List[str] = None
    ) -> Dict[str, List[str]]:
        """
        提取命名实体

        Args:
            source_file: 来源文件
            query: 搜索查询
            entity_types: 实体类型列表

        Returns:
            实体字典
        """
        # 获取文档
        if source_file:
            documents = self.search_tool.search_by_source(source_file=source_file, k=100)
        elif query:
            documents = self.search_tool.search_by_keyword(keyword=query, k=10, with_scores=False)
        else:
            return {"error": "请提供source_file或query参数"}

        if not documents:
            return {"error": "未找到相关文档"}

        return self.key_info_extractor.extract_entities(documents, entity_types=entity_types)

    def search_documents(
        self,
        query: str,
        k: int = 5,
        source_file: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        搜索文档

        Args:
            query: 搜索查询
            k: 返回结果数量
            source_file: 限定来源文件

        Returns:
            搜索结果列表
        """
        if source_file:
            results = self.search_tool.search_by_source(
                source_file=source_file,
                query=query,
                k=k
            )
            results_with_scores = [
                (doc, 0.0) for doc in results
            ]  # 添加虚拟分数
        else:
            results_with_scores = self.search_tool.search_by_keyword(
                keyword=query,
                k=k,
                with_scores=True
            )

        # 格式化结果
        formatted_results = []
        for doc, score in results_with_scores:
            formatted_results.append({
                "content": doc.page_content,
                "source": doc.metadata.get("source_file", "Unknown"),
                "score": float(score) if score else 0.0,
                "metadata": doc.metadata
            })

        return formatted_results

    def get_available_tools(self) -> List[str]:
        """
        获取可用工具列表

        Returns:
            工具名称列表
        """
        return [
            "summarize_document",
            "compare_documents",
            "extract_citations",
            "extract_key_points",
            "extract_entities",
            "search_documents"
        ]

    def get_tool_description(self, tool_name: str) -> str:
        """
        获取工具描述

        Args:
            tool_name: 工具名称

        Returns:
            工具描述
        """
        descriptions = {
            "summarize_document": "总结文档内容，支持标准总结和要点总结",
            "compare_documents": "对比多个文档的内容和观点",
            "extract_citations": "提取文档中的学术引用（支持APA、MLA、IEEE格式）",
            "extract_key_points": "提取文档的关键要点",
            "extract_entities": "提取文档中的命名实体（人名、组织、地点等）",
            "search_documents": "在向量数据库中搜索相关文档"
        }

        return descriptions.get(tool_name, "未知工具")

    def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """
        通用工具执行接口

        Args:
            tool_name: 工具名称
            **kwargs: 工具参数

        Returns:
            工具执行结果
        """
        tool_map = {
            "summarize_document": self.summarize_document,
            "compare_documents": self.compare_documents,
            "extract_citations": self.extract_citations,
            "extract_key_points": self.extract_key_points,
            "extract_entities": self.extract_entities,
            "search_documents": self.search_documents
        }

        if tool_name not in tool_map:
            return f"错误：未知工具 '{tool_name}'"

        try:
            result = tool_map[tool_name](**kwargs)
            logger.info(f"Executed tool: {tool_name}")
            return result
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            return f"错误：{str(e)}"
