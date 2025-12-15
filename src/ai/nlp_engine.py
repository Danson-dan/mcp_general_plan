"""
自然语言处理引擎
Natural Language Processing Engine
"""

import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from ..utils.time_parser import parse_time_description, parse_duration, time_parser


class NLPEngine:
    """自然语言处理引擎"""
    
    def __init__(self):
        self.event_keywords = [
            '会议', '开会', '约见', '见面', '讨论', '评审', '汇报', '培训',
            '吃饭', '用餐', '晚餐', '午餐', '聚餐', '约会',
            '学习', '上课', '培训', '考试', '作业',
            '运动', '健身', '跑步', '游泳', '打球',
            '购物', '买东西', '逛街', '超市',
            '休息', '睡觉', '度假', '旅行',
            '出差', '商旅', '公务', '外勤'
        ]
        
        # 操作意图关键词
        self.action_keywords = {
            'create': [
                '添加', '新增', '创建', '安排', '设定', '预订', '约',
                '想', '要', '准备', '打算', '决定', '组织', '参加'
            ],
            'cancel': [
                '取消', '删除', '作废', '撤销', '去掉', '去掉', '移除',
                '不去了', '不参加', '不去', '算了', '别了', '作罢', '计划',
                '每个', '全部', '所有', '一切'
            ],
            'modify': [
                '修改', '更改', '调整', '改变', '变动', '改期', '延期',
                '提前', '推迟', '挪到', '换成'
            ],
            'query': [
                '查询', '查看', '看看', '找', '搜索', '有什么', '安排了',
                '列表', '日程', '计划', '安排'
            ],
            'complete': [
                '完成', '完成了', '已完成', '搞定了', '做完了', '结束了',
                '弄完了', '办完了', '进行完了', '执行完了',
                '更新状态', '状态更新', '修改状态', '更改状态',
                '标记完成', '设为完成', '设置完成'
            ]
        }
        
        self.location_patterns = [
            r'在(.{1,20})(开会|吃饭|约会|见面|讨论)',
            r'(.{1,20})的?(会议|约会|吃饭)',
            r'去(.{1,20})',
            r'到(.{1,20})',
        ]
        
        self.people_patterns = [
            r'和(.{1,10})(一起|一起|共同)',
            r'与(.{1,10})(一起|共同)',
            r'跟(.{1,10})(见面|开会|吃饭)',
        ]
    
    def parse_schedule_request(self, text: str) -> Dict[str, Any]:
        """
        解析日程创建请求
        
        Args:
            text: 自然语言文本
            
        Returns:
            解析结果字典
        """
        result = {
            'title': None,
            'description': text,
            'start_time': None,
            'end_time': None,
            'location': None,
            'participants': [],
            'category': 'personal',
            'priority': 'normal',
            'estimated_duration': None,
            'reminders': [],  # 添加提醒字段
            'confidence': 0.0,
            'parse_details': {}
        }
        
        # 解析时间信息
        time_result = self._extract_time_info(text)
        if time_result:
            result.update(time_result)
            result['parse_details']['time'] = time_result
        
        # 解析地点信息
        location = self._extract_location(text)
        if location:
            result['location'] = location
            result['parse_details']['location'] = location
        
        # 解析参与人员
        participants = self._extract_participants(text)
        if participants:
            result['participants'] = participants
            result['parse_details']['participants'] = participants
        
        # 解析事件类型和标题
        event_info = self._extract_event_info(text)
        if event_info:
            result.update(event_info)
            result['parse_details']['event'] = event_info
        
        # 解析提醒信息
        reminders = self._extract_reminders(text)
        if reminders:
            result['reminders'] = reminders
            result['parse_details']['reminders'] = reminders
        
        # 解析优先级
        priority = self._extract_priority(text)
        if priority:
            result['priority'] = priority
            result['parse_details']['priority'] = priority
        
        # 如果没有标题，根据内容生成
        if not result['title']:
            result['title'] = self._generate_title(text, result)
        
        # 计算置信度
        result['confidence'] = self._calculate_confidence(result)
        
        return result
    
    def detect_user_intent(self, text: str) -> Dict[str, Any]:
        """
        检测用户意图
        
        Args:
            text: 用户输入文本
            
        Returns:
            意图分析结果
        """
        result = {
            'intent': 'create',  # 默认为创建意图
            'confidence': 0.0,
            'target_keywords': [],
            'action_keywords': [],
            'parse_details': {}
        }
        
        text_lower = text.lower()
        detected_intents = {}
        
        # 检测各种操作意图
        for intent, keywords in self.action_keywords.items():
            detected_keywords = []
            confidence_score = 0.0
            
            for keyword in keywords:
                    if keyword in text_lower:
                        detected_keywords.append(keyword)
                        # 根据关键词强度计算置信度
                        if intent == 'cancel':
                            # "取消"、"删除"、"作废"等词置信度较高
                            if keyword in ['取消', '删除', '作废', '撤销']:
                                confidence_score = 0.9
                            elif keyword in ['移除', '所有', '全部', '每个', '一切']:
                                confidence_score = 0.85  # 批量删除词组置信度也很高
                            else:
                                confidence_score = max(confidence_score, 0.7)
                        elif intent == 'create':
                            # 如果同时出现取消词汇，降低创建意图的置信度
                            if any(word in text_lower for word in ['不去', '不去了', '不参加', '算了', '取消', '删除', '移除', '作废']):
                                confidence_score = 0.2  # 大幅降低置信度
                            elif keyword in ['添加', '新增', '创建']:
                                confidence_score = 0.85
                            else:
                                confidence_score = max(confidence_score, 0.6)
                        elif intent == 'modify':
                            confidence_score = 0.8
                        elif intent == 'complete':
                            # 完成状态更新意图
                            if keyword in ['完成', '完成了', '已完成']:
                                confidence_score = 0.9  # 明确的完成表达
                            elif '状态' in keyword:
                                confidence_score = 0.85  # 状态更新表达
                            else:
                                confidence_score = 0.8  # 其他完成表达
                        elif intent == 'query':
                            # 检查是否与取消词汇同时出现，如果是则降低置信度
                            cancel_words = ['不去', '不去了', '不参加', '算了', '取消', '删除', '移除', '所有', '全部', '每个']
                            if any(word in text_lower for word in cancel_words):
                                confidence_score = 0.3  # 降低查询意图的置信度
                            else:
                                confidence_score = 0.75
            
            if detected_keywords:
                detected_intents[intent] = {
                    'confidence': confidence_score,
                    'keywords': detected_keywords
                }
        
        # 选择置信度最高的意图
        if detected_intents:
            best_intent = max(detected_intents.items(), key=lambda x: x[1]['confidence'])
            result['intent'] = best_intent[0]
            result['confidence'] = best_intent[1]['confidence']
            result['action_keywords'] = best_intent[1]['keywords']
            result['parse_details']['detected_intents'] = detected_intents
        
        # 特殊规则处理
        if result['intent'] == 'cancel':
            # 如果是取消意图，检查是否涉及特定事件
            target_event = self._extract_cancel_target(text)
            if target_event:
                result['target_keywords'] = [target_event]
                result['parse_details']['cancel_target'] = target_event
                result['confidence'] = min(result['confidence'] + 0.1, 1.0)
        
        return result
    
    def _extract_cancel_target(self, text: str) -> Optional[str]:
        """
        提取取消操作的目标
        """
        # 查找"取消/删除 + [事件]"的模式
        cancel_patterns = [
            r'(取消|删除|作废|撤销)(.{1,15})',
            r'(.{1,15})(不去了|不参加|不去|算了)',
        ]
        
        for pattern in cancel_patterns:
            match = re.search(pattern, text)
            if match:
                # 根据匹配组提取目标
                if '取消' in pattern or '删除' in pattern:
                    target = match.group(2).strip()
                else:
                    target = match.group(1).strip()
                
                # 过滤无意义的词
                if (target and len(target) > 0 and 
                    target not in ['我', '你', '他', '她', '这', '那', '计划', '安排']):
                    
                    # 进一步清理目标，去除时间状语
                    cleaned_target = self._clean_target(target)
                    if cleaned_target:
                        return cleaned_target
        
        # 查找事件关键词
        for keyword in self.event_keywords:
            if keyword in text:
                return keyword
        
        return None
    
    def _clean_target(self, target: str) -> str:
        """
        清理目标文本，去除时间状语等无关信息
        """
        # 时间状语模式
        time_patterns = [
            r'明天|今天|后天|昨天',
            r'上午|下午|晚上|凌晨|中午',
            r'\d+点|\d+:d+',
            r'这个|那个|哪个',
            r'的'
        ]
        
        cleaned = target
        for pattern in time_patterns:
            cleaned = re.sub(pattern, '', cleaned).strip()
        
        # 如果清理后太短，返回原目标
        if len(cleaned) < 2:
            return target
        
        return cleaned
    
    def _extract_time_info(self, text: str) -> Dict[str, Any]:
        """提取时间信息"""
        # 使用时间解析器解析
        parsed_result = time_parser.parse_natural_time(text)
        if parsed_result and parsed_result.get('datetime'):
            parsed_time = parsed_result['datetime']
            duration = self._estimate_duration(text)
            end_time = parsed_time + timedelta(minutes=duration) if duration else parsed_time + timedelta(hours=1)
            
            return {
                'start_time': parsed_time,
                'end_time': end_time,
                'estimated_duration': duration
            }
        elif parsed_result and parsed_result.get('requires_clarification'):
            # 需要澄清的时间
            return {
                'start_time': None,
                'end_time': None,
                'requires_clarification': True,
                'clarification_question': parsed_result.get('clarification_question'),
                'parse_type': parsed_result.get('parse_type')
            }
        
        return {}
    
    def _extract_location(self, text: str) -> Optional[str]:
        """提取地点信息"""
        for pattern in self.location_patterns:
            match = re.search(pattern, text)
            if match:
                location = match.group(1).strip()
                # 过滤一些明显不是地点的词
                if len(location) > 0 and location not in ['我', '你', '他', '她', '大家', '一起']:
                    return location
        return None
    
    def _extract_participants(self, text: str) -> List[str]:
        """提取参与人员"""
        participants = []
        for pattern in self.people_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if isinstance(match, tuple):
                    person = match[0].strip()
                else:
                    person = match.strip()
                
                if person and person not in participants and len(person) <= 10:
                    participants.append(person)
        
        return participants
    
    def _extract_event_info(self, text: str) -> Dict[str, Any]:
        """提取事件信息"""
        event_info = {}
        
        # 检测事件类型
        detected_category = 'personal'
        detected_keywords = []
        
        for keyword in self.event_keywords:
            if keyword in text:
                detected_keywords.append(keyword)
                
                # 根据关键词确定分类
                if keyword in ['会议', '开会', '约见', '见面', '讨论', '评审', '汇报', '培训', '出差', '商旅', '公务', '外勤']:
                    detected_category = 'work'
                elif keyword in ['学习', '上课', '培训', '考试', '作业']:
                    detected_category = 'study'
                elif keyword in ['吃饭', '用餐', '晚餐', '午餐', '聚餐', '约会']:
                    detected_category = 'entertainment'
                elif keyword in ['运动', '健身', '跑步', '游泳', '打球']:
                    detected_category = 'health'
                elif keyword in ['休息', '睡觉', '度假', '旅行']:
                    detected_category = 'personal'
        
        if detected_category != 'personal':
            event_info['category'] = detected_category
        
        # 生成标题
        if detected_keywords:
            event_info['title'] = detected_keywords[0]
        
        return event_info
    
    def _extract_priority(self, text: str) -> Optional[str]:
        """提取优先级"""
        priority_keywords = {
            'urgent': ['紧急', '急', '立刻', '马上', '非常重要', '关键'],
            'high': ['重要', '优先', '尽快', '不要忘记'],
            'low': ['随便', '有空', '不急', '可以改期']
        }
        
        for priority, keywords in priority_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return priority
        
        return None
    
    def _extract_reminders(self, text: str) -> List[Dict[str, Any]]:
        """提取提醒信息"""
        reminders = []
        
        # 提醒模式匹配
        reminder_patterns = [
            # 提前X分钟/小时/天提醒
            r'提前(\d+)(分钟|小时|天|分|小时|天)[提醒|通知|叫|喊]?(\s*我)?(\s*准备)?',
            r'(\d+)(分钟|小时|天|分|小时|天)[提醒|通知|叫|喊]?(\s*我)?(\s*准备)?',
            r'提醒我(\s*提前)?(\d+)(分钟|小时|天|分|小时|天)',
            # 具体时间提醒
            r'(\d+)[点时](\d+分?)?提醒',
            r'上午(\d+)点提醒',
            r'下午(\d+)点提醒',
            r'晚上(\d+)点提醒',
        ]
        
        for pattern in reminder_patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                minutes_before = None
                
                # 解析提前时间
                if match.group(1):
                    amount = int(match.group(1))
                    unit = match.group(2) if len(match.groups()) > 1 else '分钟'
                    
                    # 转换为分钟
                    if '小时' in unit or '时' in unit:
                        minutes_before = amount * 60
                    elif '天' in unit:
                        minutes_before = amount * 24 * 60
                    else:  # 分钟
                        minutes_before = amount
                
                # 解析具体时间提醒（转换为提前分钟）
                elif match.group(0).startswith(()) and '点' in match.group(0):
                    # 这里需要日程的开始时间来计算，暂时跳过
                    continue
                
                if minutes_before is not None and minutes_before > 0:
                    reminders.append({
                        'minutes_before': minutes_before,
                        'type': 'notification',
                        'message': self._generate_reminder_message(text, minutes_before)
                    })
        
        # 去重并限制数量
        unique_reminders = []
        seen_minutes = set()
        for reminder in reminders:
            if reminder['minutes_before'] not in seen_minutes:
                unique_reminders.append(reminder)
                seen_minutes.add(reminder['minutes_before'])
        
        # 最多返回3个提醒
        return unique_reminders[:3]
    
    def _generate_reminder_message(self, original_text: str, minutes_before: int) -> str:
        """生成提醒消息"""
        # 从原文中提取事件关键词
        event_keywords = []
        for keyword in self.event_keywords:
            if keyword in original_text:
                event_keywords.append(keyword)
        
        if event_keywords:
            event_name = event_keywords[0]
        else:
            # 尝试从描述中提取主要事件
            words = original_text.split()
            event_name = words[-2] if len(words) > 1 else '日程'
        
        # 生成自然提醒消息
        if minutes_before < 60:
            time_desc = f"{minutes_before}分钟"
        elif minutes_before < 1440:  # 24小时
            hours = minutes_before // 60
            time_desc = f"{hours}小时"
        else:
            days = minutes_before // (24 * 60)
            time_desc = f"{days}天"
        
        return f"您的{event_name}将在{time_desc}后开始，请准备出发"
    
    def _estimate_duration(self, text: str) -> int:
        """估算事件持续时间（分钟）"""
        duration_keywords = {
            '小时': ['小时', '钟头'],
            '分钟': ['分钟', '分'],
        }
        
        # 查找明确的时间长度
        for unit, keywords in duration_keywords.items():
            for keyword in keywords:
                pattern = rf'(\d+)\s*{keyword}'
                match = re.search(pattern, text)
                if match:
                    value = int(match.group(1))
                    if unit == '小时':
                        return value * 60
                    else:
                        return value
        
        # 根据事件类型估算时间
        duration_estimates = {
            'meeting': 60,      # 会议1小时
            'meal': 90,        # 用餐1.5小时
            'discussion': 45,    # 讨论45分钟
            'training': 120,     # 培训2小时
            'study': 90,        # 学习1.5小时
        }
        
        for category, duration in duration_estimates.items():
            category_keywords = {
                'meeting': ['会议', '开会'],
                'meal': ['吃饭', '用餐', '晚餐', '午餐'],
                'discussion': ['讨论', '商量'],
                'training': ['培训', '训练'],
                'study': ['学习', '上课']
            }
            
            if any(keyword in text for keyword in category_keywords.get(category, [])):
                return duration
        
        # 默认1小时
        return 60
    
    def _generate_title(self, text: str, parse_result: Dict[str, Any]) -> str:
        """根据解析结果生成标题"""
        # 如果有明确的地点和事件，组合生成
        if parse_result.get('location') and parse_result.get('category'):
            location = parse_result['location']
            category = parse_result['category']
            
            if category == 'work':
                return f"{location}会议"
            elif category == 'entertainment':
                return f"{location}聚餐"
            else:
                return f"{location}的安排"
        
        # 如果只有地点
        if parse_result.get('location'):
            return f"{parse_result['location']}的安排"
        
        # 从文本中提取关键词作为标题
        for keyword in self.event_keywords:
            if keyword in text:
                return keyword
        
        # 如果都没有，使用文本的前10个字符
        return text[:10] + "..." if len(text) > 10 else text
    
    def _calculate_confidence(self, result: Dict[str, Any]) -> float:
        """计算解析结果的置信度"""
        score = 0.0
        total_checks = 0
        
        # 时间信息权重最高
        if result.get('start_time'):
            score += 0.4
        elif result.get('parse_details', {}).get('time', {}).get('requires_clarification'):
            # 需要澄清的时间，给中等权重
            score += 0.2
        total_checks += 0.4
        
        # 标题信息
        if result.get('title'):
            score += 0.2
        total_checks += 0.2
        
        # 地点信息
        if result.get('location'):
            score += 0.15
        total_checks += 0.15
        
        # 事件类型
        if result.get('category') != 'personal':
            score += 0.15
        total_checks += 0.15
        
        # 参与人员
        if result.get('participants'):
            score += 0.1
        total_checks += 0.1
        
        # 包含出差等重要工作关键词的加分
        description = result.get('description', '')
        if any(keyword in description for keyword in ['出差', '商旅', '公务']):
            score += 0.1
        
        return score / total_checks if total_checks > 0 else 0.0


# 全局NLP引擎实例
nlp_engine = NLPEngine()