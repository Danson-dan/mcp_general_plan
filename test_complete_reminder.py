#!/usr/bin/env python3
"""
完整测试提醒功能
Complete reminder functionality test
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from main import natural_create_schedule
from datetime import datetime, timedelta
import sqlite3

def test_complete_reminder():
    """完整测试提醒功能"""
    
    print("🧪 完整测试提醒功能...")
    print(f"当前系统时间: {datetime.now()}")
    print()
    
    # 测试：创建一个有提醒的日程
    test_input = "下周三上午10点开会，提前5分钟提醒我"
    print(f"📝 测试输入: {test_input}")
    
    result = natural_create_schedule(test_input)
    
    if result.get('success'):
        created_schedules = result.get('created_schedules', [])
        if created_schedules:
            schedule_id = created_schedules[0].get('schedule_id')
            print(f"✅ 日程创建成功，ID: {schedule_id}")
            
            # 检查提醒是否被创建
            conn = sqlite3.connect('schedules.db')
            cursor = conn.cursor()
            
            cursor.execute('SELECT id, schedule_id, remind_at, remind_type, is_sent FROM reminders WHERE schedule_id = ?', (schedule_id,))
            reminders = cursor.fetchall()
            
            print(f"📅 提醒数量: {len(reminders)}")
            for reminder in reminders:
                print(f"  提醒ID: {reminder[0]}")
                print(f"  日程ID: {reminder[1]}")
                print(f"  提醒时间: {reminder[2]}")
                print(f"  提醒类型: {reminder[3]}")
                print(f"  已发送: {reminder[4]}")
            
            conn.close()
            
            if reminders:
                print("✅ 提醒创建成功！")
                return True
            else:
                print("❌ 提醒创建失败！")
                return False
        else:
            print("❌ 没有创建任何日程")
            return False
    else:
        print(f"❌ 创建失败: {result.get('message')}")
        return False

if __name__ == "__main__":
    success = test_complete_reminder()
    print(f"\n{'🎉 测试成功！' if success else '❌ 测试失败！'}")
    sys.exit(0 if success else 1)