"""
Memory Store Module
持久化存储会话和对话历史
"""
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime

from .conversation_memory import ConversationMemory
from .context_manager import ContextManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MemoryStore:
    """内存存储器 - 管理会话的持久化"""

    def __init__(self, storage_dir: str = "./data/memory"):
        """
        初始化存储器

        Args:
            storage_dir: 存储目录路径
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        # 会话索引文件
        self.index_file = self.storage_dir / "sessions_index.json"
        self.sessions_index = self._load_index()

        logger.info(f"MemoryStore initialized (dir={storage_dir})")

    def _load_index(self) -> Dict[str, Any]:
        """加载会话索引"""
        if self.index_file.exists():
            try:
                with open(self.index_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load sessions index: {e}")
                return {}
        return {}

    def _save_index(self):
        """保存会话索引"""
        try:
            with open(self.index_file, "w", encoding="utf-8") as f:
                json.dump(self.sessions_index, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save sessions index: {e}")

    def _get_session_file(self, session_id: str) -> Path:
        """获取会话文件路径"""
        return self.storage_dir / f"{session_id}.json"

    # ========== 会话管理 ==========

    def save_session(
        self,
        session_id: str,
        conversation_memory: ConversationMemory,
        context_manager: ContextManager
    ) -> bool:
        """
        保存会话

        Args:
            session_id: 会话ID
            conversation_memory: 对话记忆
            context_manager: 上下文管理器

        Returns:
            是否成功
        """
        try:
            session_data = {
                "session_id": session_id,
                "saved_at": datetime.now().isoformat(),
                "conversation": conversation_memory.to_dict(),
                "context": context_manager.to_dict(),
            }

            # 保存会话文件
            session_file = self._get_session_file(session_id)
            with open(session_file, "w", encoding="utf-8") as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2)

            # 更新索引
            self.sessions_index[session_id] = {
                "created_at": context_manager.created_at.isoformat(),
                "updated_at": datetime.now().isoformat(),
                "total_queries": context_manager.metadata["total_queries"],
                "message_count": conversation_memory.total_messages,
            }
            self._save_index()

            logger.info(f"Session saved: {session_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to save session {session_id}: {e}")
            return False

    def load_session(
        self,
        session_id: str
    ) -> Optional[tuple[ConversationMemory, ContextManager]]:
        """
        加载会话

        Args:
            session_id: 会话ID

        Returns:
            (对话记忆, 上下文管理器) 或 None
        """
        try:
            session_file = self._get_session_file(session_id)
            if not session_file.exists():
                logger.warning(f"Session not found: {session_id}")
                return None

            with open(session_file, "r", encoding="utf-8") as f:
                session_data = json.load(f)

            # 恢复对话记忆
            conversation = ConversationMemory.from_dict(session_data["conversation"])

            # 恢复上下文管理器
            context = ContextManager.from_dict(session_data["context"])

            logger.info(f"Session loaded: {session_id}")
            return conversation, context

        except Exception as e:
            logger.error(f"Failed to load session {session_id}: {e}")
            return None

    def delete_session(self, session_id: str) -> bool:
        """
        删除会话

        Args:
            session_id: 会话ID

        Returns:
            是否成功
        """
        try:
            session_file = self._get_session_file(session_id)
            if session_file.exists():
                session_file.unlink()

            # 从索引中移除
            if session_id in self.sessions_index:
                del self.sessions_index[session_id]
                self._save_index()

            logger.info(f"Session deleted: {session_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {e}")
            return False

    def list_sessions(
        self,
        limit: Optional[int] = None,
        sort_by: str = "updated_at"
    ) -> List[Dict[str, Any]]:
        """
        列出所有会话

        Args:
            limit: 限制返回数量
            sort_by: 排序字段（created_at/updated_at）

        Returns:
            会话信息列表
        """
        sessions = []
        for session_id, info in self.sessions_index.items():
            sessions.append({
                "session_id": session_id,
                **info
            })

        # 排序
        if sort_by in ["created_at", "updated_at"]:
            sessions.sort(key=lambda x: x[sort_by], reverse=True)

        # 限制数量
        if limit:
            sessions = sessions[:limit]

        return sessions

    def session_exists(self, session_id: str) -> bool:
        """
        检查会话是否存在

        Args:
            session_id: 会话ID

        Returns:
            是否存在
        """
        return session_id in self.sessions_index

    # ========== 统计信息 ==========

    def get_statistics(self) -> Dict[str, Any]:
        """获取存储统计信息"""
        total_sessions = len(self.sessions_index)
        total_queries = sum(
            info.get("total_queries", 0)
            for info in self.sessions_index.values()
        )
        total_messages = sum(
            info.get("message_count", 0)
            for info in self.sessions_index.values()
        )

        return {
            "total_sessions": total_sessions,
            "total_queries": total_queries,
            "total_messages": total_messages,
            "storage_dir": str(self.storage_dir),
        }

    # ========== 清理功能 ==========

    def cleanup_old_sessions(self, days: int = 30) -> int:
        """
        清理旧会话

        Args:
            days: 保留最近N天的会话

        Returns:
            删除的会话数
        """
        from datetime import timedelta

        cutoff_date = datetime.now() - timedelta(days=days)
        deleted_count = 0

        sessions_to_delete = []
        for session_id, info in self.sessions_index.items():
            updated_at = datetime.fromisoformat(info["updated_at"])
            if updated_at < cutoff_date:
                sessions_to_delete.append(session_id)

        for session_id in sessions_to_delete:
            if self.delete_session(session_id):
                deleted_count += 1

        logger.info(f"Cleaned up {deleted_count} old sessions (older than {days} days)")
        return deleted_count

    def clear_all(self) -> bool:
        """
        清空所有会话（慎用）

        Returns:
            是否成功
        """
        try:
            # 删除所有会话文件
            for session_file in self.storage_dir.glob("*.json"):
                if session_file.name != "sessions_index.json":
                    session_file.unlink()

            # 清空索引
            self.sessions_index.clear()
            self._save_index()

            logger.info("All sessions cleared")
            return True

        except Exception as e:
            logger.error(f"Failed to clear all sessions: {e}")
            return False


class SessionManager:
    """会话管理器 - 高级接口"""

    def __init__(
        self,
        storage_dir: str = "./data/memory",
        max_turns: int = 10,
        enable_summarization: bool = False
    ):
        """
        初始化会话管理器

        Args:
            storage_dir: 存储目录
            max_turns: 最大对话轮数
            enable_summarization: 是否启用摘要
        """
        self.store = MemoryStore(storage_dir)
        self.max_turns = max_turns
        self.enable_summarization = enable_summarization

        # 当前会话
        self.current_session_id: Optional[str] = None
        self.conversation: Optional[ConversationMemory] = None
        self.context: Optional[ContextManager] = None

        logger.info("SessionManager initialized")

    def create_session(self, session_id: Optional[str] = None) -> str:
        """
        创建新会话

        Args:
            session_id: 会话ID（可选）

        Returns:
            会话ID
        """
        self.conversation = ConversationMemory(
            max_turns=self.max_turns,
            enable_summarization=self.enable_summarization
        )
        self.context = ContextManager(session_id=session_id)
        self.current_session_id = self.context.session_id

        logger.info(f"New session created: {self.current_session_id}")
        return self.current_session_id

    def load_session(self, session_id: str) -> bool:
        """
        加载会话

        Args:
            session_id: 会话ID

        Returns:
            是否成功
        """
        result = self.store.load_session(session_id)
        if result:
            self.conversation, self.context = result
            self.current_session_id = session_id
            logger.info(f"Session loaded: {session_id}")
            return True
        return False

    def save_current_session(self) -> bool:
        """保存当前会话"""
        if not self.current_session_id:
            logger.warning("No active session to save")
            return False

        return self.store.save_session(
            self.current_session_id,
            self.conversation,
            self.context
        )

    def get_current_session(self) -> tuple[ConversationMemory, ContextManager]:
        """获取当前会话"""
        if not self.conversation or not self.context:
            raise RuntimeError("No active session. Call create_session() or load_session() first.")
        return self.conversation, self.context

    def close_session(self, save: bool = True) -> bool:
        """
        关闭当前会话

        Args:
            save: 是否保存

        Returns:
            是否成功
        """
        if save and self.current_session_id:
            self.save_current_session()

        self.current_session_id = None
        self.conversation = None
        self.context = None

        logger.info("Session closed")
        return True
