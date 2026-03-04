"""
Workflow Module
定义LangGraph工作流和路由逻辑
"""
import logging
from typing import Literal

from langgraph.graph import StateGraph, END
from .state import ResearchState, Intent
from .nodes import GraphNodes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResearchWorkflow:
    """研究助手工作流"""

    def __init__(self, graph_nodes: GraphNodes):
        """
        初始化工作流

        Args:
            graph_nodes: 图节点实例
        """
        self.nodes = graph_nodes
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
            "steps": [],
            "error": None,
        }

        logger.info(f"Starting workflow for question: {question[:50]}...")

        # 执行图
        final_state = self.graph.invoke(initial_state)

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
            "steps": [],
            "error": None,
        }

        logger.info(f"Streaming workflow for question: {question[:50]}...")

        # 流式执行
        for output in self.graph.stream(initial_state):
            yield output
