"""
数据库操作层
Database operations layer
"""

from datetime import datetime, date
from typing import List, Optional, Dict, Any
from ..schemas import (
    ScheduleCreate, ScheduleUpdate, ScheduleQuery,
    ReminderCreate, ReminderUpdate,
    LocationCreate, LocationUpdate,
    TagCreate, TagUpdate,
    UserPreferencesUpdate, ConversationContextCreate,
    ProductivityAnalyticsCreate, ProductivityAnalyticsUpdate,
    SmartSuggestionCreate, SmartSuggestionUpdate
)
from .models import db_manager


class ScheduleOperations:
    """日程数据操作类"""
    
    @staticmethod
    def create_schedule(schedule_data: ScheduleCreate) -> int:
        """创建日程"""
        query = """
            INSERT INTO schedules (title, description, start_time, end_time, 
                                 location_id, priority, category, status, 
                                 recurrence_rule, ai_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            schedule_data.title,
            schedule_data.description,
            schedule_data.start_time,
            schedule_data.end_time,
            schedule_data.location_id,
            int(schedule_data.priority),
            schedule_data.category,
            schedule_data.status,
            schedule_data.recurrence_rule,
            schedule_data.ai_score
        )
        return db_manager.execute_update(query, params)
    
    @staticmethod
    def get_schedule_by_id(schedule_id: int) -> Optional[Dict[str, Any]]:
        """根据ID获取日程"""
        query = """
            SELECT s.*, l.name as location_name, l.address as location_address
            FROM schedules s
            LEFT JOIN locations l ON s.location_id = l.id
            WHERE s.id = ?
        """
        result = db_manager.execute_query(query, (schedule_id,))
        return result[0] if result else None
    
    @staticmethod
    def get_schedules(query_params: ScheduleQuery) -> List[Dict[str, Any]]:
        """查询日程列表"""
        where_conditions = []
        params = []
        
        # 构建查询条件
        if query_params.start_date:
            where_conditions.append("DATE(s.start_time) >= ?")
            params.append(query_params.start_date)
        
        if query_params.end_date:
            where_conditions.append("DATE(s.start_time) <= ?")
            params.append(query_params.end_date)
        
        if query_params.category:
            where_conditions.append("s.category = ?")
            params.append(query_params.category)
        
        if query_params.status:
            where_conditions.append("s.status = ?")
            params.append(query_params.status)
        
        if query_params.priority:
            where_conditions.append("s.priority = ?")
            params.append(int(query_params.priority))
        
        if query_params.keyword:
            where_conditions.append("(s.title LIKE ? OR s.description LIKE ?)")
            params.extend([f"%{query_params.keyword}%", f"%{query_params.keyword}%"])
        
        where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""
        
        # 标签过滤
        if query_params.tags:
            where_clause += f" AND s.id IN (SELECT schedule_id FROM schedule_tags st JOIN tags t ON st.tag_id = t.id WHERE t.name IN ({','.join(['?']*len(query_params.tags))}))"
            params.extend(query_params.tags)
        
        # 排序
        order_direction = "ASC" if query_params.sort_order.lower() == "asc" else "DESC"
        sort_column = query_params.sort_by if query_params.sort_by in ["start_time", "created_at", "priority", "title"] else "start_time"
        
        query = f"""
            SELECT s.*, l.name as location_name, l.address as location_address
            FROM schedules s
            LEFT JOIN locations l ON s.location_id = l.id
            {where_clause}
            ORDER BY s.{sort_column} {order_direction}
            LIMIT ? OFFSET ?
        """
        
        params.extend([query_params.limit, query_params.offset])
        return db_manager.execute_query(query, tuple(params))
    
    @staticmethod
    def update_schedule(schedule_id: int, update_data: ScheduleUpdate) -> bool:
        """更新日程"""
        update_fields = []
        params = []
        
        for field, value in update_data.dict(exclude_unset=True).items():
            if field == "priority":
                update_fields.append(f"{field} = ?")
                params.append(int(value))
            elif value is not None:
                update_fields.append(f"{field} = ?")
                params.append(value)
        
        if not update_fields:
            return False
        
        update_fields.append("updated_at = ?")
        params.append(datetime.now())
        params.append(schedule_id)
        
        query = f"UPDATE schedules SET {', '.join(update_fields)} WHERE id = ?"
        return db_manager.execute_update(query, tuple(params)) > 0
    
    @staticmethod
    def delete_schedule(schedule_id: int) -> bool:
        """删除日程"""
        query = "DELETE FROM schedules WHERE id = ?"
        return db_manager.execute_update(query, (schedule_id,)) > 0
    
    @staticmethod
    def get_schedule_conflicts(start_time: datetime, end_time: datetime, exclude_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """获取日程冲突"""
        query = """
            SELECT id, title, start_time, end_time
            FROM schedules 
            WHERE status != 'cancelled' 
            AND ((start_time < ? AND end_time > ?) OR (start_time < ? AND end_time > ?) OR (start_time >= ? AND end_time <= ?))
        """
        params = (end_time, start_time, start_time, end_time, start_time, end_time)
        
        if exclude_id:
            query += " AND id != ?"
            params += (exclude_id,)
        
        return db_manager.execute_query(query, params)


class ReminderOperations:
    """提醒数据操作类"""
    
    @staticmethod
    def create_reminder(reminder_data: ReminderCreate) -> int:
        """创建提醒"""
        query = """
            INSERT INTO reminders (schedule_id, remind_at, remind_type, ai_recommended)
            VALUES (?, ?, ?, ?)
        """
        params = (
            reminder_data.schedule_id,
            reminder_data.remind_at,
            reminder_data.remind_type,
            reminder_data.ai_recommended
        )
        return db_manager.execute_update(query, params)
    
    @staticmethod
    def get_reminders_by_schedule(schedule_id: int) -> List[Dict[str, Any]]:
        """获取日程的所有提醒"""
        query = """
            SELECT r.*, s.title as schedule_title
            FROM reminders r
            JOIN schedules s ON r.schedule_id = s.id
            WHERE r.schedule_id = ?
            ORDER BY r.remind_at
        """
        return db_manager.execute_query(query, (schedule_id,))
    
    @staticmethod
    def get_pending_reminders() -> List[Dict[str, Any]]:
        """获取待发送的提醒"""
        query = """
            SELECT r.*, s.title as schedule_title
            FROM reminders r
            JOIN schedules s ON r.schedule_id = s.id
            WHERE r.is_sent = FALSE AND r.remind_at <= ?
            ORDER BY r.remind_at
        """
        return db_manager.execute_query(query, (datetime.now(),))
    
    @staticmethod
    def mark_reminder_sent(reminder_id: int) -> bool:
        """标记提醒为已发送"""
        query = "UPDATE reminders SET is_sent = TRUE WHERE id = ?"
        return db_manager.execute_update(query, (reminder_id,)) > 0
    
    @staticmethod
    def delete_reminder(reminder_id: int) -> bool:
        """删除提醒"""
        query = "DELETE FROM reminders WHERE id = ?"
        return db_manager.execute_update(query, (reminder_id,)) > 0


class LocationOperations:
    """地点数据操作类"""
    
    @staticmethod
    def create_location(location_data: LocationCreate) -> int:
        """创建地点"""
        query = """
            INSERT INTO locations (name, address, latitude, longitude, travel_time_cache)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (
            location_data.name,
            location_data.address,
            location_data.latitude,
            location_data.longitude,
            json.dumps(location_data.travel_time_cache) if location_data.travel_time_cache else None
        )
        return db_manager.execute_update(query, params)
    
    @staticmethod
    def get_location_by_id(location_id: int) -> Optional[Dict[str, Any]]:
        """根据ID获取地点"""
        query = "SELECT *, (SELECT COUNT(*) FROM schedules WHERE location_id = ?) as schedule_count FROM locations WHERE id = ?"
        result = db_manager.execute_query(query, (location_id, location_id))
        return result[0] if result else None
    
    @staticmethod
    def search_locations(keyword: str) -> List[Dict[str, Any]]:
        """搜索地点"""
        query = """
            SELECT *, (SELECT COUNT(*) FROM schedules WHERE location_id = locations.id) as schedule_count 
            FROM locations 
            WHERE name LIKE ? OR address LIKE ?
            ORDER BY name
        """
        return db_manager.execute_query(query, (f"%{keyword}%", f"%{keyword}%"))
    
    @staticmethod
    def update_location(location_id: int, update_data: LocationUpdate) -> bool:
        """更新地点"""
        update_fields = []
        params = []
        
        for field, value in update_data.dict(exclude_unset=True).items():
            if field == "travel_time_cache" and value is not None:
                update_fields.append(f"{field} = ?")
                params.append(json.dumps(value))
            elif value is not None:
                update_fields.append(f"{field} = ?")
                params.append(value)
        
        if not update_fields:
            return False
        
        params.append(location_id)
        query = f"UPDATE locations SET {', '.join(update_fields)} WHERE id = ?"
        return db_manager.execute_update(query, tuple(params)) > 0
    
    @staticmethod
    def delete_location(location_id: int) -> bool:
        """删除地点"""
        query = "DELETE FROM locations WHERE id = ?"
        return db_manager.execute_update(query, (location_id,)) > 0


class TagOperations:
    """标签数据操作类"""
    
    @staticmethod
    def create_tag(tag_data: TagCreate) -> int:
        """创建标签"""
        query = "INSERT INTO tags (name, color) VALUES (?, ?)"
        return db_manager.execute_update(query, (tag_data.name, tag_data.color))
    
    @staticmethod
    def get_all_tags() -> List[Dict[str, Any]]:
        """获取所有标签"""
        query = """
            SELECT t.*, (SELECT COUNT(*) FROM schedule_tags WHERE tag_id = t.id) as usage_count
            FROM tags t
            ORDER BY name
        """
        return db_manager.execute_query(query)
    
    @staticmethod
    def update_tag(tag_id: int, update_data: TagUpdate) -> bool:
        """更新标签"""
        update_fields = []
        params = []
        
        for field, value in update_data.dict(exclude_unset=True).items():
            if value is not None:
                update_fields.append(f"{field} = ?")
                params.append(value)
        
        if not update_fields:
            return False
        
        params.append(tag_id)
        query = f"UPDATE tags SET {', '.join(update_fields)} WHERE id = ?"
        return db_manager.execute_update(query, tuple(params)) > 0
    
    @staticmethod
    def delete_tag(tag_id: int) -> bool:
        """删除标签"""
        query = "DELETE FROM tags WHERE id = ?"
        return db_manager.execute_update(query, (tag_id,)) > 0
    
    @staticmethod
    def add_tags_to_schedule(schedule_id: int, tag_names: List[str]) -> bool:
        """为日程添加标签"""
        # 先获取或创建标签
        tag_ids = []
        for tag_name in tag_names:
            # 查找现有标签
            result = db_manager.execute_query("SELECT id FROM tags WHERE name = ?", (tag_name,))
            if result:
                tag_ids.append(result[0]['id'])
            else:
                # 创建新标签
                tag_id = db_manager.execute_update("INSERT INTO tags (name) VALUES (?)", (tag_name,))
                tag_ids.append(tag_id)
        
        # 添加关联关系
        query = "INSERT OR IGNORE INTO schedule_tags (schedule_id, tag_id) VALUES (?, ?)"
        params = [(schedule_id, tag_id) for tag_id in tag_ids]
        return db_manager.execute_many(query, params) > 0
    
    @staticmethod
    def get_schedule_tags(schedule_id: int) -> List[str]:
        """获取日程的标签"""
        query = """
            SELECT t.name
            FROM tags t
            JOIN schedule_tags st ON t.id = st.tag_id
            WHERE st.schedule_id = ?
        """
        result = db_manager.execute_query(query, (schedule_id,))
        return [row['name'] for row in result]


class UserPreferencesOperations:
    """用户偏好数据操作类"""
    
    @staticmethod
    def get_user_preferences() -> Optional[Dict[str, Any]]:
        """获取用户偏好"""
        query = "SELECT * FROM user_preferences WHERE id = 1"
        result = db_manager.execute_query(query)
        return result[0] if result else None
    
    @staticmethod
    def update_user_preferences(update_data: UserPreferencesUpdate) -> bool:
        """更新用户偏好"""
        update_fields = []
        params = []
        
        for field, value in update_data.dict(exclude_unset=True).items():
            if value is not None:
                update_fields.append(f"{field} = ?")
                params.append(value)
        
        if not update_fields:
            return False
        
        params.append(1)
        query = f"UPDATE user_preferences SET {', '.join(update_fields)} WHERE id = ?"
        return db_manager.execute_update(query, tuple(params)) > 0


class ConversationContextOperations:
    """对话上下文数据操作类"""
    
    @staticmethod
    def create_context(context_data: ConversationContextCreate) -> int:
        """创建对话上下文"""
        query = """
            INSERT INTO conversation_context (session_id, context_data, expires_at)
            VALUES (?, ?, ?)
        """
        params = (
            context_data.session_id,
            json.dumps(context_data.context_data),
            context_data.expires_at
        )
        return db_manager.execute_update(query, params)
    
    @staticmethod
    def get_context_by_session(session_id: str) -> Optional[Dict[str, Any]]:
        """获取会话上下文"""
        query = """
            SELECT * FROM conversation_context 
            WHERE session_id = ? AND (expires_at IS NULL OR expires_at > ?)
            ORDER BY created_at DESC
            LIMIT 1
        """
        result = db_manager.execute_query(query, (session_id, datetime.now()))
        return result[0] if result else None
    
    @staticmethod
    def cleanup_expired_contexts() -> int:
        """清理过期的上下文"""
        query = "DELETE FROM conversation_context WHERE expires_at IS NOT NULL AND expires_at <= ?"
        return db_manager.execute_update(query, (datetime.now(),))


class ProductivityAnalyticsOperations:
    """效率分析数据操作类"""
    
    @staticmethod
    def create_analytics(analytics_data: ProductivityAnalyticsCreate) -> int:
        """创建效率分析记录"""
        query = """
            INSERT INTO productivity_analytics 
            (date, total_schedules, completed_schedules, focus_hours, interruptions, mood_score, productivity_score)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            analytics_data.date,
            analytics_data.total_schedules,
            analytics_data.completed_schedules,
            analytics_data.focus_hours,
            analytics_data.interruptions,
            analytics_data.mood_score,
            analytics_data.productivity_score
        )
        return db_manager.execute_update(query, params)
    
    @staticmethod
    def get_analytics_by_date_range(start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """获取日期范围内的效率分析"""
        query = """
            SELECT * FROM productivity_analytics 
            WHERE date BETWEEN ? AND ?
            ORDER BY date
        """
        return db_manager.execute_query(query, (start_date, end_date))
    
    @staticmethod
    def update_analytics(date: date, update_data: ProductivityAnalyticsUpdate) -> bool:
        """更新效率分析"""
        update_fields = []
        params = []
        
        for field, value in update_data.dict(exclude_unset=True).items():
            if value is not None:
                update_fields.append(f"{field} = ?")
                params.append(value)
        
        if not update_fields:
            return False
        
        params.append(date)
        query = f"UPDATE productivity_analytics SET {', '.join(update_fields)} WHERE date = ?"
        return db_manager.execute_update(query, tuple(params)) > 0


class SmartSuggestionOperations:
    """智能建议数据操作类"""
    
    @staticmethod
    def create_suggestion(suggestion_data: SmartSuggestionCreate) -> int:
        """创建智能建议"""
        query = """
            INSERT INTO smart_suggestions 
            (schedule_id, suggestion_type, suggestion_content, confidence_score, is_accepted)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (
            suggestion_data.schedule_id,
            suggestion_data.suggestion_type,
            suggestion_data.suggestion_content,
            suggestion_data.confidence_score,
            suggestion_data.is_accepted
        )
        return db_manager.execute_update(query, params)
    
    @staticmethod
    def get_suggestions_by_schedule(schedule_id: int) -> List[Dict[str, Any]]:
        """获取日程的智能建议"""
        query = """
            SELECT * FROM smart_suggestions 
            WHERE schedule_id = ?
            ORDER BY created_at DESC
        """
        return db_manager.execute_query(query, (schedule_id,))
    
    @staticmethod
    def accept_suggestion(suggestion_id: int) -> bool:
        """接受智能建议"""
        query = """
            UPDATE smart_suggestions 
            SET is_accepted = TRUE, applied_at = ?
            WHERE id = ?
        """
        return db_manager.execute_update(query, (datetime.now(), suggestion_id)) > 0