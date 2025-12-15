#!/usr/bin/env python3
"""专门测试6点半问题"""

import sys
sys.path.append('/Users/danson/Desktop/test-code/xiaozhiV2/mcp_server/github/mcp_general_plan')

from src.ai.nlp_engine import nlp_engine

def test_6half():
    # 测试"6点半生缘吃饭"
    text = "6点半生缘吃饭"
    print(f'测试文本: {text}')
    
    # 直接测试NLP解析
    result = nlp_engine.parse_schedule_request(text)
    print(f'NLP结果:')
    print(f'  置信度: {result["confidence"]:.2f}')
    print(f'  标题: {result["title"]}')
    print(f'  时间: {result["start_time"]}')
    print(f'  地点: {result["location"]}')
    print()
    
    # 测试"6点 半生缘吃饭"
    text2 = "6点 半生缘吃饭"
    print(f'测试文本: {text2}')
    result2 = nlp_engine.parse_schedule_request(text2)
    print(f'NLP结果:')
    print(f'  置信度: {result2["confidence"]:.2f}')
    print(f'  标题: {result2["title"]}')
    print(f'  时间: {result2["start_time"]}')
    print(f'  地点: {result2["location"]}')
    print()
    
    # 测试"下午3点去火车站接客户 6点半生缘吃饭 9点送客户去酒店"
    text3 = "下午3点去火车站接客户 6点半生缘吃饭 9点送客户去酒店"
    print(f'测试文本: {text3}')
    result3 = nlp_engine.parse_schedule_request(text3)
    print(f'NLP结果:')
    print(f'  置信度: {result3["confidence"]:.2f}')
    print(f'  标题: {result3["title"]}')
    print(f'  时间: {result3["start_time"]}')
    print(f'  地点: {result3["location"]}')

if __name__ == "__main__":
    test_6half()