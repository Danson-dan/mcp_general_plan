#!/usr/bin/env python3
"""
修复提醒功能测试
Fixed reminder functionality test
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from main import natural_create_schedule
from datetime import datetime, timedelta
import sqlite3

def test_reminder_with_unique_time():
    """使用唯一时间测试提醒功能"""
    
    print("🧪 使用唯一时间测试提醒功能...")
    print(f"当前系统时间: {datetime.now()}")
    print()
    
    # 使用明天的下午3点（避免冲突）
    tomorrow = datetime.now() + timedelta(days=1)
    date_str = tomorrow.strftime("%Y-%m-%d")
    time_str = f"{date_str} 下午3点"
    
    # 测试输入
    test_input = f"{time_str}开会，提前5分钟提醒我"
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
            
            # 也检查日程表
            cursor.execute('SELECT title, start_time, end_time FROM schedules WHERE id = ?', (schedule_id,))
            schedule = cursor.fetchone()
            if schedule:
                print(f"📆 日程详情:")
                print(f"  标题: {schedule[0]}")
                print(f"  开始时间: {schedule[1]}")
                print(f"  结束时间: {schedule[2]}")
            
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
        print(f"失败的日程: {result.get('failed_schedules', [])}")
        return False

if __name__ == "__main__":
    success = test_reminder_with_unique_time()
    print(f"\n{'🎉 测试成功！' if success else '❌ 测试失败！'}")
    sys.exit(0 if success else 1)