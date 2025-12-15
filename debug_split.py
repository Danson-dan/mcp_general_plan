#!/usr/bin/env python3
"""调试文本分割问题"""

import sys
sys.path.append('/Users/danson/Desktop/test-code/xiaozhiV2/mcp_server/github/mcp_general_plan')

from main import _extract_multiple_schedules

def debug_text_splitting():
    # 测试完整的分割逻辑
    full_text = '明天上午9点我有个会议，中午12点需要和客户吃饭，11点开需求讨论会，下午3点去火车站接客户 6点 半生缘吃饭 9点送客户去酒店，下周出差去海口'
    
    print('=== 调试文本分割问题 ===')
    print(f'完整输入: {full_text}')
    print()
    
    # 测试按逗号分割
    segments_comma = full_text.split('，')
    print('1. 按逗号分割:')
    for i, segment in enumerate(segments_comma, 1):
        print(f'   {i}. "{segment.strip()}"')
    print()
    
    # 测试当前的正则表达式分割
    import re
    segments_regex = re.split(r'[,，;；、\s]+', full_text)
    print('2. 按正则表达式分割:')
    for i, segment in enumerate(segments_regex, 1):
        segment = segment.strip()
        if segment:
            print(f'   {i}. "{segment}"')
    print()
    
    # 测试每个片段的解析
    print('3. 逐个片段解析结果:')
    from src.ai.nlp_engine import nlp_engine
    
    for i, segment in enumerate(segments_regex, 1):
        segment = segment.strip()
        if not segment:
            continue
            
        print(f'   片段{i}: "{segment}"')
        
        nlp_result = nlp_engine.parse_schedule_request(segment)
        print(f'   置信度: {nlp_result["confidence"]:.2f}')
        print(f'   标题: {nlp_result["title"]}')
        print(f'   时间: {nlp_result["start_time"]}')
        print(f'   地点: {nlp_result["location"]}')
        
        # 检查时间模式匹配
        time_patterns = [
            r'(\d{1,2})点(\d{1,2})?([上午|下午|晚上|中午|凌晨])?',
            r'上午(\d{1,2})点',
            r'下午(\d{1,2})点', 
            r'晚上(\d{1,2})点',
            r'中午(\d{1,2})点',
            r'(\d{1,2})\:(\d{1,2})([上午|下午|晚上|中午|凌晨])?',
        ]
        has_time = any(re.search(pattern, segment) for pattern in time_patterns)
        print(f'   包含时间模式: {has_time}')
        
        # 检查事件关键词
        has_event = any(keyword in segment for keyword in ['会议', '吃饭', '出差', '开会', '讨论', '约会'])
        print(f'   包含事件关键词: {has_event}')
        print()
    
    # 测试完整的提取结果
    print('4. 完整提取结果:')
    schedules = _extract_multiple_schedules(full_text)
    print(f'   提取到的日程数量: {len(schedules)}')
    
    for i, schedule in enumerate(schedules, 1):
        print(f'   {i}. 标题: {schedule["title"]}')
        print(f'      时间: {schedule["start_time"]}')
        print(f'      地点: {schedule["location"]}')
        print(f'      需要澄清: {schedule.get("requires_clarification", False)}')
        print()

if __name__ == "__main__":
    debug_text_splitting()