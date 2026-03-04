"""
Tools模块 - Phase 2
提供各种文档处理工具
"""
from .document_tools import (
    DocumentSummarizer,
    DocumentComparer,
    CitationExtractor,
    KeyInfoExtractor,
    DocumentSearchTool
)
from .tool_manager import ToolManager

__all__ = [
    'DocumentSummarizer',
    'DocumentComparer',
    'CitationExtractor',
    'KeyInfoExtractor',
    'DocumentSearchTool',
    'ToolManager'
]
