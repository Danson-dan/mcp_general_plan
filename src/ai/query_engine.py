"""
自然语言查询引擎
Natural Language Query Engine
"""

import re
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional, Tuple
from ..utils.time_parser import parse_time_description


class QueryEngine:
    """自然语言查询引擎"""
    
    def __init__(self):
        # 查询意图关键词
        self.query_intents = {
            'today': ['今天', '今日', '本日', '今天有什么', '今天安排', '今日日程', '今日计划'],
            'tomorrow': ['明天', '明日', '明天有什么', '明天安排', '明日日程', '明日计划'],
            'week': ['本周', '这周', '这个星期', '本周安排', '本周日程', '本周计划'],
            'month': ['本月', '这个月', '本月安排', '本月日程', '本月计划'],
            'work': ['工作', '会议', '项目', '任务', '工作相关', '工作会议'],
            'personal': ['个人', '私人', '生活', '个人安排', '私人日程'],
            'urgent': ['紧急', '急', '重要', '优先', '高优先级', '紧急任务'],
            'completed': ['已完成', '完成', '已结束', '完成的任务', '已完成的日程'],
            'pending': ['未完成', '待办', '未开始', '待处理', '待办事项'],
            'specific_date': ['日期', '号', '日', '月', '年'],
            'time_range': ['上午', '下午', '晚上', '中午', '凌晨']
        }
        
        # 时间范围模式
        self.time_patterns = {
            'morning': ['上午', '早上', '早晨', '清晨', '上午时段'],
            'afternoon': ['下午', '午后', '下午时段'],
            'evening': ['晚上', '晚间', '夜晚', '晚上时段'],
            'noon': ['中午', '正午', '午间']
        }
        
        # 分类映射
        self.category_mapping = {
            '工作': 'work',
            '会议': 'meeting', 
            '学习': 'study',
            '健康': 'health',
            '娱乐': 'entertainment',
            '个人': 'personal',
            '其他': 'other'
        }
        
        # 优先级映射
        self.priority_mapping = {
            '紧急': 'urgent',
            '重要': 'high',
            '普通': 'normal',
            '低': 'low'
        }
    
    def parse_natural_query(self, query_text: str) -> Dict[str, Any]:
        """
        解析自然语言查询
        
        Args:
            query_text: 自然语言查询文本
            
        Returns:
            解析结果字典，包含查询参数和置信度
        """
        result = {
            'query_params': {},
            'intents': [],
            'confidence': 0.0,
            'parse_details': {},
            'original_query': query_text
        }
        
        # 检测意图
        detected_intents = self._detect_intents(query_text)
        result['intents'] = detected_intents
        
        # 解析日期范围
        date_range = self._parse_date_range(query_text, detected_intents)
        if date_range:
            result['query_params'].update(date_range)
        
        # 解析分类
        category = self._parse_category(query_text)
        if category:
            result['query_params']['category'] = category
        
        # 解析优先级
        priority = self._parse_priority(query_text)
        if priority:
            result['query_params']['priority'] = priority
        
        # 解析状态
        status = self._parse_status(query_text)
        if status:
            result['query_params']['status'] = status
        
        # 解析关键词
        keywords = self._extract_keywords(query_text)
        if keywords:
            result['query_params']['keyword'] = ' '.join(keywords)
        
        # 解析时间范围
        time_range = self._parse_time_range(query_text)
        if time_range:
            result['query_params'].update(time_range)
        
        # 计算置信度
        result['confidence'] = self._calculate_confidence(result)
        
        # 记录解析详情
        result['parse_details'] = {
            'detected_intents': detected_intents,
            'extracted_keywords': keywords,
            'date_range': date_range,
            'category': category,
            'priority': priority,
            'status': status,
            'time_range': time_range
        }
        
        return result
    
    def _detect_intents(self, text: str) -> List[str]:
        """检测查询意图"""
        intents = []
        
        for intent, keywords in self.query_intents.items():
            for keyword in keywords:
                if keyword in text:
                    intents.append(intent)
                    break
        
        # 如果没有检测到明确意图，使用默认意图
        if not intents:
            intents = ['general']
        
        return intents
    
    def _parse_date_range(self, text: str, intents: List[str]) -> Dict[str, Any]:
        """解析日期范围"""
        current_date = date.today()
        
        # 根据意图确定日期范围
        if 'today' in intents:
            return {
                'start_date': current_date.isoformat(),
                'end_date': current_date.isoformat()
            }
        elif 'tomorrow' in intents:
            tomorrow = current_date + timedelta(days=1)
            return {
                'start_date': tomorrow.isoformat(),
                'end_date': tomorrow.isoformat()
            }
        elif 'week' in intents:
            # 本周（周一至周日）
            start_of_week = current_date - timedelta(days=current_date.weekday())
            end_of_week = start_of_week + timedelta(days=6)
            return {
                'start_date': start_of_week.isoformat(),
                'end_date': end_of_week.isoformat()
            }
        elif 'month' in intents:
            # 本月
            start_of_month = current_date.replace(day=1)
            if current_date.month == 12:
                end_of_month = current_date.replace(year=current_date.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                end_of_month = current_date.replace(month=current_date.month + 1, day=1) - timedelta(days=1)
            return {
                'start_date': start_of_month.isoformat(),
                'end_date': end_of_month.isoformat()
            }
        
        # 尝试解析具体日期
        specific_date = self._parse_specific_date(text)
        if specific_date:
            return {
                'start_date': specific_date.isoformat(),
                'end_date': specific_date.isoformat()
            }
        
        return {}
    
    def _parse_specific_date(self, text: str) -> Optional[date]:
        """解析具体日期"""
        # 匹配"1月15日"、"2024年1月15日"等格式
        patterns = [
            r'(\d{1,2})月(\d{1,2})日',
            r'(\d{4})年(\d{1,2})月(\d{1,2})日'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                groups = match.groups()
                current_year = datetime.now().year
                
                if len(groups) == 2:
                    # "1月15日"格式
                    month, day = int(groups[0]), int(groups[1])
                    year = current_year
                else:
                    # "2024年1月15日"格式
                    year, month, day = int(groups[0]), int(groups[1]), int(groups[2])
                
                try:
                    return date(year, month, day)
                except ValueError:
                    continue
        
        return None
    
    def _parse_category(self, text: str) -> Optional[str]:
        """解析分类"""
        for chinese_cat, english_cat in self.category_mapping.items():
            if chinese_cat in text:
                return english_cat
        
        # 检查工作相关关键词
        work_keywords = ['会议', '项目', '任务', '工作', '上班']
        if any(keyword in text for keyword in work_keywords):
            return 'work'
        
        # 检查学习相关关键词
        study_keywords = ['学习', '上课', '考试', '作业', '读书']
        if any(keyword in text for keyword in study_keywords):
            return 'study'
        
        # 检查健康相关关键词
        health_keywords = ['运动', '健身', '跑步', '游泳', '健康']
        if any(keyword in text for keyword in health_keywords):
            return 'health'
        
        # 检查娱乐相关关键词
        entertainment_keywords = ['娱乐', '吃饭', '聚餐', '约会', '看电影']
        if any(keyword in text for keyword in entertainment_keywords):
            return 'entertainment'
        
        return None
    
    def _parse_priority(self, text: str) -> Optional[str]:
        """解析优先级"""
        for chinese_pri, english_pri in self.priority_mapping.items():
            if chinese_pri in text:
                return english_pri
        
        # 检查紧急相关关键词
        urgent_keywords = ['紧急', '急', '立刻', '马上', '关键']
        if any(keyword in text for keyword in urgent_keywords):
            return 'urgent'
        
        # 检查重要相关关键词
        important_keywords = ['重要', '优先', '尽快', '不要忘记']
        if any(keyword in text for keyword in important_keywords):
            return 'high'
        
        return None
    
    def _parse_status(self, text: str) -> Optional[str]:
        """解析状态"""
        if any(keyword in text for keyword in ['已完成', '完成', '已结束']):
            return 'completed'
        elif any(keyword in text for keyword in ['未完成', '待办', '未开始', '待处理']):
            return 'pending'
        elif any(keyword in text for keyword in ['取消', '已取消']):
            return 'cancelled'
        
        return None
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 排除常见功能词
        stop_words = ['的', '了', '和', '与', '跟', '在', '到', '去', '有', '什么', '安排', '日程']
        
        # 提取名词性关键词
        keywords = []
        
        # 匹配可能的专有名词和事件名称
        patterns = [
            r'[\u4e00-\u9fff]{2,10}(会议|讨论|约会|聚餐|学习|运动)',
            r'[\u4e00-\u9fff]{2,6}(的)?(安排|日程|任务)',
            r'[A-Za-z0-9\u4e00-\u9fff]{2,20}'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if isinstance(match, tuple):
                    keyword = match[0]
                else:
                    keyword = match
                
                # 过滤停用词和过短的词
                if (len(keyword) >= 2 and 
                    keyword not in stop_words and 
                    not keyword.isdigit() and
                    keyword not in keywords):
                    keywords.append(keyword)
        
        return keywords
    
    def _parse_time_range(self, text: str) -> Dict[str, Any]:
        """解析时间范围"""
        # 检查时间段关键词
        for period, keywords in self.time_patterns.items():
            if any(keyword in text for keyword in keywords):
                # 根据时间段设置时间范围
                if period == 'morning':
                    return {'start_time': '06:00:00', 'end_time': '12:00:00'}
                elif period == 'afternoon':
                    return {'start_time': '12:00:00', 'end_time': '18:00:00'}
                elif period == 'evening':
                    return {'start_time': '18:00:00', 'end_time': '24:00:00'}
                elif period == 'noon':
                    return {'start_time': '11:00:00', 'end_time': '14:00:00'}
        
        return {}
    
    def _calculate_confidence(self, result: Dict[str, Any]) -> float:
        """计算解析置信度"""
        score = 0.0
        total_weight = 0
        
        # 意图检测权重
        if result['intents'] and 'general' not in result['intents']:
            score += 0.3
        total_weight += 0.3
        
        # 日期范围权重
        if 'start_date' in result['query_params']:
            score += 0.3
        total_weight += 0.3
        
        # 分类/优先级/状态权重
        if any(key in result['query_params'] for key in ['category', 'priority', 'status']):
            score += 0.2
        total_weight += 0.2
        
        # 关键词权重
        if 'keyword' in result['query_params']:
            score += 0.1
        total_weight += 0.1
        
        # 时间范围权重
        if 'start_time' in result['query_params']:
            score += 0.1
        total_weight += 0.1
        
        return score / total_weight if total_weight > 0 else 0.0
    
    def format_query_response(self, query_result: Dict[str, Any], schedules: List[Dict]) -> Dict[str, Any]:
        """格式化查询响应"""
        response = {
            'success': True,
            'query_interpretation': {
                'original_query': query_result['original_query'],
                'detected_intents': query_result['intents'],
                'confidence': query_result['confidence'],
                'parsed_parameters': query_result['query_params']
            },
            'schedules': schedules,
            'total_count': len(schedules),
            'summary': self._generate_summary(schedules, query_result)
        }
        
        return response
    
    def _generate_summary(self, schedules: List[Dict], query_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成查询摘要"""
        if not schedules:
            return {
                'message': '未找到符合条件的日程',
                'suggestion': '请尝试调整查询条件'
            }
        
        # 统计信息
        total_schedules = len(schedules)
        
        # 分类统计
        category_stats = {}
        for schedule in schedules:
            category = schedule.get('category', 'unknown')
            category_stats[category] = category_stats.get(category, 0) + 1
        
        # 优先级统计
        priority_stats = {}
        for schedule in schedules:
            priority = schedule.get('priority', 'normal')
            priority_stats[priority] = priority_stats.get(priority, 0) + 1
        
        # 生成摘要消息
        summary_parts = []
        
        if 'today' in query_result['intents']:
            summary_parts.append(f"今天共有{total_schedules}个日程")
        elif 'tomorrow' in query_result['intents']:
            summary_parts.append(f"明天共有{total_schedules}个日程")
        elif 'week' in query_result['intents']:
            summary_parts.append(f"本周共有{total_schedules}个日程")
        else:
            summary_parts.append(f"找到{total_schedules}个相关日程")
        
        # 添加分类信息
        if category_stats:
            main_category = max(category_stats.items(), key=lambda x: x[1])
            summary_parts.append(f"其中{main_category[0]}类日程最多，有{main_category[1]}个")
        
        # 添加时间建议
        if total_schedules > 3:
            summary_parts.append("日程较多，建议合理安排时间")
        
        return {
            'message': '，'.join(summary_parts),
            'category_stats': category_stats,
            'priority_stats': priority_stats,
            'total_schedules': total_schedules
        }


# 全局查询引擎实例
query_engine = QueryEngine()