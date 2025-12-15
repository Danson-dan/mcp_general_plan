"""
智能时间解析工具
Intelligent Time Parser Utility
"""

import re
from datetime import datetime, timedelta, time
from typing import Optional, Tuple, Dict, Any


class SmartTimeParser:
    """智能时间解析器"""
    
    def __init__(self):
        # 时间相关词汇映射
        self.time_patterns = {
            # 相对时间
            '今天': 0,
            '明天': 1,
            '后天': 2,
            '大后天': 3,
            '昨天': -1,
            '前天': -2,
            
            # 周相关时间
            '本周': 'this_week',
            '下周': 'next_week', 
            '上周': 'last_week',
            '这周': 'this_week',
            '下个周': 'next_week',
            '上个周': 'last_week',
            
            # 星期相关
            '周一': 1, '星期一': 1, '礼拜一': 1,
            '周二': 2, '星期二': 2, '礼拜二': 2,
            '周三': 3, '星期三': 3, '礼拜三': 3,
            '周四': 4, '星期四': 4, '礼拜四': 4,
            '周五': 5, '星期五': 5, '礼拜五': 5,
            '周六': 6, '星期六': 6, '礼拜六': 6,
            '周日': 0, '星期日': 0, '礼拜日': 0,
            '周天': 0, '星期天': 0, '礼拜天': 0,
            
            # 上午时间
            '上午': 'AM',
            '早上': 'AM', 
            '早晨': 'AM',
            '清晨': 'AM',
            '清晨': 'AM',
            
            # 下午时间
            '下午': 'PM',
            '中午': 'PM',
            '午后': 'PM',
            
            # 晚上时间
            '晚上': 'PM',
            '夜间': 'PM',
            '夜': 'PM',
            '傍晚': 'PM',
            
            # 数字时间映射
            '一点': '1点',
            '两点': '2点',
            '三点': '3点',
            '四点': '4点',
            '五点': '5点',
            '六点': '6点',
            '七点': '7点',
            '八点': '8点',
            '九点': '9点',
            '十点': '10点',
            '十一点': '11点',
            '十二点': '12点',
        }
        
        # 数字映射
        self.number_mapping = {
            '一': '1', '二': '2', '三': '3', '四': '4', '五': '5',
            '六': '6', '七': '7', '八': '8', '九': '9', '十': '10',
            '十一': '11', '十二': '12', '零': '0', '半': '30'
        }
    
    def parse_natural_time(self, text: str) -> Optional[Dict[str, Any]]:
        """
        解析自然语言时间描述
        
        Args:
            text: 自然语言时间文本
            
        Returns:
            解析结果字典，包含 datetime 对象和置信度
        """
        text = text.strip()
        current_time = datetime.now()
        
        # 尝试多种解析模式
        
        # 模式0: "下周"或"下周一"等周时间表达
        result = self._parse_week_time_expression(text)
        if result:
            return result
            
        # 模式0.5: "6点半"这种表达
        result = self._parse_half_hour_time(text)
        if result:
            return result
            
        # 模式1: "明天上午10点"
        result = self._parse_relative_time_with_period(text)
        if result:
            return result
            
        # 模式2: "下午6点" (默认今天)
        result = self._parse_time_with_period(text)
        if result:
            return result
            
        # 模式3: "明天10点"
        result = self._parse_relative_simple_time(text)
        if result:
            return result
            
        # 模式4: ISO格式时间
        result = self._parse_iso_time(text)
        if result:
            return result
            
        return None
    
    def _parse_relative_time_with_period(self, text: str) -> Optional[Dict[str, Any]]:
        """解析"明天上午10点"这样的格式"""
        pattern = r'(今天|明天|后天|昨天|前天)?\s*(上午|下午|晚上|中午|夜里)?\s*(\d+|[一二三四五六七八九十]+)点(\d+|半)?'
        match = re.search(pattern, text)
        
        if not match:
            return None
            
        relative_day = match.group(1) or '今天'
        period = match.group(2)
        hour_str = match.group(3)
        minute_str = match.group(4)
        
        # 转换中文数字
        hour = self._convert_chinese_number(hour_str)
        if hour is None:
            return None
            
        # 处理分钟
        if minute_str == '半' or minute_str == '30':
            minute = 30
        elif minute_str and minute_str.isdigit():
            minute = int(minute_str)
        else:
            minute = 0
            
        # 调整12小时制
        if period in ['下午', '晚上', '中午', '夜里'] and hour < 12:
            hour += 12
        elif period in ['上午', '早上', '早晨'] and hour == 12:
            hour = 0
            
        # 计算日期
        base_date = datetime.now()
        if relative_day in self.time_patterns:
            days_offset = self.time_patterns[relative_day]
            target_date = base_date + timedelta(days=days_offset)
        else:
            target_date = base_date
            
        result_time = target_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        return {
            'datetime': result_time,
            'confidence': 0.9,
            'parse_type': 'relative_time_with_period'
        }
    
    def _parse_time_with_period(self, text: str) -> Optional[Dict[str, Any]]:
        """解析"下午6点"这样的格式"""
        pattern = r'(上午|下午|晚上|中午|夜里)\s*(\d+|[一二三四五六七八九十]+)点(\d+|半)?'
        match = re.search(pattern, text)
        
        if not match:
            return None
            
        period = match.group(1)
        hour_str = match.group(2)
        minute_str = match.group(3)
        
        # 转换中文数字
        hour = self._convert_chinese_number(hour_str)
        if hour is None:
            return None
            
        # 处理分钟
        if minute_str == '半' or minute_str == '30':
            minute = 30
        elif minute_str and minute_str.isdigit():
            minute = int(minute_str)
        else:
            minute = 0
            
        # 调整12小时制
        if period in ['下午', '晚上', '中午', '夜里'] and hour < 12:
            hour += 12
        elif period in ['上午', '早上', '早晨'] and hour == 12:
            hour = 0
            
        result_time = datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        return {
            'datetime': result_time,
            'confidence': 0.8,
            'parse_type': 'time_with_period'
        }
    
    def _parse_relative_simple_time(self, text: str) -> Optional[Dict[str, Any]]:
        """解析"明天10点"这样的格式"""
        pattern = r'(今天|明天|后天|昨天|前天)\s*(\d+|[一二三四五六七八九十]+)点(\d+|半)?'
        match = re.search(pattern, text)
        
        if not match:
            return None
            
        relative_day = match.group(1)
        hour_str = match.group(2)
        minute_str = match.group(3)
        
        # 转换中文数字
        hour = self._convert_chinese_number(hour_str)
        if hour is None:
            return None
            
        # 处理分钟
        if minute_str == '半' or minute_str == '30':
            minute = 30
        elif minute_str and minute_str.isdigit():
            minute = int(minute_str)
        else:
            minute = 0
            
        # 计算日期
        base_date = datetime.now()
        if relative_day in self.time_patterns:
            days_offset = self.time_patterns[relative_day]
            target_date = base_date + timedelta(days=days_offset)
        else:
            target_date = base_date
            
        result_time = target_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        return {
            'datetime': result_time,
            'confidence': 0.7,
            'parse_type': 'relative_simple_time'
        }
    
    def _parse_iso_time(self, text: str) -> Optional[Dict[str, Any]]:
        """解析ISO格式时间"""
        iso_patterns = [
            r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}',
            r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}',
            r'\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}',
        ]
        
        for pattern in iso_patterns:
            if re.search(pattern, text):
                try:
                    # 尝试不同的格式
                    formats = [
                        '%Y-%m-%dT%H:%M:%S',
                        '%Y-%m-%d %H:%M:%S',
                        '%Y/%m/%d %H:%M:%S',
                    ]
                    
                    for fmt in formats:
                        try:
                            result_time = datetime.strptime(text, fmt)
                            return {
                                'datetime': result_time,
                                'confidence': 1.0,
                                'parse_type': 'iso_time'
                            }
                        except ValueError:
                            continue
                except Exception:
                    continue
                    
        return None
    
    def _parse_week_time_expression(self, text: str) -> Optional[Dict[str, Any]]:
        """解析'下周'、'下周一'等周时间表达"""
        import calendar
        
        # 模式1: "下周出差" - 需要询问具体时间
        week_pattern = r'(本周|下周|上周|这周|下个周|上个周)'
        week_match = re.search(week_pattern, text)
        
        if week_match:
            week_expr = week_match.group(1)
            
            # 检查是否还有具体的星期几
            weekday_pattern = r'(周一|周二|周三|周四|周五|周六|周日|周天|星期一|星期二|星期三|星期四|星期五|星期六|星期日|星期天|礼拜一|礼拜二|礼拜三|礼拜四|礼拜五|礼拜六|礼拜日|礼拜天)'
            weekday_match = re.search(weekday_pattern, text)
            
            if weekday_match:
                # 有具体星期几，可以计算出具体日期
                weekday_name = weekday_match.group(1)
                weekday = self.time_patterns[weekday_name]
                
                current_date = datetime.now()
                current_weekday = current_date.weekday() + 1  # 转换为1-7 (周一到周日)
                if current_weekday == 7:  # 周日
                    current_weekday = 0
                    
                # 计算目标周
                if week_expr in ['下周', '下个周']:
                    week_offset = 7 - current_weekday + weekday
                elif week_expr in ['上周', '上个周']:
                    week_offset = -7 - current_weekday + weekday
                else:  # 本周
                    if weekday >= current_weekday:
                        week_offset = weekday - current_weekday
                    else:
                        week_offset = 7 - current_weekday + weekday
                
                target_date = current_date + timedelta(days=week_offset)
                
                # 默认设置为上午9点
                result_time = target_date.replace(hour=9, minute=0, second=0, microsecond=0)
                
                return {
                    'datetime': result_time,
                    'confidence': 0.85,
                    'parse_type': 'specific_weekday'
                }
            else:
                # 只有"下周"没有具体星期几，需要进一步询问
                return {
                    'datetime': None,
                    'confidence': 0.5,
                    'parse_type': 'week_only',
                    'requires_clarification': True,
                    'clarification_question': f'您想{week_expr}的哪一天？请告诉我具体的星期几。'
                }
        
        return None
    
    def _parse_half_hour_time(self, text: str) -> Optional[Dict[str, Any]]:
        """解析"6点半"、"3点半"这样的格式"""
        pattern = r'(\d+|[一二三四五六七八九十]+)点半'
        match = re.search(pattern, text)
        
        if not match:
            return None
        
        hour_str = match.group(1)
        hour = self._convert_chinese_number(hour_str)
        
        if hour is None:
            return None
        
        # 默认为今天，设置为指定小时的30分
        result_time = datetime.now().replace(hour=hour, minute=30, second=0, microsecond=0)
        
        return {
            'datetime': result_time,
            'confidence': 0.8,
            'parse_type': 'half_hour_time'
        }
    
    def _convert_chinese_number(self, num_str: str) -> Optional[int]:
        """转换中文数字为阿拉伯数字"""
        if num_str.isdigit():
            return int(num_str)
            
        # 处理复合数字
        for cn, ar in self.number_mapping.items():
            num_str = num_str.replace(cn, ar)
            
        try:
            return int(num_str)
        except ValueError:
            return None
    
    def parse_duration(self, text: str) -> Optional[int]:
        """解析持续时间，返回分钟数"""
        # 匹配 "2小时", "30分钟", "1个半小时" 等
        hour_match = re.search(r'(\d+)\s*小时', text)
        minute_match = re.search(r'(\d+)\s*分钟', text)
        
        total_minutes = 0
        if hour_match:
            total_minutes += int(hour_match.group(1)) * 60
        if minute_match:
            total_minutes += int(minute_match.group(1))
            
        # 处理"半小时"
        if '半小时' in text or '半个钟头' in text:
            total_minutes += 30
            
        return total_minutes if total_minutes > 0 else None


# 全局解析器实例
time_parser = SmartTimeParser()


def parse_time_description(text: str) -> Optional[datetime]:
    """
    解析时间描述的便捷函数
    
    Args:
        text: 时间描述文本
        
    Returns:
        解析出的datetime对象
    """
    result = time_parser.parse_natural_time(text)
    if result and result['confidence'] > 0.6:
        return result['datetime']
    return None


def parse_duration(text: str) -> Optional[int]:
    """
    解析持续时间的便捷函数
    
    Args:
        text: 持续时间文本
        
    Returns:
        持续时间（分钟）
    """
    return time_parser.parse_duration(text)


def fix_time_input(time_str: str) -> str:
    """
    修复时间输入格式，确保是有效的ISO格式
    
    Args:
        time_str: 原始时间字符串
        
    Returns:
        修复后的ISO格式字符串
    """
    # 如果已经是ISO格式，直接返回
    if re.match(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}', time_str):
        return time_str
    
    # 尝试解析自然语言
    parsed_time = parse_time_description(time_str)
    if parsed_time:
        return parsed_time.strftime('%Y-%m-%dT%H:%M:%S')
    
    # 如果无法解析，返回当前时间
    return datetime.now().strftime('%Y-%m-%dT%H:%M:%S')