"""
Document Tools Module
各种文档处理工具
"""
from typing import List, Dict, Any, Optional, Union
import logging
import re

from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_classic.chains import LLMChain
from langchain_classic.chains.summarize import load_summarize_chain

from ..rag.vector_store import VectorStoreManager
from ..config import get_llm_for_tools

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _get_llm(llm: Optional[ChatOpenAI] = None, openai_api_key: Optional[str] = None) -> ChatOpenAI:
    """
    获取 LLM 实例的辅助函数

    Args:
        llm: 提供的 LLM 实例
        openai_api_key: API密钥

    Returns:
        ChatOpenAI 实例
    """
    if llm:
        return llm
    elif openai_api_key:
        # 向后兼容
        return ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.0,
            openai_api_key=openai_api_key
        )
    else:
        # 使用配置系统
        return get_llm_for_tools(temperature=0.0)


class DocumentSummarizer:
    """文档总结工具"""

    SUMMARY_PROMPT = """请对以下文档内容进行总结。总结应该：
1. 简洁明了，抓住核心要点
2. 包含主要观点和关键信息
3. 保持逻辑清晰

文档内容：
{text}

总结："""

    def __init__(
        self,
        llm: Optional[ChatOpenAI] = None,
        openai_api_key: Optional[str] = None,
        summary_type: str = "stuff"  # stuff, map_reduce, refine
    ):
        """
        初始化文档总结工具

        Args:
            llm: LLM实例
            openai_api_key: API密钥（向后兼容，建议使用配置文件）
            summary_type: 总结类型 (stuff, map_reduce, refine)
        """
        self.llm = _get_llm(llm, openai_api_key)
        self.summary_type = summary_type
        logger.info(f"DocumentSummarizer initialized with {summary_type} strategy")

    def summarize(
        self,
        documents: Union[List[Document], str],
        custom_prompt: Optional[str] = None,
        max_length: Optional[int] = None
    ) -> str:
        """
        总结文档

        Args:
            documents: 文档列表或文本字符串
            custom_prompt: 自定义提示词
            max_length: 最大总结长度

        Returns:
            总结文本
        """
        # 转换为Document对象列表
        if isinstance(documents, str):
            documents = [Document(page_content=documents)]

        if not documents:
            return "没有可总结的内容。"

        try:
            # 创建总结链
            chain = load_summarize_chain(
                llm=self.llm,
                chain_type=self.summary_type,
                verbose=False
            )

            result = chain.invoke({"input_documents": documents})
            summary = result["output_text"]

            logger.info(f"Generated summary of {len(summary)} characters")
            return summary

        except Exception as e:
            logger.error(f"Error during summarization: {e}")
            raise

    def summarize_by_sections(
        self,
        documents: List[Document],
        section_size: int = 3
    ) -> Dict[str, str]:
        """
        分段总结文档

        Args:
            documents: 文档列表
            section_size: 每段包含的文档数

        Returns:
            分段总结字典
        """
        summaries = {}

        for i in range(0, len(documents), section_size):
            section_docs = documents[i:i + section_size]
            section_name = f"Section {i // section_size + 1}"

            summary = self.summarize(section_docs)
            summaries[section_name] = summary

        return summaries

    def bullet_point_summary(self, documents: Union[List[Document], str]) -> str:
        """
        生成要点式总结

        Args:
            documents: 文档列表或文本

        Returns:
            要点式总结
        """
        if isinstance(documents, str):
            documents = [Document(page_content=documents)]

        prompt = PromptTemplate(
            template="""请用要点列表的形式总结以下内容。每个要点应该简洁明了。

文档内容：
{text}

要点总结（使用 • 符号）：""",
            input_variables=["text"]
        )

        chain = LLMChain(llm=self.llm, prompt=prompt)

        # 合并文档内容
        combined_text = "\n\n".join([doc.page_content for doc in documents])

        result = chain.invoke({"text": combined_text})
        return result["text"]


class DocumentComparer:
    """文档对比工具"""

    COMPARE_PROMPT = """请对比以下{num_docs}个文档在"{aspect}"方面的异同。

{documents}

对比分析（包括相似点和差异点）："""

    def __init__(
        self,
        llm: Optional[ChatOpenAI] = None,
        openai_api_key: Optional[str] = None
    ):
        """
        初始化文档对比工具

        Args:
            llm: LLM实例
            openai_api_key: API密钥（向后兼容）
        """
        self.llm = _get_llm(llm, openai_api_key)
        logger.info("DocumentComparer initialized")

    def compare(
        self,
        documents: List[Document],
        aspect: str = "内容和观点",
        include_sources: bool = True
    ) -> str:
        """
        对比多个文档

        Args:
            documents: 要对比的文档列表
            aspect: 对比的方面
            include_sources: 是否包含来源信息

        Returns:
            对比分析结果
        """
        if len(documents) < 2:
            return "需要至少2个文档才能进行对比。"

        try:
            # 格式化文档
            formatted_docs = ""
            for i, doc in enumerate(documents, 1):
                source = doc.metadata.get('source_file', f'Document {i}')
                formatted_docs += f"\n文档 {i} ({source}):\n{doc.page_content}\n"
                formatted_docs += "-" * 60 + "\n"

            # 创建提示词
            prompt = self.COMPARE_PROMPT.format(
                num_docs=len(documents),
                aspect=aspect,
                documents=formatted_docs
            )

            # 调用LLM
            response = self.llm.invoke(prompt)
            comparison = response.content

            logger.info(f"Compared {len(documents)} documents")
            return comparison

        except Exception as e:
            logger.error(f"Error during comparison: {e}")
            raise

    def compare_table(
        self,
        documents: List[Document],
        aspects: List[str]
    ) -> str:
        """
        生成对比表格

        Args:
            documents: 文档列表
            aspects: 要对比的方面列表

        Returns:
            Markdown格式的对比表格
        """
        prompt_template = """请为以下文档创建一个对比表格，对比这些方面：{aspects}

{documents}

请用Markdown表格格式返回结果。"""

        formatted_docs = ""
        for i, doc in enumerate(documents, 1):
            source = doc.metadata.get('source_file', f'Doc{i}')
            formatted_docs += f"\n文档{i} ({source}):\n{doc.page_content[:500]}...\n"

        prompt = prompt_template.format(
            aspects=", ".join(aspects),
            documents=formatted_docs
        )

        response = self.llm.invoke(prompt)
        return response.content


class CitationExtractor:
    """引用提取工具"""

    def __init__(
        self,
        llm: Optional[ChatOpenAI] = None,
        openai_api_key: Optional[str] = None
    ):
        """
        初始化引用提取工具

        Args:
            llm: LLM实例
            openai_api_key: OpenAI API密钥
        """
        self.llm = _get_llm(llm, openai_api_key)
        logger.info("CitationExtractor initialized")

    def extract_citations(
        self,
        documents: Union[List[Document], str],
        format: str = "APA"
    ) -> List[str]:
        """
        提取文档中的引用

        Args:
            documents: 文档列表或文本
            format: 引用格式 (APA, MLA, IEEE)

        Returns:
            引用列表
        """
        if isinstance(documents, str):
            text = documents
        else:
            text = "\n\n".join([doc.page_content for doc in documents])

        prompt = f"""请从以下文本中提取所有的学术引用，并以{format}格式列出。

文本内容：
{text}

引用列表（{format}格式）："""

        try:
            response = self.llm.invoke(prompt)
            citations_text = response.content

            # 解析引用列表
            citations = [
                line.strip()
                for line in citations_text.split('\n')
                if line.strip() and not line.strip().startswith('#')
            ]

            logger.info(f"Extracted {len(citations)} citations")
            return citations

        except Exception as e:
            logger.error(f"Error extracting citations: {e}")
            raise

    def extract_references_section(self, document: Union[Document, str]) -> str:
        """
        提取文档的参考文献部分

        Args:
            document: 文档或文本

        Returns:
            参考文献部分的文本
        """
        if isinstance(document, Document):
            text = document.page_content
        else:
            text = document

        # 使用正则表达式查找参考文献部分
        patterns = [
            r'(?i)references?\s*\n(.*?)(?:\n\n|\Z)',
            r'(?i)bibliography\s*\n(.*?)(?:\n\n|\Z)',
            r'(?i)works? cited\s*\n(.*?)(?:\n\n|\Z)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                return match.group(1).strip()

        return "未找到参考文献部分。"


class KeyInfoExtractor:
    """关键信息提取工具"""

    def __init__(
        self,
        llm: Optional[ChatOpenAI] = None,
        openai_api_key: Optional[str] = None
    ):
        """
        初始化关键信息提取工具

        Args:
            llm: LLM实例
            openai_api_key: OpenAI API密钥
        """
        self.llm = _get_llm(llm, openai_api_key)
        logger.info("KeyInfoExtractor initialized")

    def extract_key_points(
        self,
        documents: Union[List[Document], str],
        num_points: int = 5
    ) -> List[str]:
        """
        提取关键要点

        Args:
            documents: 文档列表或文本
            num_points: 要提取的要点数量

        Returns:
            关键要点列表
        """
        if isinstance(documents, str):
            text = documents
        else:
            text = "\n\n".join([doc.page_content for doc in documents])

        prompt = f"""请从以下文本中提取{num_points}个最重要的关键要点。每个要点应该简洁明了。

文本内容：
{text}

关键要点（每行一个）："""

        try:
            response = self.llm.invoke(prompt)
            points_text = response.content

            # 解析要点
            points = [
                line.strip().lstrip('•-*123456789. ')
                for line in points_text.split('\n')
                if line.strip() and not line.strip().startswith('#')
            ][:num_points]

            logger.info(f"Extracted {len(points)} key points")
            return points

        except Exception as e:
            logger.error(f"Error extracting key points: {e}")
            raise

    def extract_entities(
        self,
        documents: Union[List[Document], str],
        entity_types: List[str] = None
    ) -> Dict[str, List[str]]:
        """
        提取命名实体

        Args:
            documents: 文档列表或文本
            entity_types: 要提取的实体类型列表

        Returns:
            实体字典 {类型: [实体列表]}
        """
        if isinstance(documents, str):
            text = documents
        else:
            text = "\n\n".join([doc.page_content for doc in documents])

        entity_types = entity_types or ["人名", "组织", "地点", "时间", "技术/方法"]

        prompt = f"""请从以下文本中提取这些类型的命名实体：{', '.join(entity_types)}

文本内容：
{text}

请以以下格式返回：
类型1: 实体1, 实体2, 实体3
类型2: 实体1, 实体2
...

提取的实体："""

        try:
            response = self.llm.invoke(prompt)
            entities_text = response.content

            # 解析实体
            entities = {}
            for line in entities_text.split('\n'):
                if ':' in line:
                    entity_type, entity_list = line.split(':', 1)
                    entities[entity_type.strip()] = [
                        e.strip() for e in entity_list.split(',') if e.strip()
                    ]

            logger.info(f"Extracted {len(entities)} entity types")
            return entities

        except Exception as e:
            logger.error(f"Error extracting entities: {e}")
            raise

    def extract_methodology(self, documents: Union[List[Document], str]) -> str:
        """
        提取研究方法论

        Args:
            documents: 文档列表或文本

        Returns:
            方法论描述
        """
        if isinstance(documents, str):
            text = documents
        else:
            text = "\n\n".join([doc.page_content for doc in documents])

        prompt = f"""请从以下学术文档中提取和总结研究方法论。包括：
1. 研究设计
2. 数据收集方法
3. 分析方法
4. 实验设置（如果有）

文档内容：
{text}

方法论总结："""

        response = self.llm.invoke(prompt)
        return response.content


class DocumentSearchTool:
    """文档搜索工具"""

    def __init__(self, vector_store: VectorStoreManager):
        """
        初始化文档搜索工具

        Args:
            vector_store: 向量存储管理器
        """
        self.vector_store = vector_store
        logger.info("DocumentSearchTool initialized")

    def search_by_keyword(
        self,
        keyword: str,
        k: int = 5,
        with_scores: bool = True
    ) -> List[tuple[Document, float]] | List[Document]:
        """
        按关键词搜索文档

        Args:
            keyword: 搜索关键词
            k: 返回结果数量
            with_scores: 是否返回相似度分数

        Returns:
            文档列表或(文档, 分数)元组列表
        """
        if with_scores:
            return self.vector_store.similarity_search_with_score(keyword, k=k)
        else:
            return self.vector_store.similarity_search(keyword, k=k)

    def search_by_source(
        self,
        source_file: str,
        query: Optional[str] = None,
        k: int = 5
    ) -> List[Document]:
        """
        按来源文件搜索

        Args:
            source_file: 来源文件名
            query: 可选的查询文本
            k: 返回结果数量

        Returns:
            文档列表
        """
        filter_dict = {"source_file": source_file}

        if query:
            results = self.vector_store.similarity_search(
                query=query,
                k=k,
                filter=filter_dict
            )
        else:
            # 如果没有查询，返回该文件的所有块
            results = self.vector_store.similarity_search(
                query=source_file,  # 使用文件名作为查询
                k=k,
                filter=filter_dict
            )

        return results

    def multi_query_search(
        self,
        queries: List[str],
        k_per_query: int = 3
    ) -> Dict[str, List[tuple[Document, float]]]:
        """
        多查询搜索

        Args:
            queries: 查询列表
            k_per_query: 每个查询返回的结果数

        Returns:
            查询结果字典 {查询: [(文档, 分数)]}
        """
        results = {}

        for query in queries:
            query_results = self.vector_store.similarity_search_with_score(
                query=query,
                k=k_per_query
            )
            results[query] = query_results

        logger.info(f"Performed multi-query search with {len(queries)} queries")
        return results
