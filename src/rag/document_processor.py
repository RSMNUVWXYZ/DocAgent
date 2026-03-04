"""
Document Processor Module
处理文档加载、分块和预处理
"""
from typing import List, Dict, Any
from pathlib import Path
import logging

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    DirectoryLoader,
    UnstructuredMarkdownLoader
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentProcessor:
    """文档处理器：加载、分块、预处理文档"""

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        separators: List[str] = None
    ):
        """
        初始化文档处理器

        Args:
            chunk_size: 文本块大小
            chunk_overlap: 文本块重叠大小
            separators: 分割符列表
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # 默认分割符：优先按段落、句子、单词分割
        self.separators = separators or ["\n\n", "\n", ". ", " ", ""]

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=self.separators,
            length_function=len,
        )

    def load_document(self, file_path: str) -> List[Document]:
        """
        加载单个文档

        Args:
            file_path: 文档路径

        Returns:
            Document对象列表
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        suffix = file_path.suffix.lower()

        try:
            if suffix == '.pdf':
                loader = PyPDFLoader(str(file_path))
            elif suffix == '.txt':
                loader = TextLoader(str(file_path), encoding='utf-8')
            elif suffix in ['.md', '.markdown']:
                loader = UnstructuredMarkdownLoader(str(file_path))
            else:
                # 默认使用文本加载器
                logger.warning(f"Unknown file type {suffix}, using TextLoader")
                loader = TextLoader(str(file_path), encoding='utf-8')

            documents = loader.load()

            # 添加文件名到元数据
            for doc in documents:
                doc.metadata['source_file'] = file_path.name
                doc.metadata['file_type'] = suffix

            logger.info(f"Loaded {len(documents)} pages from {file_path.name}")
            return documents

        except Exception as e:
            logger.error(f"Error loading {file_path}: {e}")
            raise

    def load_directory(self, directory_path: str, glob: str = "**/*.*") -> List[Document]:
        """
        加载目录中的所有文档

        Args:
            directory_path: 目录路径
            glob: 文件匹配模式

        Returns:
            Document对象列表
        """
        directory_path = Path(directory_path)

        if not directory_path.exists():
            raise FileNotFoundError(f"Directory not found: {directory_path}")

        documents = []

        # 支持的文件类型
        supported_extensions = ['.pdf', '.txt', '.md', '.markdown']

        for ext in supported_extensions:
            pattern = f"**/*{ext}"
            files = list(directory_path.glob(pattern))

            for file in files:
                try:
                    docs = self.load_document(str(file))
                    documents.extend(docs)
                except Exception as e:
                    logger.error(f"Failed to load {file}: {e}")
                    continue

        logger.info(f"Loaded {len(documents)} documents from {directory_path}")
        return documents

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        将文档分割成小块

        Args:
            documents: Document对象列表

        Returns:
            分割后的Document对象列表
        """
        chunks = self.text_splitter.split_documents(documents)

        # 为每个chunk添加chunk_id
        for i, chunk in enumerate(chunks):
            chunk.metadata['chunk_id'] = i

        logger.info(f"Split {len(documents)} documents into {len(chunks)} chunks")
        return chunks

    def process_documents(self, file_or_dir_path: str) -> List[Document]:
        """
        处理文档的完整流程：加载 -> 分块

        Args:
            file_or_dir_path: 文件或目录路径

        Returns:
            处理后的Document对象列表
        """
        path = Path(file_or_dir_path)

        # 判断是文件还是目录
        if path.is_file():
            documents = self.load_document(str(path))
        elif path.is_dir():
            documents = self.load_directory(str(path))
        else:
            raise ValueError(f"Invalid path: {path}")

        # 分块
        chunks = self.split_documents(documents)

        return chunks

    def get_document_stats(self, documents: List[Document]) -> Dict[str, Any]:
        """
        获取文档统计信息

        Args:
            documents: Document对象列表

        Returns:
            统计信息字典
        """
        total_chars = sum(len(doc.page_content) for doc in documents)

        # 统计不同来源文件
        sources = set(doc.metadata.get('source_file', 'unknown') for doc in documents)

        stats = {
            'total_documents': len(documents),
            'total_characters': total_chars,
            'average_chunk_size': total_chars // len(documents) if documents else 0,
            'unique_sources': len(sources),
            'sources': list(sources)
        }

        return stats


# 便捷函数
def load_and_process_documents(
    path: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> List[Document]:
    """
    便捷函数：加载并处理文档

    Args:
        path: 文件或目录路径
        chunk_size: 文本块大小
        chunk_overlap: 文本块重叠大小

    Returns:
        处理后的Document对象列表
    """
    processor = DocumentProcessor(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    return processor.process_documents(path)
