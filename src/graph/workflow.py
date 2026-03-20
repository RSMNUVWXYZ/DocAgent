"""
Workflow Module
定义LangGraph工作流和路由逻辑
"""
import logging
from typing import Literal, Optional

from langgraph.graph import StateGraph, END
from .state import ResearchState, Intent
from .nodes import GraphNodes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResearchWorkflow:
    """研究助手工作流"""

    def __init__(
        self,
        graph_nodes: GraphNodes,
        conversation_memory=None,
        context_manager=None
    ):
        """
        初始化工作流

        Args:
            graph_nodes: 图节点实例
            conversation_memory: 对话记忆（可选，Phase 4）
            context_manager: 上下文管理器（可选，Phase 4）
        """
        self.nodes = graph_nodes
        self.conversation_memory = conversation_memory
        self.context_manager = context_manager
        self.graph = self._build_graph()
        logger.info("ResearchWorkflow initialized")

    def _build_graph(self) -> StateGraph:
        """
        构建LangGraph工作流

        工作流结构：
        START
          ↓
        intent_classifier  # 分析意图
          ↓ (条件路由)
          ├─ qa/search → retrieval → synthesis → END
          └─ tool_intents → retrieval → tool_selector → tool_executor → synthesis → END

        Returns:
            编译后的图
        """
        # 创建图
        workflow = StateGraph(ResearchState)

        # 添加节点
        workflow.add_node("intent_classifier", self.nodes.intent_classifier_node)
        workflow.add_node("retrieval", self.nodes.retrieval_node)
        workflow.add_node("tool_selector", self.nodes.tool_selector_node)
        workflow.add_node("tool_executor", self.nodes.tool_executor_node)
        workflow.add_node("synthesis", self.nodes.synthesis_node)

        # 设置入口点
        workflow.set_entry_point("intent_classifier")

        # 从intent_classifier出发的条件路由
        workflow.add_conditional_edges(
            "intent_classifier",
            self._route_after_intent,
            {
                "retrieval": "retrieval",  # 所有情况都先检索
            }
        )

        # 从retrieval出发的条件路由
        workflow.add_conditional_edges(
            "retrieval",
            self._route_after_retrieval,
            {
                "tool_selector": "tool_selector",  # 需要工具
                "synthesis": "synthesis",           # 不需要工具（QA/SEARCH）
            }
        )

        # tool_selector → tool_executor
        workflow.add_edge("tool_selector", "tool_executor")

        # tool_executor → synthesis
        workflow.add_edge("tool_executor", "synthesis")

        # synthesis → END
        workflow.add_edge("synthesis", END)

        # 编译图
        return workflow.compile()

    def _route_after_intent(
        self,
        state: ResearchState
    ) -> Literal["retrieval"]:
        """
        意图分类后的路由决策

        所有意图都需要先检索相关文档

        Args:
            state: 当前状态

        Returns:
            下一个节点名称
        """
        logger.info(f"Routing after intent: {state.get('intent')}")
        return "retrieval"

    def _route_after_retrieval(
        self,
        state: ResearchState
    ) -> Literal["tool_selector", "synthesis"]:
        """
        检索后的路由决策

        根据意图决定是直接合成答案还是需要调用工具

        Args:
            state: 当前状态

        Returns:
            下一个节点名称
        """
        intent = state.get("intent", Intent.QA.value)

        # 需要工具的意图
        tool_intents = [
            Intent.SUMMARIZE.value,
            Intent.COMPARE.value,
            Intent.KEYPOINTS.value,
            Intent.ENTITIES.value,
            Intent.CITATIONS.value,
        ]

        if intent in tool_intents:
            logger.info(f"Routing to tool_selector for intent: {intent}")
            return "tool_selector"
        else:
            logger.info(f"Routing to synthesis for intent: {intent}")
            return "synthesis"

    def run(self, question: str, verbose: bool = False) -> ResearchState:
        """
        运行工作流

        Args:
            question: 用户问题
            verbose: 是否打印详细步骤

        Returns:
            最终状态
        """
        # 准备Memory上下文 (Phase 4)
        conversation_context = ""
        session_context = ""

        if self.conversation_memory and self.context_manager:
            # 获取对话历史
            conversation_context = self.conversation_memory.get_context_string(
                last_n_turns=self.context_manager.get_preference("max_context_turns", 3)
            )

            # 获取会话上下文
            session_context = self.context_manager.get_context_string()

            # 记录用户消息
            self.conversation_memory.add_user_message(question)

            # 更新上下文元数据
            self.context_manager.increment_query_count()

        # 初始化状态
        initial_state: ResearchState = {
            "question": question,
            "intent": "",
            "intent_confidence": 0.0,
            "target_files": [],
            "keywords": [],
            "retrieved_docs": [],
            "selected_tool": "",
            "tool_params": {},
            "tool_result": None,
            "answer": "",
            "sources": [],
            "conversation_context": conversation_context,
            "session_context": session_context,
            "steps": [],
            "error": None,
        }

        logger.info(f"Starting workflow for question: {question[:50]}...")

        # 执行图
        final_state = self.graph.invoke(initial_state)

        # 保存助手回复到Memory (Phase 4)
        if self.conversation_memory and self.context_manager:
            answer = final_state.get("answer", "")
            intent = final_state.get("intent", "")

            # 记录助手消息
            self.conversation_memory.add_assistant_message(
                answer,
                metadata={
                    "intent": intent,
                    "sources": final_state.get("sources", [])
                }
            )

            # 更新上下文
            self.context_manager.set_last_intent(intent)

            # 更新活跃文档
            for source in final_state.get("sources", []):
                self.context_manager.add_active_document(source)

        # 打印步骤
        if verbose:
            print("\n执行步骤：")
            for i, step in enumerate(final_state.get("steps", []), 1):
                print(f"  {i}. {step}")

        if final_state.get("error"):
            logger.warning(f"Workflow completed with error: {final_state['error']}")
        else:
            logger.info("Workflow completed successfully")

        return final_state

    def stream(self, question: str):
        """
        流式运行工作流（返回每个节点的输出）

        Args:
            question: 用户问题

        Yields:
            每个节点的输出状态
        """
        # 准备Memory上下文 (Phase 4)
        conversation_context = ""
        session_context = ""

        if self.conversation_memory and self.context_manager:
            conversation_context = self.conversation_memory.get_context_string(
                last_n_turns=self.context_manager.get_preference("max_context_turns", 3)
            )
            session_context = self.context_manager.get_context_string()
            self.conversation_memory.add_user_message(question)
            self.context_manager.increment_query_count()

        initial_state: ResearchState = {
            "question": question,
            "intent": "",
            "intent_confidence": 0.0,
            "target_files": [],
            "keywords": [],
            "retrieved_docs": [],
            "selected_tool": "",
            "tool_params": {},
            "tool_result": None,
            "answer": "",
            "sources": [],
            "conversation_context": conversation_context,
            "session_context": session_context,
            "steps": [],
            "error": None,
        }

        logger.info(f"Streaming workflow for question: {question[:50]}...")

        # 流式执行
        final_output = None
        for output in self.graph.stream(initial_state):
            final_output = output
            yield output

        # 保存助手回复到Memory (Phase 4)
        if self.conversation_memory and self.context_manager and final_output:
            # 从最后一个输出中获取最终状态
            for node_name, node_state in final_output.items():
                if "answer" in node_state:
                    answer = node_state.get("answer", "")
                    intent = node_state.get("intent", "")

                    self.conversation_memory.add_assistant_message(
                        answer,
                        metadata={
                            "intent": intent,
                            "sources": node_state.get("sources", [])
                        }
                    )
                    self.context_manager.set_last_intent(intent)

                    for source in node_state.get("sources", []):
                        self.context_manager.add_active_document(source)
                    break
