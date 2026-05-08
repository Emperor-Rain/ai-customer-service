"""对话历史管理服务 - SQLite存储"""
import aiosqlite
import json
from datetime import datetime
from typing import Optional

from config import settings
from models.schemas import SessionInfo, SessionDetail, ChatMessage


class HistoryService:
    """对话历史管理"""

    def __init__(self):
        self.db_path = settings.DB_PATH

    async def _get_db(self) -> aiosqlite.Connection:
        """获取数据库连接"""
        db = await aiosqlite.connect(self.db_path)
        db.row_factory = aiosqlite.Row
        return db

    async def init_db(self):
        """初始化数据库表"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    model_id TEXT NOT NULL,
                    prompt_template_id TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
                )
            """)
            await db.commit()

    async def create_session(
        self, session_id: str, title: str, model_id: str, prompt_template_id: Optional[str] = None
    ) -> SessionInfo:
        """创建新会话"""
        now = datetime.now().isoformat()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO sessions (id, title, model_id, prompt_template_id, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, title, model_id, prompt_template_id, now, now),
            )
            await db.commit()
        return SessionInfo(
            id=session_id,
            title=title,
            model_id=model_id,
            prompt_template_id=prompt_template_id,
            created_at=now,
            updated_at=now,
        )

    async def add_message(self, session_id: str, role: str, content: str):
        """添加一条消息"""
        now = datetime.now().isoformat()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
                (session_id, role, content, now),
            )
            await db.execute(
                "UPDATE sessions SET updated_at = ? WHERE id = ?",
                (now, session_id),
            )
            await db.commit()

    async def get_session_messages(self, session_id: str) -> list[ChatMessage]:
        """获取会话的所有消息"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT role, content, timestamp FROM messages WHERE session_id = ? ORDER BY id",
                (session_id,),
            )
            rows = await cursor.fetchall()
            return [
                ChatMessage(role=row["role"], content=row["content"], timestamp=row["timestamp"])
                for row in rows
            ]

    async def get_sessions(self, limit: int = 50, offset: int = 0) -> list[SessionInfo]:
        """获取会话列表（按更新时间倒序）"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT s.*, COUNT(m.id) as message_count
                FROM sessions s
                LEFT JOIN messages m ON s.id = m.session_id
                GROUP BY s.id
                ORDER BY s.updated_at DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            )
            rows = await cursor.fetchall()
            return [
                SessionInfo(
                    id=row["id"],
                    title=row["title"],
                    model_id=row["model_id"],
                    prompt_template_id=row["prompt_template_id"],
                    message_count=row["message_count"],
                    created_at=row["created_at"],
                    updated_at=row["updated_at"],
                )
                for row in rows
            ]

    async def get_session_detail(self, session_id: str) -> Optional[SessionDetail]:
        """获取会话详情"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
            row = await cursor.fetchone()
            if not row:
                return None
            messages = await self.get_session_messages(session_id)
            return SessionDetail(
                id=row["id"],
                title=row["title"],
                model_id=row["model_id"],
                prompt_template_id=row["prompt_template_id"],
                message_count=len(messages),
                created_at=row["created_at"],
                updated_at=row["updated_at"],
                messages=messages,
            )

    async def delete_session(self, session_id: str) -> bool:
        """删除会话及其所有消息"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
            cursor = await db.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
            await db.commit()
            return cursor.rowcount > 0

    async def update_session_title(self, session_id: str, title: str):
        """更新会话标题"""
        now = datetime.now().isoformat()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE sessions SET title = ?, updated_at = ? WHERE id = ?",
                (title, now, session_id),
            )
            await db.commit()


# 全局单例
history_service = HistoryService()
