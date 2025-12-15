"""
日程服务
Schedule service
"""

from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any
from ..database import ScheduleOperations, ReminderOperations, LocationOperations, TagOperations, db_manager
from ..schemas import (
    ScheduleCreate, ScheduleUpdate, ScheduleQuery, Schedule,
    ReminderCreate, Reminder, Location
)


class ScheduleService:
    """日程服务类"""
    
    @staticmethod
    def create_schedule(schedule_data: ScheduleCreate) -> Dict[str, Any]:
        """创建日程"""
        try:
            # 检查时间冲突
            conflicts = ScheduleOperations.get_schedule_conflicts(
                schedule_data.start_time, 
                schedule_data.end_time
            )
            
            if conflicts:
                return {
                    "success": False,
                    "message": "日程时间冲突",
                    "conflicts": conflicts
                }
            
            # 创建日程
            schedule_id = ScheduleOperations.create_schedule(schedule_data)
            
            # 添加标签
            if schedule_data.tags:
                TagOperations.add_tags_to_schedule(schedule_id, schedule_data.tags)
            
            # 创建提醒
            if schedule_data.reminders:
                # 直接从schedule_data获取开始时间用于计算提醒时间
                schedule_start_time = schedule_data.start_time
                
                print(f"DEBUG: 准备创建 {len(schedule_data.reminders)} 个提醒")
                print(f"DEBUG: 日程开始时间: {schedule_start_time}")
                
                for reminder_data in schedule_data.reminders:
                    print(f"DEBUG: 处理提醒数据: {reminder_data}")
                    
                    # 计算具体的提醒时间
                    if 'minutes_before' in reminder_data and schedule_start_time:
                        remind_at = schedule_start_time - timedelta(minutes=reminder_data['minutes_before'])
                        print(f"DEBUG: 计算出的提醒时间: {remind_at}")
                        
                        reminder_create = ReminderCreate(
                            schedule_id=schedule_id,
                            remind_at=remind_at,
                            remind_type=reminder_data.get('type', 'notification'),
                            ai_recommended=True  # 标记为AI解析的提醒
                        )
                    elif 'remind_at' in reminder_data:
                        # 如果已经有具体的提醒时间，直接使用
                        reminder_create = ReminderCreate(
                            schedule_id=schedule_id,
                            **reminder_data
                        )
                    else:
                        # 跳过无效的提醒数据
                        print(f"DEBUG: 跳过无效提醒数据: {reminder_data}")
                        continue
                    
                    print(f"DEBUG: 创建提醒对象: {reminder_create}")
                    try:
                        reminder_id = ReminderOperations.create_reminder(reminder_create)
                        print(f"DEBUG: 提醒创建成功，ID: {reminder_id}")
                    except Exception as e:
                        print(f"DEBUG: 提醒创建失败: {e}")
            
            # 获取创建的日程
            schedule = ScheduleOperations.get_schedule_by_id(schedule_id)
            schedule['tags'] = TagOperations.get_schedule_tags(schedule_id)
            schedule['reminders'] = ReminderOperations.get_reminders_by_schedule(schedule_id)
            
            return {
                "success": True,
                "message": "日程创建成功",
                "schedule": schedule
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"创建日程失败: {str(e)}"
            }
    
    @staticmethod
    def get_schedule_by_id(schedule_id: int) -> Dict[str, Any]:
        """根据ID获取日程"""
        try:
            schedule = ScheduleOperations.get_schedule_by_id(schedule_id)
            if not schedule:
                return {
                    "success": False,
                    "message": "日程不存在"
                }
            
            # 获取标签和提醒
            schedule['tags'] = TagOperations.get_schedule_tags(schedule_id)
            schedule['reminders'] = ReminderOperations.get_reminders_by_schedule(schedule_id)
            
            return {
                "success": True,
                "schedule": schedule
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"获取日程失败: {str(e)}"
            }
    
    @staticmethod
    def get_schedules(query_params: ScheduleQuery) -> Dict[str, Any]:
        """查询日程列表"""
        try:
            schedules = ScheduleOperations.get_schedules(query_params)
            
            # 为每个日程添加标签和提醒
            for schedule in schedules:
                schedule_id = schedule['id']
                schedule['tags'] = TagOperations.get_schedule_tags(schedule_id)
                schedule['reminders'] = ReminderOperations.get_reminders_by_schedule(schedule_id)
            
            # 获取总数
            query_dict = query_params.dict(exclude={'limit', 'offset'})
            total_schedules = len(ScheduleOperations.get_schedules(
                ScheduleQuery(**query_dict, limit=1000)
            ))
            
            return {
                "success": True,
                "schedules": schedules,
                "total": total_schedules,
                "limit": query_params.limit,
                "offset": query_params.offset
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"查询日程失败: {str(e)}"
            }
    
    @staticmethod
    def update_schedule(schedule_id: int, update_data: ScheduleUpdate) -> Dict[str, Any]:
        """更新日程"""
        try:
            # 检查日程是否存在
            existing_schedule = ScheduleOperations.get_schedule_by_id(schedule_id)
            if not existing_schedule:
                return {
                    "success": False,
                    "message": "日程不存在"
                }
            
            # 如果更新时间，检查冲突
            if update_data.start_time or update_data.end_time:
                start_time = update_data.start_time or existing_schedule['start_time']
                end_time = update_data.end_time or existing_schedule['end_time']
                
                conflicts = ScheduleOperations.get_schedule_conflicts(
                    start_time, end_time, exclude_id=schedule_id
                )
                
                if conflicts:
                    return {
                        "success": False,
                        "message": "日程时间冲突",
                        "conflicts": conflicts
                    }
            
            # 更新日程
            success = ScheduleOperations.update_schedule(schedule_id, update_data)
            
            if not success:
                return {
                    "success": False,
                    "message": "没有需要更新的字段"
                }
            
            # 获取更新后的日程
            updated_schedule = ScheduleOperations.get_schedule_by_id(schedule_id)
            updated_schedule['tags'] = TagOperations.get_schedule_tags(schedule_id)
            updated_schedule['reminders'] = ReminderOperations.get_reminders_by_schedule(schedule_id)
            
            return {
                "success": True,
                "message": "日程更新成功",
                "schedule": updated_schedule
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"更新日程失败: {str(e)}"
            }
    
    @staticmethod
    def delete_schedule(schedule_id: int) -> Dict[str, Any]:
        """删除日程"""
        try:
            # 检查日程是否存在
            existing_schedule = ScheduleOperations.get_schedule_by_id(schedule_id)
            if not existing_schedule:
                return {
                    "success": False,
                    "message": "日程不存在"
                }
            
            # 删除日程（会级联删除相关的提醒和标签关联）
            success = ScheduleOperations.delete_schedule(schedule_id)
            
            if success:
                return {
                    "success": True,
                    "message": "日程删除成功"
                }
            else:
                return {
                    "success": False,
                    "message": "删除日程失败"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"删除日程失败: {str(e)}"
            }
    
    @staticmethod
    def get_schedule_conflicts(start_time: datetime, end_time: datetime, exclude_id: Optional[int] = None) -> Dict[str, Any]:
        """获取日程冲突"""
        try:
            conflicts = ScheduleOperations.get_schedule_conflicts(start_time, end_time, exclude_id)
            
            return {
                "success": True,
                "conflicts": conflicts,
                "has_conflict": len(conflicts) > 0
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"检查冲突失败: {str(e)}"
            }
    
    @staticmethod
    def search_schedules(keyword: str, limit: int = 50) -> Dict[str, Any]:
        """搜索日程"""
        try:
            query_params = ScheduleQuery(
                keyword=keyword,
                limit=limit,
                sort_by="start_time",
                sort_order="desc"
            )
            
            result = ScheduleService.get_schedules(query_params)
            return result
            
        except Exception as e:
            return {
                "success": False,
                "message": f"搜索日程失败: {str(e)}"
            }
    
    @staticmethod
    def get_schedules_by_date_range(start_date: date, end_date: date) -> Dict[str, Any]:
        """获取日期范围内的日程"""
        try:
            query_params = ScheduleQuery(
                start_date=start_date,
                end_date=end_date,
                limit=1000,
                sort_by="start_time",
                sort_order="asc"
            )
            
            result = ScheduleService.get_schedules(query_params)
            return result
            
        except Exception as e:
            return {
                "success": False,
                "message": f"获取日期范围日程失败: {str(e)}"
            }
    
    @staticmethod
    def get_upcoming_schedules(hours: int = 24) -> Dict[str, Any]:
        """获取即将到来的日程"""
        try:
            from datetime import timedelta
            
            now = datetime.now()
            end_time = now + timedelta(hours=hours)
            
            query = f"""
                SELECT s.*, l.name as location_name, l.address as location_address
                FROM schedules s
                LEFT JOIN locations l ON s.location_id = l.id
                WHERE s.status != 'cancelled' 
                AND s.start_time BETWEEN ? AND ?
                ORDER BY s.start_time
                LIMIT 50
            """
            
            schedules = db_manager.execute_query(query, (now, end_time))
            
            # 为每个日程添加标签和提醒
            for schedule in schedules:
                schedule_id = schedule['id']
                schedule['tags'] = TagOperations.get_schedule_tags(schedule_id)
                schedule['reminders'] = ReminderOperations.get_reminders_by_schedule(schedule_id)
            
            return {
                "success": True,
                "schedules": schedules,
                "total": len(schedules)
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"获取即将到来的日程失败: {str(e)}"
            }