#!/usr/bin/env python3
"""测试新的分割逻辑"""

import sys
sys.path.append('/Users/danson/Desktop/test-code/xiaozhiV2/mcp_server/github/mcp_general_plan')

from main import _extract_multiple_schedules

def test_new_splitting():
    print("=== 测试新的智能分割逻辑 ===")
    
    full_text = '明天上午9点我有个会议，中午12点需要和客户吃饭，11点开需求讨论会，下午3点去火车站接客户 6点 半生缘吃饭 9点送客户去酒店，下周出差去海口'
    print(f'输入: {full_text}')
    print()
    
    # 使用新的分割逻辑
    schedules = _extract_multiple_schedules(full_text)
    
    print(f'提取到的日程数量: {len(schedules)}')
    print()
    
    for i, schedule in enumerate(schedules, 1):
        print(f'{i}. 标题: {schedule["title"]}')
        print(f'   时间: {schedule["start_time"]}')
        print(f'   地点: {schedule["location"]}')
        print(f'   需要澄清: {schedule.get("requires_clarification", False)}')
        if schedule.get("requires_clarification"):
            print(f'   澄清问题: {schedule.get("clarification_question")}')
        print()

if __name__ == "__main__":
    test_new_splitting()