"""
上下文管理器
Context Manager for Conversation State and Anaphora Resolution
"""

import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from ..database import ScheduleOperations
from ..services.schedule_service import ScheduleService


class ContextManager:
    """上下文管理器，负责对话状态和指代消解"""
    
    def __init__(self):
        # 对话上下文存储
        self.conversation_context = {}
        
        # 指代词映射
        self.anaphora_mapping = {
            # 时间相关指代
            '那个时间': 'recent_mentioned_time',
            '那个时间点': 'recent_mentioned_time', 
            '那个时段': 'recent_mentioned_time_range',
            '刚才说的': 'recent_mentioned_time',
            '前面说的': 'recent_mentioned_time',
            '刚才': 'recent_action_time',
            
            # 日程相关指代
            '那个会议': 'recent_schedule',
            '那个约会': 'recent_schedule',
            '那个安排': 'recent_schedule',
            '刚才的日程': 'recent_schedule',
            '今天的安排': 'today_schedules',
            '今天的会议': 'today_schedules',
            '明天的安排': 'tomorrow_schedules',
            
            # 地点相关指代
            '那个地方': 'recent_location',
            '那个地点': 'recent_location',
            '那里': 'recent_location',
            
            # 人物相关指代
            '那个人': 'recent_person',
            '那个人': 'recent_person',
            '他': 'recent_person',
            '她': 'recent_person'
        }
        
        # 上下文保持时间（分钟）
        self.context_ttl = 30
        
        # 最大上下文条目数
        self.max_context_entries = 50
    
    def update_context(self, session_id: str, context_type: str, data: Any) -> None:
        """
        更新上下文信息
        
        Args:
            session_id: 会话ID
            context_type: 上下文类型
            data: 上下文数据
        """
        if session_id not in self.conversation_context:
            self.conversation_context[session_id] = {
                'created_at': datetime.now(),
                'entries': []
            }
        
        context_entry = {
            'type': context_type,
            'data': data,
            'timestamp': datetime.now(),
            'session_id': session_id
        }
        
        # 添加到上下文
        self.conversation_context[session_id]['entries'].append(context_entry)
        
        # 清理过期的上下文
        self._cleanup_context(session_id)
        
        # 限制上下文条目数量
        if len(self.conversation_context[session_id]['entries']) > self.max_context_entries:
            self.conversation_context[session_id]['entries'] = \
                self.conversation_context[session_id]['entries'][-self.max_context_entries:]
    
    def resolve_anaphora(self, text: str, session_id: str) -> Dict[str, Any]:
        """
        解析指代词并返回具体信息
        
        Args:
            text: 包含指代词的文本
            session_id: 会话ID
            
        Returns:
            解析结果，包含替换后的文本和解析信息
        """
        result = {
            'original_text': text,
            'resolved_text': text,
            'resolved_entities': {},
            'confidence': 0.0
        }
        
        if session_id not in self.conversation_context:
            return result
        
        context_entries = self.conversation_context[session_id]['entries']
        if not context_entries:
            return result
        
        resolved_count = 0
        total_anaphora = 0
        
        # 按照时间倒序处理上下文条目（最新的在前）
        for entry in reversed(context_entries):
            context_type = entry['type']
            context_data = entry['data']
            timestamp = entry['timestamp']
            
            # 检查是否过期
            if (datetime.now() - timestamp).total_seconds() > self.context_ttl * 60:
                continue
            
            # 尝试解析各种指代
            if context_type == 'schedule_mentioned':
                resolution = self._resolve_schedule_anaphora(text, context_data)
            elif context_type == 'time_mentioned':
                resolution = self._resolve_time_anaphora(text, context_data)
            elif context_type == 'location_mentioned':
                resolution = self._resolve_location_anaphora(text, context_data)
            elif context_type == 'person_mentioned':
                resolution = self._resolve_person_anaphora(text, context_data)
            else:
                resolution = {'resolved': False}
            
            if resolution.get('resolved'):
                # 替换文本中的指代词
                for anaphora, replacement in resolution['replacements'].items():
                    if anaphora in result['resolved_text']:
                        result['resolved_text'] = result['resolved_text'].replace(anaphora, replacement)
                        result['resolved_entities'][anaphora] = replacement
                        resolved_count += 1
                        total_anaphora += 1
                
                # 如果成功解析了至少一个指代，可以停止查找
                if resolved_count > 0:
                    break
        
        # 计算置信度
        if total_anaphora > 0:
            result['confidence'] = resolved_count / total_anaphora
        
        return result
    
    def _resolve_schedule_anaphora(self, text: str, schedule_data: Dict) -> Dict[str, Any]:
        """解析日程相关的指代"""
        replacements = {}
        resolved = False
        
        # 检查日程相关指代词
        schedule_anaphora = ['那个会议', '那个约会', '那个安排', '刚才的日程']
        
        for anaphora in schedule_anaphora:
            if anaphora in text:
                if 'title' in schedule_data:
                    replacements[anaphora] = schedule_data['title']
                elif 'id' in schedule_data:
                    replacements[anaphora] = f"ID为{schedule_data['id']}的日程"
                resolved = True
        
        return {
            'resolved': resolved,
            'replacements': replacements
        }
    
    def _resolve_time_anaphora(self, text: str, time_data: Dict) -> Dict[str, Any]:
        """解析时间相关的指代"""
        replacements = {}
        resolved = False
        
        time_anaphora = ['那个时间', '那个时间点', '刚才说的']
        
        for anaphora in time_anaphora:
            if anaphora in text:
                if 'time_str' in time_data:
                    replacements[anaphora] = time_data['time_str']
                elif 'datetime' in time_data:
                    dt = time_data['datetime']
                    replacements[anaphora] = dt.strftime('%Y-%m-%d %H:%M')
                resolved = True
        
        return {
            'resolved': resolved,
            'replacements': replacements
        }
    
    def _resolve_location_anaphora(self, text: str, location_data: Dict) -> Dict[str, Any]:
        """解析地点相关的指代"""
        replacements = {}
        resolved = False
        
        location_anaphora = ['那个地方', '那个地点', '那里']
        
        for anaphora in location_anaphora:
            if anaphora in text:
                if 'name' in location_data:
                    replacements[anaphora] = location_data['name']
                elif 'address' in location_data:
                    replacements[anaphora] = location_data['address']
                resolved = True
        
        return {
            'resolved': resolved,
            'replacements': replacements
        }
    
    def _resolve_person_anaphora(self, text: str, person_data: str) -> Dict[str, Any]:
        """解析人物相关的指代"""
        replacements = {}
        resolved = False
        
        person_anaphora = ['那个人', '他', '她']
        
        for anaphora in person_anaphora:
            if anaphora in text:
                replacements[anaphora] = person_data
                resolved = True
        
        return {
            'resolved': resolved,
            'replacements': replacements
        }
    
    def extract_update_intent(self, text: str, session_id: str) -> Dict[str, Any]:
        """
        提取更新意图和目标
        
        Args:
            text: 更新指令文本
            session_id: 会话ID
            
        Returns:
            解析的更新意图
        """
        result = {
            'intent_type': None,  # 'update_time', 'update_location', 'update_title', etc.
            'target_schedule': None,
            'new_values': {},
            'confidence': 0.0,
            'original_text': text
        }
        
        # 首先解析指代词
        anaphora_result = self.resolve_anaphora(text, session_id)
        processed_text = anaphora_result['resolved_text']
        
        # 识别更新意图关键词
        update_patterns = {
            'time_update': [
                r'(把|将)(.+?)(改到|调整到|移到)(.+)',
                r'(.+?)(改到|调整到|移到)(.+)',
                r'(把|将)(.+?)的时间改到(.+)'
            ],
            'location_update': [
                r'(把|将)(.+?)(改到|换到)(.+?)(开会|见面|约会)',
                r'(.+?)的地点改到(.+)'
            ],
            'title_update': [
                r'(把|将)(.+?)的标题改到(.+)',
                r'(.+?)改名为(.+)'
            ],
            'cancel': [
                r'(取消|去掉|删除)(.+)',
                r'(.+?)(取消|去掉|删除)'
            ]
        }
        
        # 尝试匹配各种更新模式
        for intent_type, patterns in update_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, processed_text)
                if match:
                    result['intent_type'] = intent_type
                    groups = match.groups()
                    
                    # 根据不同的意图类型解析参数
                    if intent_type == 'time_update':
                        if len(groups) >= 2:
                            result['target_schedule'] = groups[0].strip()
                            result['new_values']['time'] = groups[1].strip()
                    
                    elif intent_type == 'location_update':
                        if len(groups) >= 2:
                            result['target_schedule'] = groups[0].strip()
                            result['new_values']['location'] = groups[1].strip()
                    
                    elif intent_type == 'title_update':
                        if len(groups) >= 2:
                            result['target_schedule'] = groups[0].strip()
                            result['new_values']['title'] = groups[1].strip()
                    
                    elif intent_type == 'cancel':
                        if len(groups) >= 1:
                            result['target_schedule'] = groups[0].strip()
                    
                    # 如果找到了目标日程，尝试查找具体的日程ID
                    if result['target_schedule']:
                        schedule_id = self._find_schedule_by_reference(
                            result['target_schedule'], session_id
                        )
                        if schedule_id:
                            result['target_schedule_id'] = schedule_id
                            result['confidence'] = 0.8
                        else:
                            result['confidence'] = 0.4
                    
                    # 更新成功解析的置信度
                    if result['intent_type']:
                        result['confidence'] += 0.2
                        if anaphora_result['confidence'] > 0:
                            result['confidence'] += 0.2
                    
                    result['resolved_text'] = processed_text
                    result['anaphora_resolution'] = anaphora_result
                    
                    return result
        
        # 如果没有匹配到明确的更新模式，尝试智能推断
        return self._infer_update_intent(processed_text, session_id, result)
    
    def _find_schedule_by_reference(self, reference: str, session_id: str) -> Optional[int]:
        """根据引用查找日程ID"""
        # 如果引用是数字，可能是ID
        if reference.isdigit():
            try:
                schedule_result = ScheduleService.get_schedule_by_id(int(reference))
                if schedule_result.get('success'):
                    return int(reference)
            except:
                pass
        
        # 尝试按标题查找
        schedules_result = ScheduleService.search_schedules(reference, limit=10)
        if schedules_result.get('success') and schedules_result.get('schedules'):
            schedules = schedules_result['schedules']
            
            # 如果只有一个匹配，返回它
            if len(schedules) == 1:
                return schedules[0]['id']
            
            # 如果有多个匹配，优先选择最近的
            now = datetime.now()
            best_schedule = None
            min_time_diff = float('inf')
            
            for schedule in schedules:
                try:
                    schedule_time = datetime.fromisoformat(schedule['start_time'])
                    time_diff = abs((now - schedule_time).total_seconds())
                    if time_diff < min_time_diff:
                        min_time_diff = time_diff
                        best_schedule = schedule
                except:
                    continue
            
            if best_schedule:
                return best_schedule['id']
        
        return None
    
    def _infer_update_intent(self, text: str, session_id: str, result: Dict) -> Dict[str, Any]:
        """智能推断更新意图"""
        # 获取最近的上下文
        if session_id not in self.conversation_context:
            return result
        
        recent_entries = self.conversation_context[session_id]['entries'][-5:]  # 最近5条
        recent_schedules = []
        
        # 提取最近提到的日程
        for entry in recent_entries:
            if entry['type'] == 'schedule_mentioned':
                recent_schedules.append(entry['data'])
        
        if not recent_schedules:
            return result
        
        # 检查文本中是否包含时间更新关键词
        time_keywords = ['改到', '调整到', '移到', '推迟', '提前']
        location_keywords = ['地点', '地方', '位置']
        title_keywords = ['标题', '名字', '改名为']
        
        intent_score = 0
        intent_type = None
        
        if any(keyword in text for keyword in time_keywords):
            intent_type = 'time_update'
            intent_score += 0.5
        elif any(keyword in text for keyword in location_keywords):
            intent_type = 'location_update'
            intent_score += 0.5
        elif any(keyword in text for keyword in title_keywords):
            intent_type = 'title_update'
            intent_score += 0.5
        
        # 如果推断出了意图，使用最近的日程作为目标
        if intent_type and intent_score > 0.3:
            result['intent_type'] = intent_type
            result['target_schedule'] = recent_schedules[-1].get('title', '最近的日程')
            result['target_schedule_id'] = recent_schedules[-1].get('id')
            result['confidence'] = intent_score * 0.6  # 推断的置信度较低
        
        return result
    
    def _cleanup_context(self, session_id: str) -> None:
        """清理过期的上下文"""
        if session_id not in self.conversation_context:
            return
        
        current_time = datetime.now()
        entries = self.conversation_context[session_id]['entries']
        
        # 过滤掉过期的条目
        valid_entries = []
        for entry in entries:
            age_seconds = (current_time - entry['timestamp']).total_seconds()
            if age_seconds <= self.context_ttl * 60:
                valid_entries.append(entry)
        
        self.conversation_context[session_id]['entries'] = valid_entries
    
    def get_context_summary(self, session_id: str) -> Dict[str, Any]:
        """获取上下文摘要"""
        if session_id not in self.conversation_context:
            return {
                'session_exists': False,
                'message': '会话不存在'
            }
        
        entries = self.conversation_context[session_id]['entries']
        
        # 统计各种类型的上下文
        type_counts = {}
        recent_schedules = []
        recent_times = []
        
        for entry in entries:
            entry_type = entry['type']
            type_counts[entry_type] = type_counts.get(entry_type, 0) + 1
            
            if entry_type == 'schedule_mentioned':
                recent_schedules.append(entry['data'])
            elif entry_type == 'time_mentioned':
                recent_times.append(entry['data'])
        
        return {
            'session_exists': True,
            'total_entries': len(entries),
            'type_counts': type_counts,
            'recent_schedules_count': len(recent_schedules),
            'recent_times_count': len(recent_times),
            'last_updated': entries[-1]['timestamp'].isoformat() if entries else None
        }


# 全局上下文管理器实例
context_manager = ContextManager()