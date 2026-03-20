"""
Conversation Memory Module
管理多轮对话历史，支持滑动窗口和记忆压缩
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from collections import deque

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Message:
    """对话消息类"""

    def __init__(
        self,
        role: str,  # "user" 或 "assistant"
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        timestamp: Optional[datetime] = None
    ):
        """
        初始化消息

        Args:
            role: 消息角色（user/assistant）
            content: 消息内容
            metadata: 元数据（如意图、来源等）
            timestamp: 时间戳
        """
        self.role = role
        self.content = content
        self.metadata = metadata or {}
        self.timestamp = timestamp or datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "role": self.role,
            "content": self.content,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Message":
        """从字典创建"""
        return cls(
            role=data["role"],
            content=data["content"],
            metadata=data.get("metadata", {}),
            timestamp=datetime.fromisoformat(data["timestamp"])
        )

    def __repr__(self) -> str:
        return f"Message(role={self.role}, content={self.content[:50]}...)"


class ConversationMemory:
    """对话记忆管理器"""

    def __init__(
        self,
        max_turns: int = 10,
        enable_summarization: bool = False,
        summary_threshold: int = 20
    ):
        """
        初始化对话记忆

        Args:
            max_turns: 保留的最大对话轮数（-1表示无限制）
            enable_summarization: 是否启用对话摘要
            summary_threshold: 触发摘要的消息数阈值
        """
        self.max_turns = max_turns
        self.enable_summarization = enable_summarization
        self.summary_threshold = summary_threshold

        # 使用deque实现滑动窗口
        if max_turns > 0:
            self.messages = deque(maxlen=max_turns * 2)  # 每轮包含user和assistant
        else:
            self.messages = deque()

        self.summary = ""  # 历史对话摘要
        self.total_messages = 0  # 总消息数

        logger.info(f"ConversationMemory initialized (max_turns={max_turns})")

    def add_message(
        self,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        添加消息到对话历史

        Args:
            role: 消息角色
            content: 消息内容
            metadata: 元数据
        """
        message = Message(role=role, content=content, metadata=metadata)
        self.messages.append(message)
        self.total_messages += 1

        logger.debug(f"Added {role} message (total: {self.total_messages})")

        # 检查是否需要摘要
        if (self.enable_summarization and
            self.total_messages % self.summary_threshold == 0):
            self._trigger_summarization()

    def add_user_message(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        """添加用户消息"""
        self.add_message("user", content, metadata)

    def add_assistant_message(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        """添加助手消息"""
        self.add_message("assistant", content, metadata)

    def get_messages(
        self,
        last_n: Optional[int] = None,
        role_filter: Optional[str] = None
    ) -> List[Message]:
        """
        获取对话历史

        Args:
            last_n: 获取最近N条消息
            role_filter: 角色过滤（"user"或"assistant"）

        Returns:
            消息列表
        """
        messages = list(self.messages)

        # 角色过滤
        if role_filter:
            messages = [m for m in messages if m.role == role_filter]

        # 数量限制
        if last_n:
            messages = messages[-last_n:]

        return messages

    def get_conversation_pairs(self, last_n_turns: Optional[int] = None) -> List[tuple]:
        """
        获取对话对（用户消息和助手回复成对）

        Args:
            last_n_turns: 获取最近N轮对话

        Returns:
            [(user_msg, assistant_msg), ...]
        """
        pairs = []
        messages = list(self.messages)

        i = 0
        while i < len(messages) - 1:
            if messages[i].role == "user" and messages[i+1].role == "assistant":
                pairs.append((messages[i], messages[i+1]))
                i += 2
            else:
                i += 1

        if last_n_turns:
            pairs = pairs[-last_n_turns:]

        return pairs

    def get_context_string(
        self,
        last_n_turns: int = 3,
        include_summary: bool = True
    ) -> str:
        """
        获取格式化的上下文字符串（用于LLM提示）

        Args:
            last_n_turns: 包含最近N轮对话
            include_summary: 是否包含历史摘要

        Returns:
            格式化的上下文字符串
        """
        context_parts = []

        # 添加历史摘要
        if include_summary and self.summary:
            context_parts.append(f"[历史摘要]\n{self.summary}\n")

        # 添加最近对话
        pairs = self.get_conversation_pairs(last_n_turns)
        if pairs:
            context_parts.append("[最近对话]")
            for i, (user_msg, asst_msg) in enumerate(pairs, 1):
                context_parts.append(f"轮次 {i}:")
                context_parts.append(f"用户: {user_msg.content}")
                context_parts.append(f"助手: {asst_msg.content}")

        return "\n".join(context_parts)

    def clear(self):
        """清空对话历史"""
        self.messages.clear()
        self.summary = ""
        self.total_messages = 0
        logger.info("Conversation memory cleared")

    def get_statistics(self) -> Dict[str, Any]:
        """获取对话统计信息"""
        user_msgs = [m for m in self.messages if m.role == "user"]
        asst_msgs = [m for m in self.messages if m.role == "assistant"]

        return {
            "total_messages": self.total_messages,
            "current_messages": len(self.messages),
            "user_messages": len(user_msgs),
            "assistant_messages": len(asst_msgs),
            "turns": len(self.get_conversation_pairs()),
            "has_summary": bool(self.summary)
        }

    def _trigger_summarization(self):
        """触发对话摘要（简化版）"""
        # 这里实现简单的摘要逻辑
        # 在实际应用中，可以调用LLM生成摘要
        logger.info("Triggering conversation summarization")

        pairs = self.get_conversation_pairs()
        if pairs:
            topics = []
            for user_msg, _ in pairs:
                # 简单提取用户问题作为主题
                topics.append(user_msg.content[:50])

            self.summary = f"讨论了以下主题: {'; '.join(topics[:5])}"

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（用于持久化）"""
        return {
            "max_turns": self.max_turns,
            "enable_summarization": self.enable_summarization,
            "summary_threshold": self.summary_threshold,
            "messages": [m.to_dict() for m in self.messages],
            "summary": self.summary,
            "total_messages": self.total_messages
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConversationMemory":
        """从字典恢复（用于持久化加载）"""
        memory = cls(
            max_turns=data["max_turns"],
            enable_summarization=data["enable_summarization"],
            summary_threshold=data["summary_threshold"]
        )

        # 恢复消息
        for msg_data in data["messages"]:
            msg = Message.from_dict(msg_data)
            memory.messages.append(msg)

        memory.summary = data["summary"]
        memory.total_messages = data["total_messages"]

        return memory
