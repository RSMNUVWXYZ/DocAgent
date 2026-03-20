"""
Context Manager Module
管理会话上下文、用户偏好和临时变量
"""
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ContextManager:
    """上下文管理器 - 维护会话状态和用户偏好"""

    def __init__(self, session_id: Optional[str] = None):
        """
        初始化上下文管理器

        Args:
            session_id: 会话ID（默认自动生成）
        """
        self.session_id = session_id or self._generate_session_id()
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

        # 用户偏好
        self.preferences = {
            "language": "zh",  # 语言偏好
            "summary_style": "bullet_points",  # 总结风格
            "citation_format": "APA",  # 引用格式
            "max_context_turns": 3,  # 默认上下文轮数
        }

        # 临时变量（跨轮对话共享）
        self.temp_variables = {}

        # 会话元数据
        self.metadata = {
            "total_queries": 0,
            "last_intent": None,
            "active_documents": [],  # 当前关注的文档列表
            "topics": [],  # 讨论的主题
        }

        logger.info(f"ContextManager initialized (session_id={self.session_id})")

    def _generate_session_id(self) -> str:
        """生成会话ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"session_{timestamp}"

    # ========== 偏好管理 ==========

    def set_preference(self, key: str, value: Any):
        """
        设置用户偏好

        Args:
            key: 偏好键
            value: 偏好值
        """
        self.preferences[key] = value
        self.updated_at = datetime.now()
        logger.debug(f"Preference set: {key}={value}")

    def get_preference(self, key: str, default: Any = None) -> Any:
        """
        获取用户偏好

        Args:
            key: 偏好键
            default: 默认值

        Returns:
            偏好值
        """
        return self.preferences.get(key, default)

    def update_preferences(self, preferences: Dict[str, Any]):
        """
        批量更新偏好

        Args:
            preferences: 偏好字典
        """
        self.preferences.update(preferences)
        self.updated_at = datetime.now()
        logger.info(f"Preferences updated: {list(preferences.keys())}")

    # ========== 临时变量管理 ==========

    def set_variable(self, key: str, value: Any):
        """
        设置临时变量

        Args:
            key: 变量名
            value: 变量值
        """
        self.temp_variables[key] = value
        self.updated_at = datetime.now()
        logger.debug(f"Variable set: {key}")

    def get_variable(self, key: str, default: Any = None) -> Any:
        """
        获取临时变量

        Args:
            key: 变量名
            default: 默认值

        Returns:
            变量值
        """
        return self.temp_variables.get(key, default)

    def delete_variable(self, key: str):
        """删除临时变量"""
        if key in self.temp_variables:
            del self.temp_variables[key]
            logger.debug(f"Variable deleted: {key}")

    def clear_variables(self):
        """清空所有临时变量"""
        self.temp_variables.clear()
        logger.info("All variables cleared")

    # ========== 元数据管理 ==========

    def update_metadata(self, key: str, value: Any):
        """
        更新元数据

        Args:
            key: 元数据键
            value: 元数据值
        """
        self.metadata[key] = value
        self.updated_at = datetime.now()

    def increment_query_count(self):
        """增加查询计数"""
        self.metadata["total_queries"] += 1

    def set_last_intent(self, intent: str):
        """设置最后一次意图"""
        self.metadata["last_intent"] = intent
        self.updated_at = datetime.now()

    def add_active_document(self, doc_name: str):
        """
        添加活跃文档

        Args:
            doc_name: 文档名称
        """
        if doc_name not in self.metadata["active_documents"]:
            self.metadata["active_documents"].append(doc_name)
            logger.debug(f"Active document added: {doc_name}")

    def remove_active_document(self, doc_name: str):
        """移除活跃文档"""
        if doc_name in self.metadata["active_documents"]:
            self.metadata["active_documents"].remove(doc_name)
            logger.debug(f"Active document removed: {doc_name}")

    def get_active_documents(self) -> List[str]:
        """获取活跃文档列表"""
        return self.metadata["active_documents"]

    def add_topic(self, topic: str):
        """
        添加讨论主题

        Args:
            topic: 主题
        """
        if topic not in self.metadata["topics"]:
            self.metadata["topics"].append(topic)

    def get_topics(self) -> List[str]:
        """获取所有主题"""
        return self.metadata["topics"]

    # ========== 上下文生成 ==========

    def get_context_info(self) -> Dict[str, Any]:
        """
        获取上下文信息（用于LLM提示）

        Returns:
            上下文信息字典
        """
        return {
            "session_id": self.session_id,
            "preferences": self.preferences.copy(),
            "active_documents": self.metadata["active_documents"],
            "last_intent": self.metadata["last_intent"],
            "topics": self.metadata["topics"],
            "total_queries": self.metadata["total_queries"],
        }

    def get_context_string(self) -> str:
        """
        获取格式化的上下文字符串

        Returns:
            格式化的上下文字符串
        """
        parts = []

        parts.append("[会话上下文]")
        parts.append(f"会话ID: {self.session_id}")
        parts.append(f"查询次数: {self.metadata['total_queries']}")

        if self.metadata["last_intent"]:
            parts.append(f"上次意图: {self.metadata['last_intent']}")

        if self.metadata["active_documents"]:
            parts.append(f"当前文档: {', '.join(self.metadata['active_documents'])}")

        if self.metadata["topics"]:
            parts.append(f"讨论主题: {', '.join(self.metadata['topics'][-3:])}")

        # 用户偏好
        parts.append(f"\n[用户偏好]")
        parts.append(f"总结风格: {self.preferences['summary_style']}")
        parts.append(f"引用格式: {self.preferences['citation_format']}")

        return "\n".join(parts)

    # ========== 持久化 ==========

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（用于持久化）"""
        return {
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "preferences": self.preferences.copy(),
            "temp_variables": self.temp_variables.copy(),
            "metadata": self.metadata.copy(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ContextManager":
        """从字典恢复（用于持久化加载）"""
        manager = cls(session_id=data["session_id"])
        manager.created_at = datetime.fromisoformat(data["created_at"])
        manager.updated_at = datetime.fromisoformat(data["updated_at"])
        manager.preferences = data["preferences"]
        manager.temp_variables = data["temp_variables"]
        manager.metadata = data["metadata"]

        return manager

    def reset(self):
        """重置上下文（保留偏好）"""
        self.temp_variables.clear()
        self.metadata = {
            "total_queries": 0,
            "last_intent": None,
            "active_documents": [],
            "topics": [],
        }
        self.updated_at = datetime.now()
        logger.info("Context reset")

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "session_id": self.session_id,
            "duration": (datetime.now() - self.created_at).total_seconds(),
            "total_queries": self.metadata["total_queries"],
            "active_documents_count": len(self.metadata["active_documents"]),
            "topics_count": len(self.metadata["topics"]),
            "temp_variables_count": len(self.temp_variables),
        }
