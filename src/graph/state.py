"""
Graph State Module
定义LangGraph的状态结构
"""
from typing import TypedDict, List, Dict, Any, Optional
from enum import Enum
from langchain_core.documents import Document


class Intent(str, Enum):
    """用户意图类型"""
    QA          = "qa"           # 普通问答
    SUMMARIZE   = "summarize"    # 文档总结
    COMPARE     = "compare"      # 文档对比
    KEYPOINTS   = "keypoints"    # 提取关键要点
    ENTITIES    = "entities"     # 提取命名实体
    CITATIONS   = "citations"    # 提取引用
    SEARCH      = "search"       # 搜索文档
    UNKNOWN     = "unknown"      # 无法识别


class ResearchState(TypedDict):
    """
    研究助手图的全局状态

    在图的执行过程中，各节点通过读写此状态来协作。
    """

    # ── 输入 ──────────────────────────────────────────────
    question: str                       # 用户的原始问题

    # ── 意图分析结果 ──────────────────────────────────────
    intent: str                         # 识别到的意图（Intent枚举值）
    intent_confidence: float            # 意图识别置信度 0~1
    target_files: List[str]             # 用户提到的文件名列表
    keywords: List[str]                 # 从问题中提取的关键词

    # ── 检索结果 ──────────────────────────────────────────
    retrieved_docs: List[Document]      # RAG检索到的文档块

    # ── 工具调用 ──────────────────────────────────────────
    selected_tool: str                  # 选择使用的工具名
    tool_params: Dict[str, Any]         # 工具调用参数
    tool_result: Any                    # 工具执行结果

    # ── 最终输出 ──────────────────────────────────────────
    answer: str                         # 最终回答
    sources: List[str]                  # 引用的来源文件列表

    # ── Memory (Phase 4) ──────────────────────────────────
    conversation_context: str           # 对话上下文（格式化的历史对话）
    session_context: str                # 会话上下文（用户偏好、活跃文档等）

    # ── 流程追踪 ──────────────────────────────────────────
    steps: List[str]                    # 已执行的步骤记录（用于调试/展示）
    error: Optional[str]                # 错误信息（None表示无错误）
