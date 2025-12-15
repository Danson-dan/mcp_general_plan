"""
智能提醒服务
Intelligent Reminder Service
"""

import json
from datetime import datetime, timedelta, time
from typing import List, Dict, Any, Optional, Tuple
from ..database import ReminderOperations, ScheduleOperations
from ..schemas import ReminderCreate


class IntelligentReminderService:
    """智能提醒服务类"""
    
    def __init__(self):
        # 智能提醒规则配置
        self.reminder_rules = {
            # 基于优先级的默认提醒时间（分钟）
            'priority_reminders': {
                'critical': [1440, 480, 120, 60, 30, 15],  # 1天前、8小时前、2小时前、1小时前、30分钟前、15分钟前
                'urgent': [480, 120, 60, 30, 15],          # 8小时前、2小时前、1小时前、30分钟前、15分钟前
                'high': [240, 120, 60, 15],              # 4小时前、2小时前、1小时前、15分钟前
                'normal': [120, 60, 15],                  # 2小时前、1小时前、15分钟前
                'low': [60, 15]                           # 1小时前、15分钟前
            },
            
            # 基于分类的特殊提醒规则
            'category_reminders': {
                'work': {
                    'meeting': [180, 60, 15],              # 会议：3小时前、1小时前、15分钟前
                    'project': [480, 120, 60],             # 项目：8小时前、2小时前、1小时前
                    'training': [1440, 240, 60]           # 培训：1天前、4小时前、1小时前
                },
                'personal': {
                    'appointment': [120, 60, 30],          # 约会：2小时前、1小时前、30分钟前
                    'health': [60, 30],                   # 健康：1小时前、30分钟前
                    'entertainment': [60, 15]             # 娱乐：1小时前、15分钟前
                },
                'study': {
                    'class': [120, 30],                   # 课程：2小时前、30分钟前
                    'exam': [1440, 480, 120],            # 考试：1天前、8小时前、2小时前
                    'homework': [240, 60]                 # 作业：4小时前、1小时前
                }
            },
            
            # 基于时长的提醒调整
            'duration_adjustments': {
                'short': [15, 5],        # 短时长（<30分钟）：提前15分钟、5分钟
                'medium': [30, 15],      # 中等时长（30分钟-2小时）：提前30分钟、15分钟
                'long': [60, 30, 15]     # 长时长（>2小时）：提前1小时、30分钟、15分钟
            },
            
            # 基于重要性的个性化调整
            'importance_multipliers': {
                'high': 1.5,    # 高重要性：提醒时间乘以1.5
                'normal': 1.0,  # 正常重要性：保持不变
                'low': 0.7      # 低重要性：提醒时间乘以0.7
            }
        }
        
        # 用户偏好学习数据
        self.user_preferences = {
            'preferred_reminder_times': {},      # 用户偏好的提醒时间
            'reminder_response_patterns': {},     # 用户对提醒的响应模式
            'schedule_completion_patterns': {},   # 用户完成日程的模式
            'time_sensitivity': {}               # 用户对不同类型日程的时间敏感度
        }
    
    def create_intelligent_reminders(
        self, 
        schedule_id: int, 
        schedule_data: Dict[str, Any],
        reminder_type: str = 'smart'
    ) -> Dict[str, Any]:
        """
        为日程创建智能提醒
        
        Args:
            schedule_id: 日程ID
            schedule_data: 日程数据
            reminder_type: 提醒类型 ('smart', 'custom', 'none')
            
        Returns:
            创建结果
        """
        try:
            if reminder_type == 'none':
                return {
                    "success": True,
                    "message": "不创建提醒",
                    "reminders_created": 0
                }
            
            # 计算智能提醒时间
            reminder_times = self._calculate_smart_reminder_times(schedule_data, reminder_type)
            
            if not reminder_times:
                return {
                    "success": True,
                    "message": "无需创建提醒",
                    "reminders_created": 0
                }
            
            # 创建提醒
            created_reminders = []
            for reminder_config in reminder_times:
                reminder_create = ReminderCreate(
                    schedule_id=schedule_id,
                    remind_at=reminder_config['time'],
                    remind_type=reminder_config['type'],
                    message=reminder_config['message'],
                    ai_recommended=reminder_config.get('ai_recommended', False)
                )
                
                reminder_id = ReminderOperations.create_reminder(reminder_create)
                if reminder_id:
                    created_reminders.append({
                        'id': reminder_id,
                        'remind_at': reminder_config['time'],
                        'remind_type': reminder_config['type'],
                        'message': reminder_config['message']
                    })
            
            # 更新用户偏好学习数据
            self._update_user_preferences(schedule_data, reminder_times)
            
            return {
                "success": True,
                "message": f"成功创建 {len(created_reminders)} 个智能提醒",
                "reminders": created_reminders,
                "reminders_created": len(created_reminders),
                "reminder_strategy": {
                    "type": reminder_type,
                    "schedule_priority": schedule_data.get('priority'),
                    "schedule_category": schedule_data.get('category'),
                    "calculated_times": len(reminder_times)
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"创建智能提醒失败: {str(e)}",
                "reminders_created": 0
            }
    
    def _calculate_smart_reminder_times(
        self, 
        schedule_data: Dict[str, Any], 
        reminder_type: str
    ) -> List[Dict[str, Any]]:
        """计算智能提醒时间"""
        reminder_times = []
        
        # 获取日程开始时间
        start_time_str = schedule_data.get('start_time')
        if not start_time_str:
            return reminder_times
        
        try:
            start_time = datetime.fromisoformat(start_time_str)
        except:
            return reminder_times
        
        # 根据提醒类型计算
        if reminder_type == 'smart':
            reminder_times = self._get_smart_reminders(schedule_data, start_time)
        elif reminder_type == 'custom':
            reminder_times = self._get_custom_reminders(schedule_data, start_time)
        
        # 过滤掉过期的时间
        current_time = datetime.now()
        reminder_times = [
            rt for rt in reminder_times 
            if rt['time'] > current_time
        ]
        
        # 按时间排序（从早到晚）
        reminder_times.sort(key=lambda x: x['time'])
        
        return reminder_times
    
    def _get_smart_reminders(self, schedule_data: Dict[str, Any], start_time: datetime) -> List[Dict[str, Any]]:
        """获取智能提醒时间"""
        reminder_times = []
        
        priority = schedule_data.get('priority', 'normal')
        category = schedule_data.get('category', 'personal')
        
        # 基于优先级获取基础提醒时间
        base_reminders = self.reminder_rules['priority_reminders'].get(priority, [120, 60, 15])
        
        # 根据分类调整提醒策略
        category_rules = self.reminder_rules['category_reminders'].get(category, {})
        if category_rules:
            # 检查是否有匹配的子分类
            schedule_title = schedule_data.get('title', '').lower()
            for sub_category, times in category_rules.items():
                if sub_category in schedule_title:
                    base_reminders = times
                    break
        
        # 根据持续时间调整
        duration = self._get_schedule_duration(schedule_data)
        duration_adjustments = self._get_duration_adjustments(duration)
        
        # 合并提醒时间
        all_reminder_times = list(set(base_reminders + duration_adjustments))
        all_reminder_times.sort(reverse=True)  # 从大到小排序
        
        # 应用重要性调整
        importance = self._calculate_schedule_importance(schedule_data)
        importance_multiplier = self.reminder_rules['importance_multipliers'].get(
            self._map_importance_level(importance), 1.0
        )
        
        # 生成最终提醒时间
        for minutes_before in all_reminder_times:
            adjusted_minutes = int(minutes_before * importance_multiplier)
            
            if adjusted_minutes > 0:
                reminder_time = start_time - timedelta(minutes=adjusted_minutes)
                
                # 生成提醒消息
                message = self._generate_reminder_message(schedule_data, adjusted_minutes)
                
                reminder_times.append({
                    'time': reminder_time,
                    'type': 'notification',
                    'message': message,
                    'minutes_before': adjusted_minutes,
                    'ai_recommended': True
                })
        
        # 添加基于用户偏好的个性化提醒
        personalized_reminders = self._get_personalized_reminders(schedule_data, start_time)
        reminder_times.extend(personalized_reminders)
        
        return reminder_times
    
    def _get_custom_reminders(self, schedule_data: Dict[str, Any], start_time: datetime) -> List[Dict[str, Any]]:
        """获取自定义提醒时间"""
        # 这里可以实现用户自定义的提醒逻辑
        # 目前返回一个默认的自定义提醒
        reminder_time = start_time - timedelta(minutes=30)
        
        return [{
            'time': reminder_time,
            'type': 'notification',
            'message': f"自定义提醒：{schedule_data.get('title', '日程')}",
            'minutes_before': 30,
            'ai_recommended': False
        }]
    
    def _get_schedule_duration(self, schedule_data: Dict[str, Any]) -> Optional[int]:
        """获取日程持续时间（分钟）"""
        try:
            start_time = datetime.fromisoformat(schedule_data.get('start_time', ''))
            end_time = datetime.fromisoformat(schedule_data.get('end_time', ''))
            duration_minutes = int((end_time - start_time).total_seconds() / 60)
            return duration_minutes
        except:
            return None
    
    def _get_duration_adjustments(self, duration: Optional[int]) -> List[int]:
        """根据持续时间获取提醒调整"""
        if not duration:
            return [30, 15]  # 默认中等时长
        
        if duration < 30:
            return self.reminder_rules['duration_adjustments']['short']
        elif duration <= 120:
            return self.reminder_rules['duration_adjustments']['medium']
        else:
            return self.reminder_rules['duration_adjustments']['long']
    
    def _calculate_schedule_importance(self, schedule_data: Dict[str, Any]) -> float:
        """计算日程重要性分数"""
        importance = 0.5  # 基础分数
        
        # 基于优先级
        priority_scores = {
            'critical': 1.0,
            'urgent': 0.8,
            'high': 0.6,
            'normal': 0.4,
            'low': 0.2
        }
        importance += priority_scores.get(schedule_data.get('priority', 'normal'), 0.4)
        
        # 基于分类
        category_scores = {
            'work': 0.3,
            'study': 0.25,
            'health': 0.2,
            'personal': 0.15,
            'entertainment': 0.1
        }
        importance += category_scores.get(schedule_data.get('category', 'personal'), 0.15)
        
        # 基于参与人数（如果有）
        participants = schedule_data.get('participants', [])
        if participants:
            importance += min(len(participants) * 0.1, 0.3)
        
        return min(importance, 1.0)
    
    def _map_importance_level(self, importance: float) -> str:
        """将重要性分数映射到等级"""
        if importance >= 0.8:
            return 'high'
        elif importance >= 0.5:
            return 'normal'
        else:
            return 'low'
    
    def _generate_reminder_message(self, schedule_data: Dict[str, Any], minutes_before: int) -> str:
        """生成提醒消息"""
        title = schedule_data.get('title', '日程')
        location = schedule_data.get('location_name', '')
        
        # 时间表达
        if minutes_before >= 1440:
            time_expr = f"{minutes_before // 1440}天后"
        elif minutes_before >= 60:
            time_expr = f"{minutes_before // 60}小时后"
        else:
            time_expr = f"{minutes_before}分钟后"
        
        # 生成消息
        message_parts = [f"{time_expr}: {title}"]
        
        if location:
            message_parts.append(f"地点: {location}")
        
        # 根据重要程度添加额外信息
        priority = schedule_data.get('priority', 'normal')
        if priority in ['urgent', 'critical']:
            message_parts.append("⚠️ 重要日程，请准时参加")
        
        return "，".join(message_parts)
    
    def _get_personalized_reminders(self, schedule_data: Dict[str, Any], start_time: datetime) -> List[Dict[str, Any]]:
        """获取基于用户偏好的个性化提醒"""
        personalized_reminders = []
        
        # 这里可以实现基于历史学习的个性化提醒
        # 例如：如果用户经常在某个时间前30分钟开始准备，就提前30分钟提醒
        
        # 简单示例：基于时间段的个性化提醒
        hour = start_time.hour
        if 9 <= hour <= 12:  # 上午
            prep_time = 30
        elif 12 <= hour <= 14:  # 中午
            prep_time = 15
        elif 14 <= hour <= 18:  # 下午
            prep_time = 20
        else:  # 晚上
            prep_time = 25
        
        reminder_time = start_time - timedelta(minutes=prep_time)
        
        if reminder_time > datetime.now():
            personalized_reminders.append({
                'time': reminder_time,
                'type': 'preparation',
                'message': f"准备时间：{schedule_data.get('title', '日程')} 即将开始",
                'minutes_before': prep_time,
                'ai_recommended': True
            })
        
        return personalized_reminders
    
    def _update_user_preferences(self, schedule_data: Dict[str, Any], reminder_times: List[Dict[str, Any]]) -> None:
        """更新用户偏好学习数据"""
        # 这里可以实现机器学习算法来学习用户偏好
        # 目前只是简单的数据收集
        
        category = schedule_data.get('category', 'personal')
        priority = schedule_data.get('priority', 'normal')
        
        # 记录用户对不同类型日程的提醒偏好
        if category not in self.user_preferences['preferred_reminder_times']:
            self.user_preferences['preferred_reminder_times'][category] = []
        
        reminder_times_list = [rt['minutes_before'] for rt in reminder_times]
        self.user_preferences['preferred_reminder_times'][category].extend(reminder_times_list)
    
    def get_reminder_recommendations(self, schedule_data: Dict[str, Any]) -> Dict[str, Any]:
        """获取提醒建议"""
        try:
            # 获取智能提醒时间
            smart_reminders = self._get_smart_reminders(
                schedule_data,
                datetime.fromisoformat(schedule_data.get('start_time'))
            )
            
            # 分析建议理由
            analysis = self._analyze_reminder_strategy(schedule_data, smart_reminders)
            
            # 提供不同的提醒策略选项
            strategies = {
                'minimal': {
                    'name': '最少提醒',
                    'description': '只在最关键的时间点提醒',
                    'reminders': smart_reminders[-2:] if len(smart_reminders) > 2 else smart_reminders[-1:],
                    'recommended_for': '低重要性日程或希望减少打扰的用户'
                },
                'balanced': {
                    'name': '平衡提醒',
                    'description': '适度的提醒频率，平衡准备时间和打扰程度',
                    'reminders': smart_reminders,
                    'recommended_for': '大多数日常日程'
                },
                'comprehensive': {
                    'name': '全面提醒',
                    'description': '充分的提醒时间，确保不会错过重要日程',
                    'reminders': self._add_additional_reminders(smart_reminders, schedule_data),
                    'recommended_for': '高重要性日程或需要充分准备时间的日程'
                }
            }
            
            return {
                "success": True,
                "schedule_analysis": analysis,
                "recommended_strategy": "balanced",
                "available_strategies": strategies,
                "ai_insights": {
                    "total_reminders": len(smart_reminders),
                    "average_advance_time": sum(rt['minutes_before'] for rt in smart_reminders) / len(smart_reminders) if smart_reminders else 0,
                    "strategy_confidence": 0.85
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"获取提醒建议失败: {str(e)}"
            }
    
    def _analyze_reminder_strategy(self, schedule_data: Dict[str, Any], reminder_times: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析提醒策略"""
        analysis = {
            'priority_factor': schedule_data.get('priority', 'normal'),
            'category_factor': schedule_data.get('category', 'personal'),
            'duration_factor': self._get_schedule_duration(schedule_data) or 60,
            'importance_score': self._calculate_schedule_importance(schedule_data),
            'recommended_reminders': len(reminder_times),
            'total_advance_time': sum(rt['minutes_before'] for rt in reminder_times) if reminder_times else 0
        }
        
        # 生成分析说明
        reasons = []
        
        if analysis['priority_factor'] in ['urgent', 'critical']:
            reasons.append("高优先级日程，需要更多提前提醒")
        
        if analysis['category_factor'] == 'work':
            reasons.append("工作日程，建议提前准备")
        
        if analysis['duration_factor'] and analysis['duration_factor'] > 120:
            reasons.append("长时间日程，需要充分准备时间")
        
        if analysis['importance_score'] > 0.7:
            reasons.append("高重要性日程，确保不会错过")
        
        analysis['reasoning'] = reasons
        
        return analysis
    
    def _add_additional_reminders(
        self, 
        base_reminders: List[Dict[str, Any]], 
        schedule_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """添加额外的提醒"""
        additional_reminders = base_reminders.copy()
        
        # 添加1天前提醒（如果是重要日程）
        if schedule_data.get('priority') in ['urgent', 'critical']:
            start_time = datetime.fromisoformat(schedule_data.get('start_time'))
            one_day_before = start_time - timedelta(days=1)
            
            if one_day_before > datetime.now():
                additional_reminders.append({
                    'time': one_day_before,
                    'type': 'preparation',
                    'message': f"明天有重要日程：{schedule_data.get('title', '日程')}",
                    'minutes_before': 1440,
                    'ai_recommended': True
                })
        
        return additional_reminders


# 全局智能提醒服务实例
intelligent_reminder_service = IntelligentReminderService()