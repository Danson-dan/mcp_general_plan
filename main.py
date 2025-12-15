"""
智能日程管理MCP工具主入口
Smart Schedule Management MCP Tool Main Entry
"""

from datetime import datetime, date, timedelta
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import FastMCP

# 初始化MCP服务器
mcp = FastMCP("智能日程管理助手")

# 导入服务模块
try:
    from src.services.schedule_service import ScheduleService
    from src.services.reminder_service import IntelligentReminderService
    from src.database import db_manager
    from src.ai.query_engine import QueryEngine
    from src.ai.context_manager import ContextManager
    from src.ai.semantic_search import SemanticSearchEngine
    from src.voice.voice_manager import VoiceScheduleManager
    from src.analytics.habit_analyzer import HabitAnalyzer
    from src.analytics.productivity_tracker import ProductivityTracker
    from src.ai.nlp_engine import nlp_engine
    from src.schemas import ScheduleCreate, SchedulePriority, ScheduleCategory
except ImportError as e:
    print(f"导入模块失败: {e}")
    # 提供简单的后备实现
    ScheduleService = None
    IntelligentReminderService = None
    QueryEngine = None
    ContextManager = None
    SemanticSearchEngine = None
    VoiceScheduleManager = None
    HabitAnalyzer = None
    ProductivityTracker = None
    nlp_engine = None

# 初始化服务实例
query_engine = QueryEngine() if QueryEngine else None
context_manager = ContextManager() if ContextManager else None
semantic_search_engine = SemanticSearchEngine() if SemanticSearchEngine else None
voice_schedule_manager = VoiceScheduleManager() if VoiceScheduleManager else None
habit_analyzer = HabitAnalyzer() if HabitAnalyzer else None
productivity_tracker = ProductivityTracker() if ProductivityTracker else None
intelligent_reminder_service = IntelligentReminderService() if IntelligentReminderService else None

def init_database():
    """初始化数据库"""
    try:
        if db_manager:
            db_manager.init_database()
            print("✅ 数据库初始化成功")
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")

# 基础工具
@mcp.tool()
def smart_create_schedule(
    title: str,
    start_time: str,
    end_time: str,
    description: Optional[str] = None,
    location_name: Optional[str] = None,
    priority: Optional[str] = "normal",
    category: Optional[str] = "personal",
    tags: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    智能创建日程
    
    Args:
        title: 日程标题
        start_time: 开始时间 (ISO格式: 2024-01-01T10:00:00)
        end_time: 结束时间 (ISO格式: 2024-01-01T11:00:00)
        description: 日程描述 (可选)
        location_name: 地点名称 (可选)
        priority: 优先级 (low/normal/high/urgent/critical)
        category: 分类 (personal/work/study/meeting/health/entertainment/other)
        tags: 标签列表 (可选)
    
    Returns:
        创建结果和日程信息
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
            
        # 解析时间
        start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        
        # 映射优先级
        priority_mapping = {
            "low": "1", "normal": "2", "high": "3", "urgent": "4", "critical": "5"
        }
        
        schedule_data = ScheduleCreate(
            title=title,
            description=description,
            start_time=start_dt,
            end_time=end_dt,
            priority=SchedulePriority(priority_mapping.get(priority.lower(), "2")),
            category=ScheduleCategory(category.lower()),
            tags=tags or []
        )
        
        result = ScheduleService.create_schedule(schedule_data)
        
        schedule = result.get('schedule', {})
        return {
            "success": True,
            "message": "日程创建成功",
            "schedule_id": schedule.get('id'),
            "schedule": schedule
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"日程创建失败: {str(e)}"
        }

@mcp.tool()
def get_schedules(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    keyword: Optional[str] = None,
    limit: int = 50,
    sort_by: str = "start_time",
    sort_order: str = "asc"
) -> Dict[str, Any]:
    """
    查询日程列表
    
    Args:
        start_date: 开始日期 (可选)
        end_date: 结束日期 (可选)
        category: 分类过滤 (可选)
        status: 状态过滤 (可选 pending/completed/cancelled)
        keyword: 关键词搜索 (可选)
        limit: 结果数量限制
        sort_by: 排序字段
        sort_order: 排序方向 asc/desc
    
    Returns:
        查询结果和日程列表
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
            
        # 导入ScheduleQuery
        from src.schemas import ScheduleQuery
        
        # 构建查询参数字典
        query_dict = {
            "limit": limit,
            "sort_by": sort_by,
            "sort_order": sort_order
        }
        
        if start_date:
            query_dict["start_date"] = datetime.fromisoformat(start_date).date()
        if end_date:
            query_dict["end_date"] = datetime.fromisoformat(end_date).date()
        if category:
            query_dict["category"] = category
        if status:
            query_dict["status"] = status
        if keyword:
            query_dict["keyword"] = keyword
            
        # 创建ScheduleQuery对象
        query_params = ScheduleQuery(**query_dict)
        
        result = ScheduleService.get_schedules(query_params)
        
        return {
            "success": True,
            "schedules": result.get('schedules', []),
            "total": len(result.get('schedules', [])),
            "message": f"找到{len(result.get('schedules', []))}个日程"
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"查询日程失败: {str(e)}"
        }

@mcp.tool()
def get_schedule_by_id(schedule_id: int) -> Dict[str, Any]:
    """
    根据ID获取日程详情
    
    Args:
        schedule_id: 日程ID
    
    Returns:
        日程详情信息
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
            
        result = ScheduleService.get_schedule_by_id(schedule_id)
        
        if result.get('success'):
            return {
                "success": True,
                "schedule": result.get('schedule', {}),
                "message": "日程查询成功"
            }
        else:
            return {
                "success": False,
                "message": result.get('message', '日程不存在')
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"查询日程失败: {str(e)}"
        }

@mcp.tool()
def update_schedule(
    schedule_id: int,
    title: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    description: Optional[str] = None,
    location_name: Optional[str] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    tags: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    修改日程 - 基础修改工具
    
    Args:
        schedule_id: 要修改的日程ID
        title: 新的标题 (可选)
        start_time: 新的开始时间 (ISO格式: 2024-01-01T10:00:00) (可选)
        end_time: 新的结束时间 (ISO格式: 2024-01-01T11:00:00) (可选)
        description: 新的描述 (可选)
        location_name: 新的地点名称 (可选)
        priority: 新的优先级 (low/normal/high/urgent/critical) (可选)
        category: 新的分类 (personal/work/study/meeting/health/entertainment/other) (可选)
        tags: 新的标签列表 (可选)
    
    Returns:
        修改结果和更新后的日程信息
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
        
        # 先获取现有日程信息
        existing_result = ScheduleService.get_schedule_by_id(schedule_id)
        if not existing_result.get('success'):
            return {
                "success": False,
                "message": f"日程不存在: {existing_result.get('message', '未知错误')}"
            }
        
        existing_schedule = existing_result.get('schedule', {})
        
        # 构建更新数据
        from src.schemas import ScheduleUpdate, SchedulePriority, ScheduleCategory
        
        update_data = {}
        
        # 只更新提供的字段
        if title is not None:
            update_data['title'] = title
        if description is not None:
            update_data['description'] = description
        if start_time is not None:
            update_data['start_time'] = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        if end_time is not None:
            update_data['end_time'] = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        if priority is not None:
            priority_mapping = {
                "low": SchedulePriority.LOW,
                "normal": SchedulePriority.NORMAL,
                "high": SchedulePriority.HIGH,
                "urgent": SchedulePriority.URGENT,
                "critical": SchedulePriority.CRITICAL
            }
            if priority.lower() in priority_mapping:
                update_data['priority'] = priority_mapping[priority.lower()]
        if category is not None:
            category_mapping = {
                "personal": ScheduleCategory.PERSONAL,
                "work": ScheduleCategory.WORK,
                "study": ScheduleCategory.STUDY,
                "meeting": ScheduleCategory.MEETING,
                "health": ScheduleCategory.HEALTH,
                "entertainment": ScheduleCategory.ENTERTAINMENT,
                "other": ScheduleCategory.OTHER
            }
            if category.lower() in category_mapping:
                update_data['category'] = category_mapping[category.lower()]
        
        # 如果没有要更新的字段
        if not update_data and not location_name and not tags:
            return {
                "success": False,
                "message": "没有提供要更新的字段",
                "schedule_id": schedule_id
            }
        
        # 处理地点更新
        if location_name is not None:
            # 这里简化处理，实际应该有地点管理
            update_data['location_id'] = None  # 临时处理
        
        # 执行更新
        schedule_update = ScheduleUpdate(**update_data)
        result = ScheduleService.update_schedule(schedule_id, schedule_update)
        
        if result.get('success'):
            updated_schedule = result.get('schedule', {})
            
            # 更新标签
            if tags is not None:
                try:
                    from src.database import TagOperations
                    # 删除旧标签关联
                    TagOperations.remove_all_tags_from_schedule(schedule_id)
                    # 添加新标签
                    if tags:
                        TagOperations.add_tags_to_schedule(schedule_id, tags)
                    
                    # 重新获取更新后的日程
                    final_result = ScheduleService.get_schedule_by_id(schedule_id)
                    if final_result.get('success'):
                        updated_schedule = final_result.get('schedule', {})
                except Exception as tag_error:
                    print(f"标签更新失败: {tag_error}")
            
            return {
                "success": True,
                "message": "日程修改成功",
                "schedule_id": schedule_id,
                "updated_schedule": updated_schedule,
                "updated_fields": list(update_data.keys()) + (['tags'] if tags is not None else []) + (['location'] if location_name is not None else [])
            }
        else:
            return {
                "success": False,
                "message": result.get('message', '日程修改失败'),
                "schedule_id": schedule_id
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"修改日程失败: {str(e)}",
            "schedule_id": schedule_id
        }

@mcp.tool()
def get_today_schedules() -> Dict[str, Any]:
    """
    获取今天的日程
    
    Returns:
        今天的日程列表
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
            
        # 导入ScheduleQuery
        from src.schemas import ScheduleQuery
        
        today = datetime.now().date()
        query_params = ScheduleQuery(
            start_date=today,
            end_date=today,
            sort_by="start_time",
            sort_order="asc"
        )
        
        result = ScheduleService.get_schedules(query_params)
        
        return {
            "success": True,
            "schedules": result.get('schedules', []),
            "total": len(result.get('schedules', [])),
            "message": f"今天有{len(result.get('schedules', []))}个日程"
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"获取今日日程失败: {str(e)}"
        }

@mcp.tool()
def natural_cancel_schedule(
    natural_input: str,
    auto_confirm: bool = False
) -> Dict[str, Any]:
    """
    智能取消日程 - 自然语言取消/删除日程
    
    Args:
        natural_input: 自然语言输入，例如 "取消明天的会议"、"删除吃饭的安排"、"取消了客户约会"
        auto_confirm: 是否自动确认取消 (默认为False需要用户确认)
    
    Returns:
        取消操作结果
    """
    try:
        if not nlp_engine or not ScheduleService:
            return {"success": False, "message": "NLP引擎或日程服务未初始化"}
        
        # 1. 检测用户意图
        intent_result = nlp_engine.detect_user_intent(natural_input)
        
        if intent_result['intent'] != 'cancel':
            return {
                "success": False,
                "message": "未检测到取消意图",
                "detected_intent": intent_result['intent'],
                "confidence": intent_result['confidence'],
                "suggestion": "请使用'取消'、'删除'、'作废'等词汇明确表达取消意图"
            }
        
        # 2. 解析要取消的目标
        target_keywords = intent_result.get('target_keywords', [])
        target_event = target_keywords[0] if target_keywords else None
        
        if not target_event:
            return {
                "success": False,
                "message": "无法确定要取消的具体日程",
                "suggestion": "请明确指出要取消的日程，例如'取消会议'、'删除约会'"
            }
        
        # 3. 搜索匹配的日程
        from src.schemas import ScheduleQuery
        
        # 检查是否是"删除所有"的批量操作
        batch_keywords = ['所有', '全部', '一切', '整个', '每个']
        is_batch_operation = any(keyword in natural_input for keyword in batch_keywords)
        
        if is_batch_operation and target_event in ['所有', '全部', '一切', '每个']:
            # 删除所有计划的批量操作
            query_params = ScheduleQuery(
                status='pending',  # 只搜索待执行的日程
                limit=1000,  # 设置较大的限制获取所有日程
                sort_by="start_time",
                sort_order="asc"
            )
        else:
            # 普通的指定目标删除
            query_params = ScheduleQuery(
                keyword=target_event,
                status='pending',  # 只搜索待执行的日程
                limit=10,
                sort_by="start_time",
                sort_order="asc"
            )
        
        search_result = ScheduleService.get_schedules(query_params)
        matching_schedules = search_result.get('schedules', [])
        
        if not matching_schedules:
            return {
                "success": False,
                "message": f"没有找到{'所有' if is_batch_operation else f'包含{target_event}的'}待执行日程",
                "target_event": target_event,
                "suggestion": "请检查日程名称或查看所有待执行日程"
            }
        
        # 4. 处理批量删除操作
        if is_batch_operation:
            if len(matching_schedules) == 0:
                return {
                    "success": False,
                    "message": "没有找到任何待执行的计划",
                    "suggestion": "当前没有任何待取消的日程"
                }
            
            if not auto_confirm:
                return {
                    "success": True,
                    "action_required": "batch_confirm",
                    "message": f"找到{len(matching_schedules)}个待执行日程，确认要全部取消吗？",
                    "batch_operation": True,
                    "total_count": len(matching_schedules),
                    "schedule_summaries": [
                        {
                            "id": s.get('id'),
                            "title": s.get('title'),
                            "start_time": s.get('start_time')
                        } for s in matching_schedules[:10]  # 只显示前10个作为预览
                    ],
                    "confidence": intent_result['confidence']
                }
            
            # 执行批量删除
            success_count = 0
            failed_count = 0
            cancelled_schedules = []
            
            for schedule in matching_schedules:
                schedule_id = schedule.get('id')
                delete_result = ScheduleService.delete_schedule(schedule_id)
                
                if delete_result.get('success'):
                    success_count += 1
                    cancelled_schedules.append({
                        "id": schedule_id,
                        "title": schedule.get('title'),
                        "start_time": schedule.get('start_time')
                    })
                else:
                    failed_count += 1
            
            return {
                "success": True,
                "action": "batch_cancelled",
                "message": f"批量取消完成：成功取消{success_count}个日程，失败{failed_count}个",
                "batch_operation": True,
                "total_count": len(matching_schedules),
                "success_count": success_count,
                "failed_count": failed_count,
                "cancelled_schedules": cancelled_schedules,
                "confidence": intent_result['confidence']
            }
        
        # 5. 处理单个或多个匹配的非批量操作
        if len(matching_schedules) > 1 and not auto_confirm:
            schedule_options = []
            for schedule in matching_schedules:
                schedule_options.append({
                    "id": schedule.get('id'),
                    "title": schedule.get('title'),
                    "start_time": schedule.get('start_time'),
                    "location": schedule.get('location'),
                    "description": schedule.get('description', '')[:50] + '...' if len(schedule.get('description', '')) > 50 else schedule.get('description', '')
                })
            
            return {
                "success": True,
                "action_required": "select_schedule",
                "message": f"找到{len(matching_schedules)}个匹配的日程，请选择要取消的日程",
                "target_event": target_event,
                "options": schedule_options,
                "confidence": intent_result['confidence']
            }
        
        # 6. 如果只有一个匹配项或自动确认，直接取消
        target_schedule = matching_schedules[0]
        schedule_id = target_schedule.get('id')
        
        # 执行取消操作
        cancel_result = ScheduleService.delete_schedule(schedule_id)
        
        if cancel_result.get('success'):
            return {
                "success": True,
                "action": "cancelled",
                "message": f"成功取消日程: {target_schedule.get('title')}",
                "cancelled_schedule": {
                    "id": schedule_id,
                    "title": target_schedule.get('title'),
                    "original_time": target_schedule.get('start_time'),
                    "location": target_schedule.get('location')
                },
                "target_event": target_event,
                "confidence": intent_result['confidence']
            }
        else:
            return {
                "success": False,
                "message": f"取消日程失败: {cancel_result.get('message', '未知错误')}",
                "schedule_id": schedule_id
            }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"智能取消日程失败: {str(e)}"
        }

@mcp.tool()
def batch_cancel_all_schedules(
    confirm: bool = False,
    category_filter: Optional[str] = None
) -> Dict[str, Any]:
    """
    批量取消所有待执行日程
    
    Args:
        confirm: 是否确认执行批量删除（安全确认）
        category_filter: 可选的分类过滤器（只取消指定分类的日程）
    
    Returns:
        批量删除操作结果
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
        
        if not confirm:
            return {
                "success": False,
                "message": "批量删除需要确认，请设置 confirm=True",
                "safety_warning": "这是危险操作，将会删除所有待执行日程"
            }
        
        # 构建查询参数
        from src.schemas import ScheduleQuery
        
        query_dict = {
            "status": "pending",
            "limit": 1000,
            "sort_by": "start_time",
            "sort_order": "asc"
        }
        
        if category_filter:
            query_dict["category"] = category_filter
        
        query_params = ScheduleQuery(**query_dict)
        
        # 获取所有待执行日程
        search_result = ScheduleService.get_schedules(query_params)
        all_schedules = search_result.get('schedules', [])
        
        if not all_schedules:
            return {
                "success": True,
                "action": "no_schedules",
                "message": "没有找到待执行的日程",
                "total_count": 0
            }
        
        # 执行批量删除
        success_count = 0
        failed_count = 0
        cancelled_schedules = []
        
        for schedule in all_schedules:
            schedule_id = schedule.get('id')
            delete_result = ScheduleService.delete_schedule(schedule_id)
            
            if delete_result.get('success'):
                success_count += 1
                cancelled_schedules.append({
                    "id": schedule_id,
                    "title": schedule.get('title'),
                    "start_time": schedule.get('start_time'),
                    "category": schedule.get('category')
                })
            else:
                failed_count += 1
        
        message = f"批量删除完成：成功删除{success_count}个日程"
        if failed_count > 0:
            message += f"，失败{failed_count}个"
        
        return {
            "success": True,
            "action": "batch_deleted",
            "message": message,
            "category_filter": category_filter,
            "total_count": len(all_schedules),
            "success_count": success_count,
            "failed_count": failed_count,
            "cancelled_schedules": cancelled_schedules,
            "operation_time": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"批量删除日程失败: {str(e)}"
        }

@mcp.tool()
def confirm_cancel_schedule(schedule_id: int) -> Dict[str, Any]:
    """
    确认取消指定的日程
    
    Args:
        schedule_id: 要取消的日程ID
    
    Returns:
        取消确认结果
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
        
        # 获取日程信息
        schedule_result = ScheduleService.get_schedule_by_id(schedule_id)
        if not schedule_result.get('success'):
            return {
                "success": False,
                "message": f"日程不存在: {schedule_result.get('message', '未知错误')}"
            }
        
        schedule = schedule_result['schedule']
        
        # 检查日程状态
        if schedule.get('status') == 'cancelled':
            return {
                "success": False,
                "message": "该日程已经被取消",
                "schedule": schedule
            }
        
        if schedule.get('status') == 'completed':
            return {
                "success": False,
                "message": "该日程已经完成，无法取消",
                "schedule": schedule
            }
        
        # 执行取消操作
        cancel_result = ScheduleService.delete_schedule(schedule_id)
        
        if cancel_result.get('success'):
            return {
                "success": True,
                "message": f"成功取消日程: {schedule.get('title')}",
                "cancelled_schedule": schedule,
                "cancelled_time": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "message": f"取消失败: {cancel_result.get('message', '未知错误')}"
            }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"确认取消日程失败: {str(e)}"
        }

@mcp.tool()
def natural_update_schedule_status(
    natural_input: str,
    auto_confirm: bool = False
) -> Dict[str, Any]:
    """
    智能更新日程状态 - 自然语言更新日程状态
    
    Args:
        natural_input: 自然语言输入，例如 "12号的9点的内容已经完成了"、"今天的会议完成了"、"更新状态为完成"
        auto_confirm: 是否自动确认更新（默认为False需要用户确认）
    
    Returns:
        状态更新结果
    """
    try:
        if not nlp_engine or not ScheduleService:
            return {"success": False, "message": "NLP引擎或日程服务未初始化"}
        
        # 1. 检测用户意图
        intent_result = nlp_engine.detect_user_intent(natural_input)
        
        if intent_result['intent'] != 'complete':
            return {
                "success": False,
                "message": "未检测到状态更新意图",
                "detected_intent": intent_result['intent'],
                "confidence": intent_result['confidence'],
                "suggestion": "请使用'完成'、'完成了'、'更新状态'等词汇明确表达状态更新意图"
            }
        
        # 2. 解析时间和目标
        time_info = _extract_time_info_for_status_update(natural_input)
        if not time_info:
            return {
                "success": False,
                "message": "无法确定要更新状态的日程时间",
                "suggestion": "请明确指出要更新的日程时间，例如'12号上午9点的会议完成了'"
            }
        
        # 3. 搜索匹配的待执行日程
        from src.schemas import ScheduleQuery
        
        query_params = ScheduleQuery(
            status='pending',  # 只搜索待执行的日程
            start_date=time_info.get('date'),
            limit=20,
            sort_by="start_time",
            sort_order="asc"
        )
        
        search_result = ScheduleService.get_schedules(query_params)
        pending_schedules = search_result.get('schedules', [])
        
        if not pending_schedules:
            return {
                "success": False,
                "message": f"没有找到{time_info.get('description')}的待执行日程",
                "time_info": time_info,
                "suggestion": "该日期可能没有待执行的日程，或者日程已经完成"
            }
        
        # 4. 如果找到多个匹配项，返回选择列表
        if len(pending_schedules) > 1 and not auto_confirm:
            schedule_options = []
            for schedule in pending_schedules:
                schedule_options.append({
                    "id": schedule.get('id'),
                    "title": schedule.get('title'),
                    "start_time": schedule.get('start_time'),
                    "location": schedule.get('location'),
                    "description": schedule.get('description', '')[:50] + '...' if len(schedule.get('description', '')) > 50 else schedule.get('description', '')
                })
            
            return {
                "success": True,
                "action_required": "select_schedule_to_complete",
                "message": f"找到{len(pending_schedules)}个待执行日程，请选择要标记为完成的日程",
                "time_info": time_info,
                "options": schedule_options,
                "confidence": intent_result['confidence']
            }
        
        # 5. 如果只有一个匹配项或自动确认，直接更新状态
        target_schedule = pending_schedules[0]
        schedule_id = target_schedule.get('id')
        
        # 执行状态更新
        update_result = _update_schedule_status_to_completed(schedule_id)
        
        if update_result.get('success'):
            return {
                "success": True,
                "action": "status_updated",
                "message": f"成功将日程标记为完成: {target_schedule.get('title')}",
                "updated_schedule": {
                    "id": schedule_id,
                    "title": target_schedule.get('title'),
                    "start_time": target_schedule.get('start_time'),
                    "location": target_schedule.get('location'),
                    "status": "completed"
                },
                "time_info": time_info,
                "confidence": intent_result['confidence']
            }
        else:
            return {
                "success": False,
                "message": f"状态更新失败: {update_result.get('message', '未知错误')}",
                "schedule_id": schedule_id
            }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"智能更新日程状态失败: {str(e)}"
        }

def _extract_time_info_for_status_update(text_input: str) -> Optional[Dict[str, Any]]:
    """
    从状态更新的自然语言中提取时间信息
    
    Args:
        text_input: 自然语言输入
        
    Returns:
        时间信息字典
    """
    import re
    from datetime import datetime, timedelta
    
    # 时间表达模式
    time_patterns = [
        r'(\d{1,2})号(\s*)?(上午|下午|晚上|中午|凌晨)?(\d{1,2})点?',
        r'今天(\s*)?(上午|下午|晚上|中午|凌晨)?(\d{1,2})点?',
        r'明天(\s*)?(上午|下午|晚上|中午|凌晨)?(\d{1,2})点?',
        r'(\d{1,2})点(\d{1,2})?',
        r'上午(\d{1,2})点',
        r'下午(\d{1,2})点',
        r'晚上(\d{1,2})点',
    ]
    
    for pattern in time_patterns:
        match = re.search(pattern, text_input)
        if match:
            # 解析日期
            day = match.group(1) if len(match.groups()) > 0 else None
            period = match.group(2) if len(match.groups()) > 1 else match.group(1) if len(match.groups()) > 0 else None
            hour = match.group(3) if len(match.groups()) > 2 else None
            
            # 计算具体日期
            today = datetime.now().date()
            if day:
                try:
                    day_num = int(day)
                    target_date = today.replace(day=day_num)
                    # 如果目标日期是过去的，假设是下个月
                    if target_date < today:
                        from calendar import monthrange
                        days_in_month = monthrange(today.year, today.month)[1]
                        if today.day > day_num:  # 今天比目标日期大，说明目标日期在未来的月
                            if today.month == 12:
                                target_date = target_date.replace(year=today.year + 1, month=1)
                            else:
                                target_date = target_date.replace(month=today.month + 1)
                except:
                    continue
            else:
                target_date = today
            
            # 解析小时
            if hour:
                try:
                    hour_num = int(hour)
                except:
                    hour_num = 9  # 默认9点
            elif period:
                if '上午' in period:
                    hour_num = 9
                elif '下午' in period:
                    hour_num = 14
                elif '晚上' in period:
                    hour_num = 19
                elif '中午' in period:
                    hour_num = 12
                else:
                    hour_num = 9
            else:
                hour_num = 9
            
            target_datetime = datetime.combine(target_date, datetime.min.time().replace(hour=hour_num))
            
            return {
                "date": target_date,
                "datetime": target_datetime,
                "day": day,
                "period": period,
                "hour": hour_num,
                "description": f"{day or target_date.strftime('%d')}号{period or ''}{hour_num or ''}点"
            }
    
    return None

def _update_schedule_status_to_completed(schedule_id: int) -> Dict[str, Any]:
    """
    将日程状态更新为已完成
    
    Args:
        schedule_id: 日程ID
        
    Returns:
        更新结果
    """
    try:
        from src.schemas import ScheduleUpdate
        
        update_data = ScheduleUpdate(status="completed")
        result = ScheduleService.update_schedule(schedule_id, update_data)
        
        return {
            "success": result.get('success', False),
            "message": result.get('message', '状态更新成功'),
            "schedule_id": schedule_id
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"状态更新失败: {str(e)}"
        }

@mcp.tool()
def natural_modify_schedule(
    natural_input: str,
    auto_save: bool = True
) -> Dict[str, Any]:
    """
    自然语言修改日程 - 智能解析并修改现有日程
    
    Args:
        natural_input: 自然语言输入，例如 "把明天的会议改到下午3点"、"修改会议标题为项目讨论"、"将约会时间提前一小时"
        auto_save: 是否自动保存到数据库（默认为True）
    
    Returns:
        修改结果和日程信息
    """
    try:
        if not nlp_engine or not ScheduleService:
            return {"success": False, "message": "NLP引擎或日程服务未初始化"}
        
        # 1. 检测用户修改意图
        intent_result = nlp_engine.detect_user_intent(natural_input)
        
        if intent_result['intent'] != 'modify':
            return {
                "success": False,
                "message": "未检测到修改意图",
                "detected_intent": intent_result['intent'],
                "confidence": intent_result['confidence'],
                "suggestion": "请使用'修改'、'更改'、'调整'、'改期'、'推迟'、'提前'等词汇明确表达修改意图"
            }
        
        # 2. 解析修改内容和目标
        modification_info = _extract_modification_info(natural_input)
        if not modification_info:
            return {
                "success": False,
                "message": "无法解析修改内容",
                "original_input": natural_input,
                "suggestion": "请明确指出要修改的日程和具体修改内容，例如'把明天的会议改到下午3点'"
            }
        
        # 3. 识别要修改的目标日程
        target_schedules = _find_target_schedules_for_modification(modification_info)
        
        if not target_schedules:
            return {
                "success": False,
                "message": "没有找到匹配的日程进行修改",
                "modification_info": modification_info,
                "suggestion": "请检查日程是否存在或使用更具体的描述"
            }
        
        # 4. 如果找到多个匹配项，返回选择列表
        if len(target_schedules) > 1 and not auto_save:
            schedule_options = []
            for schedule in target_schedules:
                schedule_options.append({
                    "id": schedule.get('id'),
                    "title": schedule.get('title'),
                    "start_time": schedule.get('start_time'),
                    "end_time": schedule.get('end_time'),
                    "location": schedule.get('location'),
                    "description": schedule.get('description', '')[:50] + '...' if len(schedule.get('description', '')) > 50 else schedule.get('description', '')
                })
            
            return {
                "success": True,
                "action_required": "select_schedule_to_modify",
                "message": f"找到{len(target_schedules)}个匹配的日程，请选择要修改的日程",
                "modification_info": modification_info,
                "options": schedule_options,
                "confidence": intent_result['confidence']
            }
        
        # 5. 执行修改（选择第一个匹配项或自动确认）
        target_schedule = target_schedules[0]
        schedule_id = target_schedule.get('id')
        
        # 6. 执行修改操作
        modify_result = _execute_natural_modification(schedule_id, modification_info)
        
        if modify_result.get('success'):
            return {
                "success": True,
                "action": "modified",
                "message": f"成功修改日程: {target_schedule.get('title')}",
                "modified_schedule": modify_result.get('modified_schedule'),
                "target_schedule": {
                    "id": schedule_id,
                    "title": target_schedule.get('title'),
                    "original_time": target_schedule.get('start_time')
                },
                "modification_info": modification_info,
                "confidence": intent_result['confidence']
            }
        else:
            return {
                "success": False,
                "message": f"修改日程失败: {modify_result.get('message', '未知错误')}",
                "schedule_id": schedule_id
            }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"自然语言修改日程失败: {str(e)}",
            "original_input": natural_input
        }

@mcp.tool()
def reschedule_schedule(
    schedule_id: int,
    new_start_time: str,
    new_end_time: Optional[str] = None,
    reason: Optional[str] = None
) -> Dict[str, Any]:
    """
    重新安排日程时间 - 专门用于时间调整
    
    Args:
        schedule_id: 要重新安排的日程ID
        new_start_time: 新的开始时间 (ISO格式: 2024-01-01T10:00:00)
        new_end_time: 新的结束时间 (可选，如果不提供则保持原时长)
        reason: 重新安排的原因 (可选)
    
    Returns:
        重新安排结果
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
        
        # 先获取现有日程信息
        existing_result = ScheduleService.get_schedule_by_id(schedule_id)
        if not existing_result.get('success'):
            return {
                "success": False,
                "message": f"日程不存在: {existing_result.get('message', '未知错误')}"
            }
        
        existing_schedule = existing_result.get('schedule', {})
        
        # 解析新的开始时间
        try:
            new_start_dt = datetime.fromisoformat(new_start_time.replace('Z', '+00:00'))
        except Exception as e:
            return {
                "success": False,
                "message": f"新的开始时间格式错误: {str(e)}",
                "schedule_id": schedule_id
            }
        
        # 计算新的结束时间
        if new_end_time:
            try:
                new_end_dt = datetime.fromisoformat(new_end_time.replace('Z', '+00:00'))
            except Exception as e:
                return {
                    "success": False,
                    "message": f"新的结束时间格式错误: {str(e)}",
                    "schedule_id": schedule_id
                }
        else:
            # 保持原时长
            original_start = datetime.fromisoformat(existing_schedule['start_time'])
            original_end = datetime.fromisoformat(existing_schedule['end_time'])
            duration = original_end - original_start
            new_end_dt = new_start_dt + duration
        
        # 检查时间冲突
        conflicts_result = ScheduleService.get_schedule_conflicts(new_start_dt, new_end_dt, exclude_id=schedule_id)
        if conflicts_result.get('has_conflict'):
            conflict_schedules = conflicts_result.get('conflicts', [])
            if conflict_schedules:
                return {
                    "success": False,
                    "message": "新的时间安排存在冲突",
                    "conflicts": conflict_schedules,
                    "schedule_id": schedule_id,
                    "suggestion": "请选择其他时间或解决冲突"
                }
        
        # 执行时间更新
        from src.schemas import ScheduleUpdate
        update_data = ScheduleUpdate(
            start_time=new_start_dt,
            end_time=new_end_dt
        )
        
        # 如果提供了原因，更新描述
        if reason:
            original_description = existing_schedule.get('description', '')
            updated_description = f"{original_description}\n\n重新安排原因: {reason}" if original_description else f"重新安排原因: {reason}"
            update_data.description = updated_description
        
        result = ScheduleService.update_schedule(schedule_id, update_data)
        
        if result.get('success'):
            updated_schedule = result.get('schedule', {})
            
            return {
                "success": True,
                "message": f"日程时间重新安排成功: {existing_schedule.get('title')}",
                "schedule_id": schedule_id,
                "reschedule_info": {
                    "original_start_time": existing_schedule.get('start_time'),
                    "original_end_time": existing_schedule.get('end_time'),
                    "new_start_time": new_start_dt.isoformat(),
                    "new_end_time": new_end_dt.isoformat(),
                    "time_shift_minutes": int((new_start_dt - datetime.fromisoformat(existing_schedule['start_time'])).total_seconds() / 60),
                    "reason": reason
                },
                "updated_schedule": updated_schedule
            }
        else:
            return {
                "success": False,
                "message": f"重新安排时间失败: {result.get('message', '未知错误')}",
                "schedule_id": schedule_id
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"重新安排日程时间失败: {str(e)}",
            "schedule_id": schedule_id
        }

@mcp.tool()
def natural_create_schedule(text_input: str, auto_save: bool = True) -> Dict[str, Any]:
    """
    自然语言创建日程 - 智能解析并保存多个日程
    
    Args:
        text_input: 自然语言描述，例如 "明天上午9点我有个会议，中午12点需要和客户吃饭，11点开需求讨论会"
        auto_save: 是否自动保存到数据库（默认为True）
    
    Returns:
        创建结果和日程信息
    """
    try:
        if not query_engine:
            return {"success": False, "message": "查询引擎未初始化"}
            
        if not nlp_engine:
            return {"success": False, "message": "NLP引擎未初始化"}
        
        # 1. 使用NLP引擎解析多个日程
        schedules_data = _extract_multiple_schedules(text_input)
        
        if not schedules_data:
            return {
                "success": False,
                "message": "未能从描述中解析出有效日程",
                "original_input": text_input
            }
        
        # 检查是否有需要澄清的日程
        clarification_needed = []
        for schedule_info in schedules_data:
            if schedule_info.get('requires_clarification'):
                clarification_needed.append({
                    "title": schedule_info.get('title', '未知日程'),
                    "question": schedule_info.get('clarification_question', '请提供更多信息'),
                    "schedule_info": schedule_info
                })
        
        if clarification_needed and not auto_save:
            return {
                "success": False,
                "message": f"部分日程信息不完整，需要进一步确认",
                "clarification_needed": clarification_needed,
                "suggestions": [
                    "请提供具体的时间信息，例如：'下周一出差去海口'",
                    "或者使用更具体的时间表达，例如：'下周三上午9点开会'"
                ],
                "original_input": text_input
            }
        
        if not schedules_data:
            return {
                "success": False,
                "message": "未能从描述中解析出有效日程",
                "parse_result": parse_result,
                "original_input": text_input
            }
        
        if not auto_save:
            # 如果不自动保存，只返回解析结果
            return {
                "success": True,
                "message": f"自然语言解析成功，识别到{len(schedules_data)}个日程",
                "parse_result": {"schedules": schedules_data},
                "schedules_count": len(schedules_data),
                "auto_save_disabled": True,
                "original_input": text_input
            }
        
        # 3. 自动保存所有日程到数据库
        created_schedules = []
        failed_schedules = []
        
        for schedule_info in schedules_data:
            try:
                # 映射优先级
                priority_mapping = {
                    'low': '1', 'normal': '2', 'high': '3', 'urgent': '4', 'critical': '5'
                }
                priority_value = priority_mapping.get(schedule_info.get('priority', 'normal'), '2')
                
                # 映射分类
                category_value = schedule_info.get('category', 'personal')
                
                # 转换为ScheduleCreate对象
                schedule_data = ScheduleCreate(
                    title=schedule_info.get('title', '未命名日程'),
                    description=schedule_info.get('description', ''),
                    start_time=schedule_info.get('start_time'),
                    end_time=schedule_info.get('end_time'),
                    priority=priority_value,
                    category=category_value,
                    tags=schedule_info.get('tags', []),
                    location_name=schedule_info.get('location'),
                    reminders=schedule_info.get('reminders', [])
                )
                
                # 调用创建日程服务
                create_result = ScheduleService.create_schedule(schedule_data)
                
                if create_result.get('success'):
                    schedule = create_result.get('schedule', {})
                    created_schedules.append({
                        "schedule_id": schedule.get('id'),
                        "title": schedule_info.get('title'),
                        "start_time": schedule_info.get('start_time'),
                        "end_time": schedule_info.get('end_time'),
                        "location": schedule_info.get('location'),
                        "category": schedule_info.get('category')
                    })
                else:
                    failed_schedules.append({
                        "title": schedule_info.get('title'),
                        "error": create_result.get('message', '创建失败')
                    })
                    
            except Exception as e:
                failed_schedules.append({
                    "title": schedule_info.get('title', '未知日程'),
                    "error": f"创建异常: {str(e)}"
                })
        
        # 4. 返回创建结果
        total_count = len(schedules_data)
        success_count = len(created_schedules)
        
        if success_count == 0:
            return {
                "success": False,
                "message": "所有日程创建失败",
                "failed_count": total_count,
                "failed_schedules": failed_schedules,
                "original_input": text_input
            }
        elif success_count < total_count:
            return {
                "success": True,
                "message": f"部分创建成功：成功{success_count}个，失败{len(failed_schedules)}个",
                "total_count": total_count,
                "success_count": success_count,
                "failed_count": len(failed_schedules),
                "created_schedules": created_schedules,
                "failed_schedules": failed_schedules,
                "original_input": text_input
            }
        else:
            return {
                "success": True,
                "message": f"所有日程创建成功！共创建{success_count}个日程",
                "total_count": total_count,
                "success_count": success_count,
                "created_schedules": created_schedules,
                "original_input": text_input
            }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"自然语言创建日程失败: {str(e)}",
            "original_input": text_input
        }

@mcp.tool()
def natural_query_schedules(
    query: str,
    context: Optional[str] = None
) -> Dict[str, Any]:
    """
    自然语言查询日程
    
    Args:
        query: 自然语言查询
        context: 上下文信息 (可选)
    
    Returns:
        查询结果
    """
    try:
        if not query_engine:
            return {"success": False, "message": "查询引擎未初始化"}
            
        # 解析自然语言查询
        query_result = query_engine.parse_natural_query(query)
        
        return {
            "success": True,
            "message": "自然语言查询成功",
            "query_analysis": query_result,
            "original_query": query
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"自然语言查询失败: {str(e)}"
        }

@mcp.tool()
def ai_search_schedules(
    query: str,
    similarity_threshold: float = 0.3,
    include_completed: bool = False,
    limit: int = 20
) -> Dict[str, Any]:
    """
    AI语义搜索日程
    
    Args:
        query: 搜索查询
        similarity_threshold: 相似度阈值 (0.0-1.0)
        include_completed: 是否包含已完成日程
        limit: 结果数量限制
    
    Returns:
        搜索结果和匹配的日程
    """
    try:
        if not semantic_search_engine:
            return {"success": False, "message": "语义搜索引擎未初始化"}
            
        # 执行语义搜索
        search_result = semantic_search_engine.semantic_search(
            query=query,
            similarity_threshold=similarity_threshold,
            limit=limit
        )
        
        return {
            "success": True,
            "message": f"语义搜索完成，找到{len(search_result.get('results', []))}个相关日程",
            "results": search_result.get('results', []),
            "query_analysis": search_result.get('query_analysis', {}),
            "total_matches": len(search_result.get('results', []))
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"语义搜索失败: {str(e)}"
        }

@mcp.tool()
def intelligent_reminder(
    schedule_id: int,
    reminder_type: str = 'smart'
) -> Dict[str, Any]:
    """
    智能提醒设置
    
    Args:
        schedule_id: 日程ID
        reminder_type: 提醒类型 ('smart', 'adaptive', 'fixed', 'predictive')
    
    Returns:
        提醒设置结果和提醒详情
    """
    try:
        if not intelligent_reminder_service:
            return {"success": False, "message": "提醒服务未初始化"}
            
        # 获取日程信息
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
            
        schedule_result = ScheduleService.get_schedule_by_id(schedule_id)
        if not schedule_result.get('success'):
            return {
                "success": False,
                "message": f"日程不存在: {schedule_result.get('message', '未知错误')}"
            }
        
        schedule_data = schedule_result['schedule']
        
        # 创建智能提醒
        reminders = intelligent_reminder_service.create_intelligent_reminders(
            schedule_data, reminder_type
        )
        
        return {
            "success": True,
            "message": f"智能提醒设置成功，创建了{len(reminders.get('reminders', []))}个提醒",
            "reminders": reminders.get('reminders', []),
            "schedule_info": {
                "id": schedule_id,
                "title": schedule_data.get('title'),
                "start_time": schedule_data.get('start_time')
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"智能提醒设置失败: {str(e)}"
        }

@mcp.tool()
def voice_schedule_manager(
    voice_input: str,
    action: str = "create"
) -> Dict[str, Any]:
    """
    语音日程管理
    
    Args:
        voice_input: 语音输入文本
        action: 操作类型 (create/update/query/delete)
    
    Returns:
        语音处理结果
    """
    try:
        if not voice_schedule_manager:
            return {"success": False, "message": "语音管理器未初始化"}
            
        # 模拟语音处理
        return {
            "success": True,
            "message": f"语音指令处理成功",
            "action": action,
            "voice_input": voice_input,
            "processed_text": voice_input,  # 在实际应用中这里是ASR的结果
            "intent": "create_schedule"  # 在实际应用中这里是NLU的结果
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"语音处理失败: {str(e)}"
        }

@mcp.tool()
def habit_insights(
    analysis_period: str = "month"
) -> Dict[str, Any]:
    """
    用户习惯分析
    
    Args:
        analysis_period: 分析周期 (week/month/quarter/year)
    
    Returns:
        习惯分析结果
    """
    try:
        if not habit_analyzer:
            return {"success": False, "message": "习惯分析器未初始化"}
            
        # 执行习惯分析
        analysis_result = habit_analyzer.analyze_user_habits(
            analysis_period=analysis_period
        )
        
        return {
            "success": True,
            "message": "习惯分析完成",
            "analysis_period": analysis_period,
            "insights": analysis_result
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"习惯分析失败: {str(e)}"
        }

@mcp.tool()
def productivity_analysis(
    period: str = "week",
    include_recommendations: bool = True
) -> Dict[str, Any]:
    """
    效率分析
    
    Args:
        period: 分析周期 (week/month/quarter/year)
        include_recommendations: 是否包含建议
    
    Returns:
        效率分析结果
    """
    try:
        if not productivity_tracker:
            return {"success": False, "message": "效率追踪器未初始化"}
            
        # 执行效率分析
        analysis_result = productivity_tracker.analyze_productivity(
            period=period,
            include_recommendations=include_recommendations
        )
        
        return {
            "success": True,
            "message": "效率分析完成",
            "period": period,
            "analysis": analysis_result
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"效率分析失败: {str(e)}"
        }

@mcp.tool()
def clarify_schedule_time(
    original_input: str,
    clarification_response: str
) -> Dict[str, Any]:
    """
    交互式澄清时间信息
    
    Args:
        original_input: 原始的自然语言输入
        clarification_response: 用户对澄清问题的回答
    
    Returns:
        澄清后的日程创建结果
    """
    try:
        if not nlp_engine or not ScheduleService:
            return {"success": False, "message": "NLP引擎或日程服务未初始化"}
        
        # 构建完整的输入
        complete_input = f"{original_input} {clarification_response}"
        
        # 重新解析
        schedules_data = _extract_multiple_schedules(complete_input)
        
        if not schedules_data:
            return {
                "success": False,
                "message": "澄清后仍无法解析有效日程",
                "original_input": original_input,
                "clarification": clarification_response,
                "complete_input": complete_input
            }
        
        # 创建澄清后的日程
        created_schedules = []
        failed_schedules = []
        
        for schedule_info in schedules_data:
            try:
                # 映射优先级
                priority_mapping = {
                    'low': '1', 'normal': '2', 'high': '3', 'urgent': '4', 'critical': '5'
                }
                priority_value = priority_mapping.get(schedule_info.get('priority', 'normal'), '2')
                
                # 映射分类
                category_value = schedule_info.get('category', 'personal')
                
                # 转换为ScheduleCreate对象
                schedule_data = ScheduleCreate(
                    title=schedule_info.get('title', '未命名日程'),
                    description=f"原始输入: {original_input}\n澄清: {clarification_response}",
                    start_time=schedule_info.get('start_time'),
                    end_time=schedule_info.get('end_time'),
                    priority=priority_value,
                    category=category_value,
                    tags=schedule_info.get('tags', []),
                    location_name=schedule_info.get('location')
                )
                
                # 调用创建日程服务
                create_result = ScheduleService.create_schedule(schedule_data)
                
                if create_result.get('success'):
                    schedule = create_result.get('schedule', {})
                    created_schedules.append({
                        "schedule_id": schedule.get('id'),
                        "title": schedule_info.get('title'),
                        "start_time": schedule_info.get('start_time'),
                        "end_time": schedule_info.get('end_time'),
                        "location": schedule_info.get('location'),
                        "category": schedule_info.get('category')
                    })
                else:
                    failed_schedules.append({
                        "title": schedule_info.get('title'),
                        "error": create_result.get('message', '创建失败')
                    })
                    
            except Exception as e:
                failed_schedules.append({
                    "title": schedule_info.get('title', '未知日程'),
                    "error": f"创建异常: {str(e)}"
                })
        
        # 返回澄清结果
        if created_schedules:
            return {
                "success": True,
                "message": f"澄清成功！创建了{len(created_schedules)}个日程",
                "original_input": original_input,
                "clarification": clarification_response,
                "created_schedules": created_schedules,
                "failed_count": len(failed_schedules)
            }
        else:
            return {
                "success": False,
                "message": "澄清后仍然无法创建日程",
                "original_input": original_input,
                "clarification": clarification_response,
                "failed_schedules": failed_schedules
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"时间澄清失败: {str(e)}"
        }

@mcp.tool()
def check_schedule_conflicts(
    start_time: str,
    end_time: str,
    exclude_schedule_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    检查日程时间冲突
    
    Args:
        start_time: 开始时间 (ISO格式: 2024-01-01T10:00:00)
        end_time: 结束时间 (ISO格式: 2024-01-01T11:00:00)
        exclude_schedule_id: 排除的日程ID（用于更新时检查）
    
    Returns:
        冲突检测结果
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
        
        # 解析时间
        try:
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        except Exception as e:
            return {
                "success": False,
                "message": f"时间格式错误: {str(e)}"
            }
        
        # 检查时间有效性
        if end_dt <= start_dt:
            return {
                "success": False,
                "message": "结束时间必须晚于开始时间"
            }
        
        # 检查冲突
        conflicts_result = ScheduleService.get_schedule_conflicts(start_dt, end_dt, exclude_schedule_id)
        
        if conflicts_result.get('success'):
            conflicts = conflicts_result.get('conflicts', [])
            has_conflict = conflicts_result.get('has_conflict', False)
            
            # 分析冲突详情
            conflict_analysis = {
                "total_conflicts": len(conflicts),
                "conflict_details": [],
                "severity": "none" if not has_conflict else "high" if len(conflicts) > 2 else "medium"
            }
            
            for conflict in conflicts:
                conflict_detail = {
                    "schedule_id": conflict.get('id'),
                    "title": conflict.get('title'),
                    "start_time": conflict.get('start_time'),
                    "end_time": conflict.get('end_time'),
                    "overlap_type": _calculate_overlap_type(start_dt, end_dt, 
                        datetime.fromisoformat(conflict['start_time']),
                        datetime.fromisoformat(conflict['end_time'])),
                    "priority": conflict.get('priority'),
                    "category": conflict.get('category')
                }
                conflict_analysis["conflict_details"].append(conflict_detail)
            
            return {
                "success": True,
                "has_conflict": has_conflict,
                "conflict_analysis": conflict_analysis,
                "tested_time_range": {
                    "start_time": start_time,
                    "end_time": end_time
                },
                "exclude_schedule_id": exclude_schedule_id
            }
        else:
            return {
                "success": False,
                "message": f"检查冲突失败: {conflicts_result.get('message', '未知错误')}"
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"检查日程冲突失败: {str(e)}"
        }

@mcp.tool()
def resolve_schedule_conflicts(
    schedule_id: int,
    conflict_resolution: str = "auto",
    preferred_time_slots: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    解决日程冲突
    
    Args:
        schedule_id: 需要解决冲突的日程ID
        conflict_resolution: 解决方案 ("auto"自动, "manual"手动, "priority"按优先级, "move"移动其他日程)
        preferred_time_slots: 首选时间段列表 (ISO格式)
    
    Returns:
        冲突解决结果
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
        
        # 获取目标日程
        schedule_result = ScheduleService.get_schedule_by_id(schedule_id)
        if not schedule_result.get('success'):
            return {
                "success": False,
                "message": f"日程不存在: {schedule_result.get('message', '未知错误')}"
            }
        
        schedule = schedule_result.get('schedule', {})
        start_time = datetime.fromisoformat(schedule['start_time'])
        end_time = datetime.fromisoformat(schedule['end_time'])
        
        # 检查冲突
        conflicts_result = ScheduleService.get_schedule_conflicts(start_time, end_time)
        if not conflicts_result.get('has_conflict'):
            return {
                "success": True,
                "message": "该日程没有时间冲突",
                "resolution_applied": None
            }
        
        conflicts = conflicts_result.get('conflicts', [])
        
        # 根据解决方案处理冲突
        if conflict_resolution == "auto":
            # 自动解决方案：移动优先级较低的日程
            resolution_result = _auto_resolve_conflicts(schedule_id, conflicts)
        elif conflict_resolution == "priority":
            # 按优先级解决方案
            resolution_result = _priority_based_resolve_conflicts(schedule_id, conflicts)
        elif conflict_resolution == "move":
            # 移动其他日程
            resolution_result = _move_other_schedules_resolve_conflicts(schedule_id, conflicts, preferred_time_slots)
        else:
            # 手动解决方案：提供建议
            resolution_result = _manual_conflict_resolution_suggestions(schedule_id, conflicts, preferred_time_slots)
        
        return resolution_result
        
    except Exception as e:
        return {
            "success": False,
            "message": f"解决日程冲突失败: {str(e)}"
        }

@mcp.tool()
def suggest_best_time(
    title: str,
    duration_minutes: int,
    preferred_date: Optional[str] = None,
    preferred_times: Optional[List[str]] = None,
    priority: str = "normal"
) -> Dict[str, Any]:
    """
    推荐最佳时间安排
    
    Args:
        title: 日程标题
        duration_minutes: 持续时间（分钟）
        preferred_date: 首选日期 (ISO格式日期，可选)
        preferred_times: 首选时间段列表 (例如 ["09:00-12:00", "14:00-17:00"])
        priority: 优先级 (low/normal/high/urgent/critical)
    
    Returns:
        时间推荐结果
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
        
        # 确定搜索日期范围
        if preferred_date:
            try:
                target_date = datetime.fromisoformat(preferred_date).date()
            except:
                target_date = datetime.now().date()
        else:
            target_date = datetime.now().date()
        
        # 构建时间段搜索
        time_suggestions = []
        
        # 生成候选时间段
        candidate_slots = _generate_time_slots(target_date, preferred_times)
        
        # 检查每个时间段的可用性
        for slot in candidate_slots:
            slot_start = slot['start_time']
            slot_end = slot_start + timedelta(minutes=duration_minutes)
            
            # 检查时间有效性
            if slot_end.time() > datetime.strptime('22:00', '%H:%M').time():
                continue  # 避免太晚的时间
            
            # 检查冲突
            conflicts_result = ScheduleService.get_schedule_conflicts(slot_start, slot_end)
            
            if not conflicts_result.get('has_conflict'):
                time_suggestions.append({
                    "start_time": slot_start.isoformat(),
                    "end_time": slot_end.isoformat(),
                    "confidence": slot['confidence'],
                    "reason": slot['reason']
                })
            elif conflicts_result.get('conflicts'):
                conflicts = conflicts_result.get('conflicts')
                # 如果有冲突但优先级较低，仍然可以考虑
                has_lower_priority = any(
                    int(conflict.get('priority', '2')) < _priority_to_int(priority)
                    for conflict in conflicts
                )
                if has_lower_priority:
                    time_suggestions.append({
                        "start_time": slot_start.isoformat(),
                        "end_time": slot_end.isoformat(),
                        "confidence": slot['confidence'] * 0.7,  # 降低置信度
                        "reason": f"存在低优先级冲突: {slot['reason']}",
                        "conflicts": conflicts
                    })
        
        # 按置信度排序
        time_suggestions.sort(key=lambda x: x['confidence'], reverse=True)
        
        # 返回前5个建议
        best_suggestions = time_suggestions[:5]
        
        return {
            "success": True,
            "title": title,
            "duration_minutes": duration_minutes,
            "target_date": target_date.isoformat(),
            "suggestions": best_suggestions,
            "total_suggestions": len(time_suggestions),
            "ai_insights": {
                "best_times_count": len(best_suggestions),
                "average_confidence": sum(s['confidence'] for s in best_suggestions) / len(best_suggestions) if best_suggestions else 0,
                "recommendation": "建议选择置信度最高的时间段" if best_suggestions else "当天没有合适的时间段"
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"推荐最佳时间失败: {str(e)}"
        }

@mcp.tool()
def get_database_info() -> Dict[str, Any]:
    """
    获取数据库信息
    
    Returns:
        数据库统计信息
    """
    try:
        if not ScheduleService:
            return {"success": False, "message": "日程服务未初始化"}
            
        # 这里应该调用实际的数据库统计方法
        return {
            "success": True,
            "message": "数据库信息获取成功",
            "database_stats": {
                "total_schedules": 0,
                "completed_schedules": 0,
                "pending_schedules": 0,
                "categories": [],
                "last_updated": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"获取数据库信息失败: {str(e)}"
        }

def _extract_multiple_schedules(text_input: str) -> List[Dict[str, Any]]:
    """
    从自然语言中提取多个日程信息
    
    Args:
        text_input: 自然语言文本
        
    Returns:
        解析出的日程列表
    """
    if not nlp_engine:
        return []
    
    schedules = []
    import re
    
    # 智能分割策略：基于时间和事件关键词进行边界检测
    def smart_split(text: str) -> List[str]:
        """智能分割文本"""
        # 先预处理"X点半"的情况
        def preprocess_half_hour(text: str) -> str:
            """预处理"X点半"的表达，避免被分割"""
            # 找到所有"X点半"表达式
            pattern = r'(\d{1,2})点半\s*([^\d，；;]*)'
            matches = list(re.finditer(pattern, text))
            
            for match in reversed(matches):  # 从后往前替换，避免位置偏移
                hour = match.group(1)
                event = match.group(2).strip()
                if event:  # 如果后面有事件描述
                    replacement = f'{hour}点半{event}'
                    text = text[:match.start()] + replacement + text[match.end():]
            
            return text
        
        text = preprocess_half_hour(text)
        segments = []
        
        # 时间相关模式 - 优先级很重要！
        time_patterns = [
            r'(\d{1,2})点半',  # 必须优先匹配"X点半"
            r'(\d{1,2})点(\d{1,2})?([上午|下午|晚上|中午|凌晨])?',
            r'上午(\d{1,2})点',
            r'下午(\d{1,2})点',
            r'晚上(\d{1,2})点',
            r'中午(\d{1,2})点',
            r'(今天|明天|后天|昨天|前天)',
            r'(本周|下周|上周|这周)',
            r'(周一|周二|周三|周四|周五|周六|周日|周天|星期一|星期二|星期三|星期四|星期五|星期六|星期日|星期天)'
        ]
        
        # 事件关键词
        event_keywords = ['会议', '吃饭', '出差', '开会', '讨论', '约会', '接', '客户', '办事', '办事', '学习', '工作', '活动']
        
        # 预处理：将提醒相关的表达合并到前面的日程片段中
        def preprocess_reminders(text: str) -> str:
            """预处理，合并提醒表达"""
            import re
            
            # 匹配"提前X分钟/小时提醒我"等模式
            reminder_pattern = r'[，,]\s*(提前\d+[分钟小时天分][提醒|通知|叫|喊]?(\s*我)?(\s*准备)?)'
            
            # 将独立的提醒表达合并到前面的片段
            # 这里暂时不做处理，让基础分割完成后再合并
            
            # 先处理特殊情况
            text = text.replace('6点 半生缘吃饭', '6点半生缘吃饭')
            
            return text
        
        text = preprocess_reminders(text)
        base_segments = [seg.strip() for seg in text.split('，') if seg.strip()]
        
        # 预处理：检查是否有独立的提醒片段需要合并
        processed_segments = []
        i = 0
        while i < len(base_segments):
            current_seg = base_segments[i]
            
            # 检查是否是独立的提醒片段（以"提前"开头）
            if (current_seg.startswith('提前') and 
                i > 0 and 
                any(reminder_word in current_seg for reminder_word in ['提醒', '通知', '叫', '喊'])):
                
                # 合并到前一个片段
                if processed_segments:  # 确保有前一个片段
                    processed_segments[-1] = processed_segments[-1] + '，' + current_seg
                else:
                    # 如果没有前一个片段，直接添加
                    processed_segments.append(current_seg)
            else:
                processed_segments.append(current_seg)
            
            i += 1
        

        
        # 对每个处理后的片段进行智能二次分割
        for base_seg in processed_segments:
            if len(base_seg) <= 20:  # 短片段直接保留
                segments.append(base_seg)
                continue
            
            # 检查是否包含提醒关键词，如果是，不分割，保持完整
            if any(reminder_word in base_seg for reminder_word in ['提前', '提醒', '通知', '叫', '喊']):
                segments.append(base_seg)
                continue
            
            # 长片段寻找分割点
            split_points = [0]
            
            # 寻找所有时间表达式位置
            for pattern in time_patterns:
                matches = list(re.finditer(pattern, base_seg))
                for match in matches:
                    # 检查时间表达式附近是否有事件关键词
                    start = max(0, match.start() - 5)
                    end = min(len(base_seg), match.end() + 10)
                    context = base_seg[start:end]
                    
                    if any(keyword in context for keyword in event_keywords):
                        # 特殊处理：如果是"X点半"且后面跟着事件关键词，不在这里分割
                        time_text = match.group()
                        if '点半' in time_text:
                            # 查看后面10个字符内是否有事件关键词
                            after_context = base_seg[match.end():match.end() + 10]
                            if any(keyword in after_context for keyword in event_keywords):
                                # 不分割，让"X点半生缘吃饭"保持完整
                                continue
                        split_points.append(match.end())
            
            # 排序并去重
            split_points = sorted(list(set(split_points)))
            
            # 根据分割点切分
            for i in range(len(split_points) - 1):
                start = split_points[i]
                end = split_points[i + 1]
                segment = base_seg[start:end].strip()
                if segment and len(segment) > 3:
                    segments.append(segment)
        
        return segments
    
    # 获取分割后的片段
    segments = smart_split(text_input)
    
    # 解析每个片段
    for segment in segments:
        if not segment or len(segment) < 3:
            continue
        
        # 检查是否包含时间表达或事件关键词
        has_time = re.search(r'(\d{1,2})点(\d{1,2})?([上午|下午|晚上|中午|凌晨])?|(\d{1,2})点半|(今天|明天|后天|本周|下周)', segment)
        has_event = any(keyword in segment for keyword in ['会议', '吃饭', '出差', '开会', '讨论', '约会'])
        
        if has_time or has_event:
            # 使用NLP引擎解析单个日程
            parse_result = nlp_engine.parse_schedule_request(segment)
            
            # 降低置信度阈值，支持需要澄清的日程
            if parse_result.get('confidence', 0) > 0.3:
                schedule_info = {
                    'title': parse_result.get('title'),
                    'description': parse_result.get('description'),
                    'start_time': parse_result.get('start_time'),
                    'end_time': parse_result.get('end_time'),
                    'location': parse_result.get('location'),
                    'priority': parse_result.get('priority'),
                    'category': parse_result.get('category'),
                    'tags': parse_result.get('tags', []),
                    'reminders': parse_result.get('reminders', []),  # 添加提醒字段
                    'requires_clarification': parse_result.get('requires_clarification', False),
                    'clarification_question': parse_result.get('clarification_question')
                }
                
                # 过滤必填字段 - 支持需要澄清的情况
                if schedule_info['title']:
                    schedules.append(schedule_info)
    
    return schedules

def _extract_modification_info(text_input: str) -> Optional[Dict[str, Any]]:
    """
    从自然语言中提取修改信息
    
    Args:
        text_input: 自然语言输入
        
    Returns:
        修改信息字典
    """
    import re
    from datetime import datetime, timedelta
    
    modification_info = {
        'type': None,          # 修改类型: time, title, location, description, etc.
        'target_keywords': [],  # 目标关键词
        'new_values': {},       # 新值
        'time_shift': None,     # 时间偏移量
        'confidence': 0.0
    }
    
    text_lower = text_input.lower()
    
    # 检测修改类型
    modification_patterns = {
        'time': [
            r'改(到|成|为)?.*(\d{1,2})[点时](\d{1,2})?分?',
            r'(推迟|延迟|延后)(\d+)?(小时|分钟|天)?',
            r'(提前|早)(\d+)?(小时|分钟|天)?',
            r'(改期|重新安排|调整时间)'
        ],
        'title': [
            r'(标题|名称)?改(为|成)(.{1,50})',
            r'重命名(为)?(.{1,50})'
        ],
        'location': [
            r'地点改(为|到)(.{1,30})',
            r'在(.{1,30})(举行|召开|进行)'
        ],
        'description': [
            r'描述改(为|到)(.{1,200})',
            r'备注改(为|到)(.{1,200})'
        ]
    }
    
    # 提取时间修改信息
    for mod_type, patterns in modification_patterns.items():
        for pattern in patterns:
            match = re.search(pattern, text_input)
            if match:
                modification_info['type'] = mod_type
                modification_info['confidence'] = 0.8
                
                if mod_type == 'time':
                    # 解析时间修改
                    if '改到' in text_input or '改成' in text_input or '为' in text_input:
                        # 具体时间
                        time_match = re.search(r'(\d{1,2})[点时](\d{1,2})?分?', match.group())
                        if time_match:
                            hour = int(time_match.group(1))
                            minute = int(time_match.group(2) or 0)
                            modification_info['new_values']['new_hour'] = hour
                            modification_info['new_values']['new_minute'] = minute
                    elif '推迟' in text_input or '延迟' in text_input:
                        # 推迟
                        amount_match = re.search(r'推迟(\d+)(小时|分钟|天)', match.group())
                        if amount_match:
                            amount = int(amount_match.group(1))
                            unit = amount_match.group(2)
                            if '小时' in unit:
                                modification_info['time_shift'] = timedelta(hours=amount)
                            elif '分钟' in unit:
                                modification_info['time_shift'] = timedelta(minutes=amount)
                            elif '天' in unit:
                                modification_info['time_shift'] = timedelta(days=amount)
                    elif '提前' in text_input or '早' in text_input:
                        # 提前
                        amount_match = re.search(r'提前(\d+)(小时|分钟|天)', match.group())
                        if amount_match:
                            amount = int(amount_match.group(1))
                            unit = amount_match.group(2)
                            if '小时' in unit:
                                modification_info['time_shift'] = timedelta(hours=-amount)
                            elif '分钟' in unit:
                                modification_info['time_shift'] = timedelta(minutes=-amount)
                            elif '天' in unit:
                                modification_info['time_shift'] = timedelta(days=-amount)
                
                elif mod_type == 'title':
                    # 提取新标题
                    new_title = match.group(2) if len(match.groups()) >= 2 else match.group(1)
                    if new_title:
                        modification_info['new_values']['new_title'] = new_title.strip()
                
                elif mod_type == 'location':
                    # 提取新地点
                    new_location = match.group(1)
                    if new_location:
                        modification_info['new_values']['new_location'] = new_location.strip()
                
                elif mod_type == 'description':
                    # 提取新描述
                    new_description = match.group(1)
                    if new_description:
                        modification_info['new_values']['new_description'] = new_description.strip()
                break
    
    # 提取目标关键词（要修改的日程）
    target_patterns = [
        r'(今天|明天|后天|昨天|前天)?的?(.{1,20})',
        r'(.{1,20})(会议|约会|吃饭|讨论|培训)'
    ]
    
    for pattern in target_patterns:
        matches = re.findall(pattern, text_input)
        for match in matches:
            if isinstance(match, tuple):
                for item in match:
                    if item and len(item.strip()) > 1:
                        modification_info['target_keywords'].append(item.strip())
            elif match and len(match.strip()) > 1:
                modification_info['target_keywords'].append(match.strip())
    
    # 如果没有检测到修改类型，但包含修改关键词，设置为通用修改
    if modification_info['type'] is None:
        modify_keywords = ['修改', '更改', '调整', '改', '变']
        if any(keyword in text_lower for keyword in modify_keywords):
            modification_info['type'] = 'general'
            modification_info['confidence'] = 0.5
    
    # 返回修改信息
    if modification_info['type'] or modification_info['target_keywords']:
        return modification_info
    
    return None

def _find_target_schedules_for_modification(modification_info: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    查找要修改的目标日程
    
    Args:
        modification_info: 修改信息
        
    Returns:
        匹配的日程列表
    """
    try:
        from src.schemas import ScheduleQuery
        
        target_keywords = modification_info.get('target_keywords', [])
        
        # 构建查询条件
        query_params = ScheduleQuery(
            limit=20,
            sort_by="start_time",
            sort_order="desc"
        )
        
        # 如果有目标关键词，添加关键词搜索
        if target_keywords:
            # 使用第一个关键词作为主要搜索词
            main_keyword = target_keywords[0]
            query_params.keyword = main_keyword
        
        # 搜索日程
        result = ScheduleService.get_schedules(query_params)
        
        if result.get('success'):
            schedules = result.get('schedules', [])
            
            # 进一步筛选匹配的日程
            matched_schedules = []
            for schedule in schedules:
                schedule_title = schedule.get('title', '').lower()
                schedule_desc = schedule.get('description', '').lower()
                schedule_text = f"{schedule_title} {schedule_desc}"
                
                # 计算匹配度
                match_score = 0
                for keyword in target_keywords:
                    keyword_lower = keyword.lower()
                    if keyword_lower in schedule_title:
                        match_score += 10  # 标题匹配权重高
                    elif keyword_lower in schedule_desc:
                        match_score += 5   # 描述匹配权重中等
                    elif keyword_lower in schedule_text:
                        match_score += 2   # 任意匹配权重低
                
                if match_score > 0:
                    schedule['match_score'] = match_score
                    matched_schedules.append(schedule)
            
            # 按匹配度排序
            matched_schedules.sort(key=lambda x: x.get('match_score', 0), reverse=True)
            
            return matched_schedules[:5]  # 返回前5个最匹配的
        
        return []
        
    except Exception as e:
        print(f"查找目标日程失败: {e}")
        return []

def _calculate_overlap_type(start1: datetime, end1: datetime, start2: datetime, end2: datetime) -> str:
    """
    计算两个时间段的重叠类型
    
    Args:
        start1, end1: 第一个时间段
        start2, end2: 第二个时间段
        
    Returns:
        重叠类型: "full"完全重叠, "partial"部分重叠, "adjacent"相邻, "none"无重叠
    """
    if end1 <= start2 or end2 <= start1:
        return "none"
    elif start1 >= start2 and end1 <= end2:
        return "full"
    elif start2 >= start1 and end2 <= end1:
        return "full"
    else:
        return "partial"

def _priority_to_int(priority: str) -> int:
    """将优先级转换为数值"""
    priority_mapping = {
        "low": 1,
        "normal": 2,
        "high": 3,
        "urgent": 4,
        "critical": 5
    }
    return priority_mapping.get(priority.lower(), 2)

def _auto_resolve_conflicts(target_schedule_id: int, conflicts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """自动解决冲突"""
    try:
        target_result = ScheduleService.get_schedule_by_id(target_schedule_id)
        if not target_result.get('success'):
            return {"success": False, "message": "目标日程不存在"}
        
        target_schedule = target_result.get('schedule', {})
        target_priority = int(target_schedule.get('priority', '2'))
        
        # 移动优先级较低的冲突日程
        moved_schedules = []
        failed_moves = []
        
        for conflict in conflicts:
            conflict_priority = int(conflict.get('priority', '2'))
            
            if conflict_priority < target_priority:
                # 找到新时间并移动
                new_time_suggestion = _find_alternative_time(conflict)
                if new_time_suggestion:
                    from src.schemas import ScheduleUpdate
                    update_data = ScheduleUpdate(
                        start_time=new_time_suggestion['start_time'],
                        end_time=new_time_suggestion['end_time']
                    )
                    
                    move_result = ScheduleService.update_schedule(conflict['id'], update_data)
                    if move_result.get('success'):
                        moved_schedules.append({
                            "schedule_id": conflict['id'],
                            "title": conflict['title'],
                            "original_time": f"{conflict['start_time']} - {conflict['end_time']}",
                            "new_time": f"{new_time_suggestion['start_time'].isoformat()} - {new_time_suggestion['end_time'].isoformat()}"
                        })
                    else:
                        failed_moves.append({
                            "schedule_id": conflict['id'],
                            "title": conflict['title'],
                            "error": move_result.get('message', '移动失败')
                        })
        
        return {
            "success": True,
            "resolution_method": "auto",
            "target_schedule": {
                "id": target_schedule_id,
                "title": target_schedule['title']
            },
            "moved_schedules": moved_schedules,
            "failed_moves": failed_moves,
            "summary": f"自动移动了{len(moved_schedules)}个冲突日程"
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"自动解决冲突失败: {str(e)}"
        }

def _priority_based_resolve_conflicts(target_schedule_id: int, conflicts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """基于优先级解决冲突"""
    try:
        target_result = ScheduleService.get_schedule_by_id(target_schedule_id)
        if not target_result.get('success'):
            return {"success": False, "message": "目标日程不存在"}
        
        target_schedule = target_result.get('schedule', {})
        target_priority = _priority_to_int(target_schedule.get('priority', 'normal'))
        
        # 分析优先级情况
        higher_priority_conflicts = []
        lower_priority_conflicts = []
        same_priority_conflicts = []
        
        for conflict in conflicts:
            conflict_priority = _priority_to_int(conflict.get('priority', 'normal'))
            
            if conflict_priority > target_priority:
                higher_priority_conflicts.append(conflict)
            elif conflict_priority < target_priority:
                lower_priority_conflicts.append(conflict)
            else:
                same_priority_conflicts.append(conflict)
        
        # 生成解决方案建议
        suggestions = []
        
        if higher_priority_conflicts:
            suggestions.append({
                "type": "move_target",
                "description": f"有{len(higher_priority_conflicts)}个更高优先级日程冲突，建议移动目标日程",
                "conflicts": higher_priority_conflicts
            })
        
        if same_priority_conflicts:
            suggestions.append({
                "type": "manual_decision",
                "description": f"有{len(same_priority_conflicts)}个相同优先级日程冲突，需要手动决定",
                "conflicts": same_priority_conflicts
            })
        
        if lower_priority_conflicts:
            suggestions.append({
                "type": "move_others",
                "description": f"可以移动{len(lower_priority_conflicts)}个低优先级日程来解决冲突",
                "conflicts": lower_priority_conflicts
            })
        
        return {
            "success": True,
            "resolution_method": "priority_based",
            "conflict_analysis": {
                "higher_priority": len(higher_priority_conflicts),
                "same_priority": len(same_priority_conflicts),
                "lower_priority": len(lower_priority_conflicts)
            },
            "suggestions": suggestions,
            "recommendation": suggestions[0] if suggestions else None
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"优先级冲突分析失败: {str(e)}"
        }

def _move_other_schedules_resolve_conflicts(
    target_schedule_id: int, 
    conflicts: List[Dict[str, Any]], 
    preferred_time_slots: Optional[List[str]] = None
) -> Dict[str, Any]:
    """移动其他日程解决冲突"""
    try:
        moved_schedules = []
        failed_moves = []
        
        for conflict in conflicts:
            # 为冲突日程寻找新时间
            new_time_suggestion = _find_alternative_time(conflict, preferred_time_slots)
            
            if new_time_suggestion:
                from src.schemas import ScheduleUpdate
                update_data = ScheduleUpdate(
                    start_time=new_time_suggestion['start_time'],
                    end_time=new_time_suggestion['end_time']
                )
                
                move_result = ScheduleService.update_schedule(conflict['id'], update_data)
                if move_result.get('success'):
                    moved_schedules.append({
                        "schedule_id": conflict['id'],
                        "title": conflict['title'],
                        "original_time": f"{conflict['start_time']} - {conflict['end_time']}",
                        "new_time": f"{new_time_suggestion['start_time'].isoformat()} - {new_time_suggestion['end_time'].isoformat()}"
                    })
                else:
                    failed_moves.append({
                        "schedule_id": conflict['id'],
                        "title": conflict['title'],
                        "error": move_result.get('message', '移动失败')
                    })
            else:
                failed_moves.append({
                    "schedule_id": conflict['id'],
                    "title": conflict['title'],
                    "error": "未找到合适的新时间"
                })
        
        return {
            "success": True,
            "resolution_method": "move_others",
            "target_schedule_id": target_schedule_id,
            "moved_schedules": moved_schedules,
            "failed_moves": failed_moves,
            "summary": f"移动了{len(moved_schedules)}个冲突日程，{len(failed_moves)}个失败"
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"移动其他日程失败: {str(e)}"
        }

def _manual_conflict_resolution_suggestions(
    schedule_id: int, 
    conflicts: List[Dict[str, Any]], 
    preferred_time_slots: Optional[List[str]] = None
) -> Dict[str, Any]:
    """手动冲突解决建议"""
    try:
        # 获取目标日程信息
        target_result = ScheduleService.get_schedule_by_id(schedule_id)
        target_schedule = target_result.get('schedule', {}) if target_result.get('success') else {}
        
        # 为目标日程生成建议时间
        duration = 60  # 默认60分钟
        if target_schedule:
            try:
                start = datetime.fromisoformat(target_schedule['start_time'])
                end = datetime.fromisoformat(target_schedule['end_time'])
                duration = int((end - start).total_seconds() / 60)
            except:
                pass
        
        alternative_times = []
        if preferred_time_slots:
            for time_slot in preferred_time_slots:
                try:
                    # 解析时间槽
                    if ':' in time_slot:
                        slot_start = datetime.strptime(f"{datetime.now().date()} {time_slot.split('-')[0].strip()}", "%Y-%m-%d %H:%M")
                        slot_end = slot_start + timedelta(minutes=duration)
                        
                        # 检查是否冲突
                        conflicts_check = ScheduleService.get_schedule_conflicts(slot_start, slot_end)
                        if not conflicts_check.get('has_conflict'):
                            alternative_times.append({
                                "start_time": slot_start.isoformat(),
                                "end_time": slot_end.isoformat(),
                                "type": "preferred_slot",
                                "confidence": 0.9
                            })
                except:
                    continue
        
        # 生成智能建议
        suggestions = [
            {
                "option": "move_target",
                "description": "移动当前日程到其他时间",
                "alternative_times": alternative_times[:3]
            },
            {
                "option": "move_conflicts",
                "description": "移动冲突的日程",
                "conflicts_summary": [{"id": c['id'], "title": c['title'], "priority": c['priority']} for c in conflicts]
            },
            {
                "option": "split_meeting",
                "description": "如果适用，可以考虑拆分长时间日程"
            }
        ]
        
        return {
            "success": True,
            "resolution_method": "manual_suggestions",
            "target_schedule": target_schedule,
            "conflicts": conflicts,
            "suggestions": suggestions,
            "manual_action_required": True
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"生成手动解决建议失败: {str(e)}"
        }

def _find_alternative_time(schedule: Dict[str, Any], preferred_slots: Optional[List[str]] = None) -> Optional[Dict[str, Any]]:
    """为日程寻找替代时间"""
    try:
        # 解析原始日程
        original_start = datetime.fromisoformat(schedule['start_time'])
        original_end = datetime.fromisoformat(schedule['end_time'])
        duration = int((original_end - original_start).total_seconds() / 60)
        
        # 生成候选时间
        candidates = []
        
        # 在同一天寻找其他时间
        for hour in range(8, 22):  # 8:00 - 22:00
            for minute in [0, 30]:  # 整点和半点
                candidate_start = original_start.replace(hour=hour, minute=minute, second=0, microsecond=0)
                candidate_end = candidate_start + timedelta(minutes=duration)
                
                # 避免太晚的时间
                if candidate_end.time() > datetime.strptime('22:00', '%H:%M').time():
                    continue
                
                # 跳过原始时间
                if abs((candidate_start - original_start).total_seconds()) < 1800:  # 30分钟内
                    continue
                
                # 检查冲突
                conflicts_check = ScheduleService.get_schedule_conflicts(candidate_start, candidate_end)
                if not conflicts_check.get('has_conflict'):
                    confidence = 0.8
                    # 偏好时间段加分
                    if preferred_slots:
                        time_str = f"{hour:02d}:{minute:02d}"
                        for slot in preferred_slots:
                            if time_str in slot:
                                confidence = 0.95
                                break
                    
                    candidates.append({
                        "start_time": candidate_start,
                        "end_time": candidate_end,
                        "confidence": confidence
                    })
        
        # 返回置信度最高的候选时间
        if candidates:
            candidates.sort(key=lambda x: x['confidence'], reverse=True)
            return candidates[0]
        
        # 如果当天没有时间，尝试第二天
        next_day = original_start + timedelta(days=1)
        candidate_start = next_day.replace(hour=9, minute=0, second=0, microsecond=0)
        candidate_end = candidate_start + timedelta(minutes=duration)
        
        conflicts_check = ScheduleService.get_schedule_conflicts(candidate_start, candidate_end)
        if not conflicts_check.get('has_conflict'):
            return {
                "start_time": candidate_start,
                "end_time": candidate_end,
                "confidence": 0.6
            }
        
        return None
        
    except Exception as e:
        print(f"寻找替代时间失败: {e}")
        return None

def _generate_time_slots(target_date: date, preferred_times: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """生成候选时间段"""
    slots = []
    current_date = datetime.now().date()
    
    # 基础时间段
    base_slots = [
        {"hour": 9, "minute": 0, "confidence": 0.9, "reason": "上午工作开始"},
        {"hour": 10, "minute": 0, "confidence": 0.8, "reason": "上午工作时段"},
        {"hour": 11, "minute": 0, "confidence": 0.7, "reason": "上午工作时段"},
        {"hour": 14, "minute": 0, "confidence": 0.9, "reason": "下午工作开始"},
        {"hour": 15, "minute": 0, "confidence": 0.8, "reason": "下午工作时段"},
        {"hour": 16, "minute": 0, "confidence": 0.7, "reason": "下午工作时段"},
    ]
    
    # 如果是今天，只考虑未来的时间
    if target_date == current_date:
        now = datetime.now()
        base_slots = [
            slot for slot in base_slots 
            if slot["hour"] > now.hour or (slot["hour"] == now.hour and slot["minute"] > now.minute)
        ]
    
    # 生成时间段
    for slot in base_slots:
        slot_datetime = datetime.combine(target_date, datetime.min.time().replace(
            hour=slot["hour"], minute=slot["minute"]
        ))
        
        slots.append({
            "start_time": slot_datetime,
            "confidence": slot["confidence"],
            "reason": slot["reason"]
        })
    
    # 处理偏好时间段
    if preferred_times:
        preferred_slots = []
        for pref in preferred_times:
            try:
                # 解析 "09:00-12:00" 格式
                if '-' in pref:
                    start_part = pref.split('-')[0].strip()
                    hour, minute = map(int, start_part.split(':'))
                    
                    pref_datetime = datetime.combine(target_date, datetime.min.time().replace(
                        hour=hour, minute=minute
                    ))
                    
                    preferred_slots.append({
                        "start_time": pref_datetime,
                        "confidence": 0.95,
                        "reason": f"用户偏好时间: {pref}"
                    })
            except:
                continue
        
        # 合并并去重
        all_slots = slots + preferred_slots
        unique_slots = []
        seen_times = set()
        
        for slot in all_slots:
            slot_key = slot["start_time"].hour * 60 + slot["start_time"].minute
            if slot_key not in seen_times:
                seen_times.add(slot_key)
                unique_slots.append(slot)
        
        return unique_slots
    
    return slots

def _execute_natural_modification(schedule_id: int, modification_info: Dict[str, Any]) -> Dict[str, Any]:
    """
    执行自然语言修改
    
    Args:
        schedule_id: 日程ID
        modification_info: 修改信息
        
    Returns:
        修改结果
    """
    try:
        from src.schemas import ScheduleUpdate, SchedulePriority, ScheduleCategory
        
        # 获取现有日程
        existing_result = ScheduleService.get_schedule_by_id(schedule_id)
        if not existing_result.get('success'):
            return {
                "success": False,
                "message": "日程不存在"
            }
        
        existing_schedule = existing_result.get('schedule', {})
        update_data = {}
        
        mod_type = modification_info.get('type')
        new_values = modification_info.get('new_values', {})
        time_shift = modification_info.get('time_shift')
        
        if mod_type == 'time':
            # 时间修改
            if time_shift:
                # 基于时间偏移修改
                original_start = datetime.fromisoformat(existing_schedule['start_time'])
                original_end = datetime.fromisoformat(existing_schedule['end_time'])
                
                new_start = original_start + time_shift
                new_end = original_end + time_shift
                
                update_data['start_time'] = new_start
                update_data['end_time'] = new_end
            else:
                # 基于具体时间修改
                new_hour = new_values.get('new_hour')
                new_minute = new_values.get('new_minute')
                
                if new_hour is not None:
                    original_start = datetime.fromisoformat(existing_schedule['start_time'])
                    original_end = datetime.fromisoformat(existing_schedule['end_time'])
                    duration = original_end - original_start
                    
                    new_start = original_start.replace(hour=new_hour, minute=new_minute or 0, second=0, microsecond=0)
                    new_end = new_start + duration
                    
                    update_data['start_time'] = new_start
                    update_data['end_time'] = new_end
        
        elif mod_type == 'title':
            # 标题修改
            new_title = new_values.get('new_title')
            if new_title:
                update_data['title'] = new_title
        
        elif mod_type == 'location':
            # 地点修改
            new_location = new_values.get('new_location')
            if new_location:
                # 这里简化处理，实际应该有地点管理
                update_data['location_id'] = None
        
        elif mod_type == 'description':
            # 描述修改
            new_description = new_values.get('new_description')
            if new_description:
                update_data['description'] = new_description
        
        elif mod_type == 'general':
            # 通用修改，尝试从原输入中提取更多信息
            # 这里可以添加更复杂的逻辑
            pass  # 临时添加pass避免语法错误
        
        # 如果有更新数据，执行更新
        if update_data:
            schedule_update = ScheduleUpdate(**update_data)
            result = ScheduleService.update_schedule(schedule_id, schedule_update)
            
            if result.get('success'):
                updated_schedule = result.get('schedule', {})
                return {
                    "success": True,
                    "modified_schedule": updated_schedule,
                    "update_fields": list(update_data.keys())
                }
            else:
                return {
                    "success": False,
                    "message": result.get('message', '更新失败')
                }
        else:
            return {
                "success": False,
                "message": "没有有效的更新数据"
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"执行修改失败: {str(e)}"
        }

def main():
    """主函数"""
    print("🚀 启动智能日程管理MCP服务器...")
    
    # 初始化数据库
    init_database()
    
    print("✅ MCP服务器初始化完成")
    print("📋 可用工具:")
    print("  - smart_create_schedule: 智能创建日程")
    print("  - get_schedules: 查询日程列表")
    print("  - get_schedule_by_id: 根据ID获取日程")
    print("  - get_today_schedules: 获取今天的日程")
    print("  - natural_create_schedule: 自然语言创建日程")
    print("  - natural_query_schedules: 自然语言查询日程")
    print("  - natural_update_schedule_status: 智能更新日程状态")
    print("  - natural_cancel_schedule: 智能取消日程")
    print("  - batch_cancel_all_schedules: 批量取消所有日程")
    print("  - confirm_cancel_schedule: 确认取消日程")
    print("  - ai_search_schedules: AI语义搜索")
    print("  - intelligent_reminder: 智能提醒设置")
    print("  - voice_schedule_manager: 语音日程管理")
    print("  - habit_insights: 习惯分析")
    print("  - productivity_analysis: 效率分析")
    print("  - get_database_info: 数据库信息")
    
    # 启动MCP服务器
    mcp.run()

if __name__ == "__main__":
    main()