"""
Graph Nodes Module
LangGraph的各个处理节点
"""
import re
import logging
from typing import Dict, Any, List

from langchain_openai import ChatOpenAI
from langchain_core.documents import Document

from .state import ResearchState, Intent
from ..rag.vector_store import VectorStoreManager
from ..tools.tool_manager import ToolManager
from ..config import get_llm_for_tools

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GraphNodes:
    """图节点集合类 - 包含所有处理节点"""

    def __init__(
        self,
        vector_store: VectorStoreManager,
        tool_manager: ToolManager,
        openai_api_key: str = None
    ):
        """
        初始化图节点

        Args:
            vector_store: 向量存储管理器
            tool_manager: 工具管理器
            openai_api_key: API密钥（可选，从配置读取）
        """
        self.vector_store = vector_store
        self.tool_manager = tool_manager

        # 使用配置系统
        if openai_api_key:
            # 向后兼容
            self.llm = ChatOpenAI(
                model="gpt-3.5-turbo",
                temperature=0.0,
                openai_api_key=openai_api_key
            )
        else:
            self.llm = get_llm_for_tools(temperature=0.0)

        logger.info("GraphNodes initialized")

    def intent_classifier_node(self, state: ResearchState) -> Dict[str, Any]:
        """
        意图分类节点：分析用户问题，识别意图和关键信息

        Args:
            state: 当前状态

        Returns:
            更新的状态字段
        """
        question = state["question"]
        logger.info(f"Classifying intent for: {question[:50]}...")

        # 使用LLM分析意图
        prompt = f"""分析以下用户问题，识别意图和关键信息。

问题：{question}

请按以下格式返回（每行一个）：
Intent: <qa|summarize|compare|keypoints|entities|citations|search>
Confidence: <0.0-1.0>
Files: <文件名列表，用逗号分隔，如果没有则留空>
Keywords: <关键词列表，用逗号分隔>

意图说明：
- qa: 普通问答
- summarize: 要求总结文档
- compare: 要求对比文档
- keypoints: 提取关键要点
- entities: 提取实体
- citations: 提取引用
- search: 搜索文档

分析："""

        try:
            response = self.llm.invoke(prompt)
            result_text = response.content

            # 解析结果
            intent = Intent.QA  # 默认
            confidence = 0.8
            target_files = []
            keywords = []

            for line in result_text.split('\n'):
                line = line.strip()
                if line.startswith('Intent:'):
                    intent_str = line.split(':', 1)[1].strip().lower()
                    try:
                        intent = Intent(intent_str)
                    except ValueError:
                        intent = Intent.QA
                elif line.startswith('Confidence:'):
                    try:
                        confidence = float(line.split(':', 1)[1].strip())
                    except:
                        confidence = 0.8
                elif line.startswith('Files:'):
                    files_str = line.split(':', 1)[1].strip()
                    if files_str:
                        target_files = [f.strip() for f in files_str.split(',')]
                elif line.startswith('Keywords:'):
                    keywords_str = line.split(':', 1)[1].strip()
                    if keywords_str:
                        keywords = [k.strip() for k in keywords_str.split(',')]

            logger.info(f"Intent: {intent}, Confidence: {confidence}")

            return {
                "intent": intent.value,
                "intent_confidence": confidence,
                "target_files": target_files,
                "keywords": keywords,
                "steps": state.get("steps", []) + [f"意图识别: {intent.value}"]
            }

        except Exception as e:
            logger.error(f"Intent classification error: {e}")
            return {
                "intent": Intent.QA.value,
                "intent_confidence": 0.5,
                "target_files": [],
                "keywords": [question],
                "steps": state.get("steps", []) + ["意图识别失败，默认为问答"],
                "error": str(e)
            }

    def retrieval_node(self, state: ResearchState) -> Dict[str, Any]:
        """
        检索节点：从向量数据库检索相关文档

        Args:
            state: 当前状态

        Returns:
            更新的状态字段
        """
        question = state["question"]
        keywords = state.get("keywords", [])
        target_files = state.get("target_files", [])

        logger.info(f"Retrieving documents for: {question[:50]}...")

        try:
            # 构建检索查询
            if keywords:
                query = " ".join(keywords)
            else:
                query = question

            # 根据是否有目标文件选择检索策略
            if target_files:
                # 从指定文件中检索
                all_docs = []
                for file_name in target_files:
                    try:
                        docs = self.vector_store.similarity_search(
                            query=query,
                            k=5,
                            filter={"source_file": file_name}
                        )
                        all_docs.extend(docs)
                    except:
                        logger.warning(f"Failed to retrieve from {file_name}")
                retrieved_docs = all_docs[:10]  # 限制总数
            else:
                # 全局检索
                retrieved_docs = self.vector_store.similarity_search(
                    query=query,
                    k=6
                )

            logger.info(f"Retrieved {len(retrieved_docs)} documents")

            return {
                "retrieved_docs": retrieved_docs,
                "steps": state.get("steps", []) + [f"检索到{len(retrieved_docs)}个文档"]
            }

        except Exception as e:
            logger.error(f"Retrieval error: {e}")
            return {
                "retrieved_docs": [],
                "steps": state.get("steps", []) + ["检索失败"],
                "error": str(e)
            }

    def tool_selector_node(self, state: ResearchState) -> Dict[str, Any]:
        """
        工具选择节点：根据意图选择合适的工具和参数

        Args:
            state: 当前状态

        Returns:
            更新的状态字段
        """
        intent = state.get("intent", Intent.QA.value)
        target_files = state.get("target_files", [])
        keywords = state.get("keywords", [])
        question = state["question"]

        logger.info(f"Selecting tool for intent: {intent}")

        # 根据意图选择工具
        tool_mapping = {
            Intent.SUMMARIZE.value: ("summarize_document", {
                "source_file": target_files[0] if target_files else None,
                "query": " ".join(keywords) if not target_files else None,
                "summary_type": "bullet_points" if "要点" in question else "standard"
            }),
            Intent.COMPARE.value: ("compare_documents", {
                "source_files": target_files if len(target_files) >= 2 else None,
                "queries": keywords if not target_files else None,
                "aspect": "内容和观点"
            }),
            Intent.KEYPOINTS.value: ("extract_key_points", {
                "query": " ".join(keywords),
                "num_points": 5
            }),
            Intent.ENTITIES.value: ("extract_entities", {
                "query": " ".join(keywords),
                "entity_types": ["技术/方法", "框架/工具", "组织", "人名"]
            }),
            Intent.CITATIONS.value: ("extract_citations", {
                "source_file": target_files[0] if target_files else None,
                "query": " ".join(keywords) if not target_files else None,
                "format": "APA"
            }),
        }

        if intent in tool_mapping:
            selected_tool, tool_params = tool_mapping[intent]
            return {
                "selected_tool": selected_tool,
                "tool_params": tool_params,
                "steps": state.get("steps", []) + [f"选择工具: {selected_tool}"]
            }
        else:
            # 不需要工具（QA或SEARCH）
            return {
                "selected_tool": "none",
                "tool_params": {},
                "steps": state.get("steps", []) + ["无需工具"]
            }

    def tool_executor_node(self, state: ResearchState) -> Dict[str, Any]:
        """
        工具执行节点：执行选定的工具

        Args:
            state: 当前状态

        Returns:
            更新的状态字段
        """
        selected_tool = state.get("selected_tool", "none")
        tool_params = state.get("tool_params", {})

        if selected_tool == "none":
            return {
                "tool_result": None,
                "steps": state.get("steps", [])
            }

        logger.info(f"Executing tool: {selected_tool}")

        try:
            result = self.tool_manager.execute_tool(selected_tool, **tool_params)

            return {
                "tool_result": result,
                "steps": state.get("steps", []) + [f"执行工具: {selected_tool}"]
            }

        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {
                "tool_result": f"工具执行失败: {str(e)}",
                "steps": state.get("steps", []) + [f"工具执行失败: {selected_tool}"],
                "error": str(e)
            }

    def synthesis_node(self, state: ResearchState) -> Dict[str, Any]:
        """
        合成节点：整合所有信息，生成最终回答

        Args:
            state: 当前状态

        Returns:
            更新的状态字段
        """
        question = state["question"]
        intent = state.get("intent", Intent.QA.value)
        retrieved_docs = state.get("retrieved_docs", [])
        tool_result = state.get("tool_result")

        logger.info(f"Synthesizing answer for intent: {intent}")

        try:
            # 如果有工具结果，直接使用
            if tool_result and intent != Intent.QA.value:
                if isinstance(tool_result, list):
                    answer = "\n".join([f"{i+1}. {item}" for i, item in enumerate(tool_result)])
                elif isinstance(tool_result, dict):
                    answer = ""
                    for key, value in tool_result.items():
                        if isinstance(value, list):
                            answer += f"\n{key}:\n"
                            answer += "\n".join([f"  - {item}" for item in value])
                            answer += "\n"
                        else:
                            answer += f"{key}: {value}\n"
                else:
                    answer = str(tool_result)

                # 提取来源
                sources = list(set([
                    doc.metadata.get("source_file", "Unknown")
                    for doc in retrieved_docs
                ]))

                return {
                    "answer": answer,
                    "sources": sources,
                    "steps": state.get("steps", []) + ["合成最终答案"]
                }

            # QA或SEARCH意图：使用LLM基于检索文档生成答案
            if not retrieved_docs:
                return {
                    "answer": "抱歉，没有找到相关信息来回答这个问题。",
                    "sources": [],
                    "steps": state.get("steps", []) + ["无相关文档，无法回答"]
                }

            # 准备上下文
            context = "\n\n".join([
                f"文档片段 {i+1} (来源: {doc.metadata.get('source_file', 'Unknown')}):\n{doc.page_content}"
                for i, doc in enumerate(retrieved_docs[:5])
            ])

            # 生成答案
            prompt = f"""基于以下文档内容回答问题。

文档内容：
{context}

问题：{question}

请基于提供的文档内容给出准确、简洁的回答。如果文档中没有足够信息，请明确说明。

回答："""

            response = self.llm.invoke(prompt)
            answer = response.content

            # 提取来源
            sources = list(set([
                doc.metadata.get("source_file", "Unknown")
                for doc in retrieved_docs
            ]))

            return {
                "answer": answer,
                "sources": sources,
                "steps": state.get("steps", []) + ["合成最终答案"]
            }

        except Exception as e:
            logger.error(f"Synthesis error: {e}")
            return {
                "answer": f"生成答案时出错: {str(e)}",
                "sources": [],
                "steps": state.get("steps", []) + ["合成答案失败"],
                "error": str(e)
            }
