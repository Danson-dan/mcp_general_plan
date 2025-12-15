"""
数据库模型定义
Database models definition
"""

import sqlite3
from datetime import datetime, date, time
from typing import Optional, List, Dict, Any
import json


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = "schedules.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    
    def init_database(self):
        """初始化数据库表"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 创建日程表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                start_time DATETIME NOT NULL,
                end_time DATETIME NOT NULL,
                location_id INTEGER,
                priority INTEGER DEFAULT 1,
                category TEXT DEFAULT 'personal',
                status TEXT DEFAULT 'pending',
                recurrence_rule TEXT,
                ai_score REAL,
                created_at TIMESTAMP DEFAULT (datetime('now', 'localtime')),
                updated_at TIMESTAMP DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (location_id) REFERENCES locations(id)
            )
        """)
        
        # 创建提醒表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                schedule_id INTEGER NOT NULL,
                remind_at DATETIME NOT NULL,
                remind_type TEXT DEFAULT 'notification',
                is_sent BOOLEAN DEFAULT FALSE,
                ai_recommended BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (schedule_id) REFERENCES schedules(id) ON DELETE CASCADE
            )
        """)
        
        # 创建地点信息表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                address TEXT,
                latitude REAL,
                longitude REAL,
                travel_time_cache TEXT,
                created_at TIMESTAMP DEFAULT (datetime('now', 'localtime'))
            )
        """)
        
        # 创建用户偏好表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                id INTEGER PRIMARY KEY,
                working_hours_start TIME DEFAULT '09:00',
                working_hours_end TIME DEFAULT '18:00',
                timezone TEXT DEFAULT 'Asia/Shanghai',
                default_reminder_minutes INTEGER DEFAULT 15,
                preferred_language TEXT DEFAULT 'zh-CN',
                auto_prioritize BOOLEAN DEFAULT TRUE,
                context_memory_days INTEGER DEFAULT 7,
                ai_assistance_level INTEGER DEFAULT 2
            )
        """)
        
        # 创建对话上下文表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversation_context (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                context_data TEXT,
                created_at TIMESTAMP DEFAULT (datetime('now', 'localtime')),
                expires_at TIMESTAMP
            )
        """)
        
        # 创建效率分析表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS productivity_analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                total_schedules INTEGER DEFAULT 0,
                completed_schedules INTEGER DEFAULT 0,
                focus_hours REAL DEFAULT 0,
                interruptions INTEGER DEFAULT 0,
                mood_score INTEGER,
                productivity_score REAL,
                created_at TIMESTAMP DEFAULT (datetime('now', 'localtime'))
            )
        """)
        
        # 创建智能建议表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS smart_suggestions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                schedule_id INTEGER,
                suggestion_type TEXT,
                suggestion_content TEXT,
                confidence_score REAL,
                is_accepted BOOLEAN DEFAULT FALSE,
                applied_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (schedule_id) REFERENCES schedules(id)
            )
        """)
        
        # 创建标签表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                color TEXT DEFAULT '#007ACC',
                created_at TIMESTAMP DEFAULT (datetime('now', 'localtime'))
            )
        """)
        
        # 创建日程标签关联表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS schedule_tags (
                schedule_id INTEGER,
                tag_id INTEGER,
                PRIMARY KEY (schedule_id, tag_id),
                FOREIGN KEY (schedule_id) REFERENCES schedules(id) ON DELETE CASCADE,
                FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
            )
        """)
        
        # 创建索引
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_schedules_start_time ON schedules(start_time)",
            "CREATE INDEX IF NOT EXISTS idx_schedules_status ON schedules(status)",
            "CREATE INDEX IF NOT EXISTS idx_schedules_category ON schedules(category)",
            "CREATE INDEX IF NOT EXISTS idx_reminders_schedule_id ON reminders(schedule_id)",
            "CREATE INDEX IF NOT EXISTS idx_reminders_remind_at ON reminders(remind_at)",
            "CREATE INDEX IF NOT EXISTS idx_conversation_session_id ON conversation_context(session_id)",
            "CREATE INDEX IF NOT EXISTS idx_analytics_date ON productivity_analytics(date)",
            "CREATE INDEX IF NOT EXISTS idx_suggestions_schedule_id ON smart_suggestions(schedule_id)",
        ]
        
        for index_sql in indexes:
            cursor.execute(index_sql)
        
        # 初始化默认用户偏好
        cursor.execute("""
            INSERT OR IGNORE INTO user_preferences (id) VALUES (1)
        """)
        
        conn.commit()
        conn.close()
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """执行查询并返回结果"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result
    
    def execute_update(self, query: str, params: tuple = ()) -> int:
        """执行更新操作并返回影响的行数"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        row_count = cursor.rowcount
        lastrowid = cursor.lastrowid
        conn.commit()
        conn.close()
        return lastrowid if lastrowid else row_count
    
    def execute_many(self, query: str, params_list: List[tuple]) -> int:
        """批量执行操作"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.executemany(query, params_list)
        row_count = cursor.rowcount
        conn.commit()
        conn.close()
        return row_count


# 全局数据库管理器实例
db_manager = DatabaseManager()