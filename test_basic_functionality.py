#!/usr/bin/env python3
"""
基础功能测试脚本
Basic functionality test script
"""

import sys
import os

# 添加项目路径
sys.path.append('.')

def test_basic_functions():
    """测试基础功能"""
    print("=" * 50)
    print("🧪 开始测试智能日程管理MCP工具基础功能")
    print("=" * 50)
    
    try:
        from main import (
            smart_create_schedule, get_schedules, get_schedule_by_id,
            update_schedule, delete_schedule, search_schedules,
            get_today_schedules, get_week_schedules, check_schedule_conflicts
        )
        print("✅ MCP工具导入成功")
    except Exception as e:
        print(f"❌ MCP工具导入失败: {e}")
        return False
    
    # 测试1: 创建日程
    print("\n📝 测试1: 创建日程")
    result = smart_create_schedule(
        title="团队周会",
        start_time="2024-12-15T09:00:00",
        end_time="2024-12-15T10:00:00",
        description="每周团队例会",
        location_name="会议室A",
        priority="high",
        category="meeting",
        tags=["团队", "会议", "周会"]
    )
    
    if result.get("success"):
        schedule_id = result["schedule"]["id"]
        print(f"✅ 日程创建成功，ID: {schedule_id}")
    else:
        print(f"❌ 日程创建失败: {result.get('message')}")
        return False
    
    # 测试2: 查询日程列表
    print("\n📋 测试2: 查询日程列表")
    result = get_schedules(limit=5)
    if result.get("success"):
        print(f"✅ 查询成功，共找到 {len(result['schedules'])} 个日程")
    else:
        print(f"❌ 查询失败: {result.get('message')}")
    
    # 测试3: 根据ID获取日程
    print("\n🔍 测试3: 根据ID获取日程")
    result = get_schedule_by_id(schedule_id)
    if result.get("success"):
        schedule = result["schedule"]
        print(f"✅ 获取成功: {schedule['title']} - {schedule['description']}")
    else:
        print(f"❌ 获取失败: {result.get('message')}")
    
    # 测试4: 更新日程
    print("\n✏️ 测试4: 更新日程")
    result = update_schedule(
        schedule_id=schedule_id,
        description="更新后的每周团队例会",
        priority="urgent"
    )
    if result.get("success"):
        print("✅ 日程更新成功")
    else:
        print(f"❌ 日程更新失败: {result.get('message')}")
    
    # 测试5: 搜索日程
    print("\n🔎 测试5: 搜索日程")
    result = search_schedules(keyword="团队", limit=10)
    if result.get("success"):
        print(f"✅ 搜索成功，找到 {len(result['schedules'])} 个相关日程")
    else:
        print(f"❌ 搜索失败: {result.get('message')}")
    
    # 测试6: 获取今天日程
    print("\n📅 测试6: 获取今天日程")
    result = get_today_schedules()
    if result.get("success"):
        print(f"✅ 获取今天日程成功，共 {len(result['schedules'])} 个日程")
    else:
        print(f"❌ 获取今天日程失败: {result.get('message')}")
    
    # 测试7: 获取本周日程
    print("\n📆 测试7: 获取本周日程")
    result = get_week_schedules()
    if result.get("success"):
        print(f"✅ 获取本周日程成功，共 {len(result['schedules'])} 个日程")
        if "week_info" in result:
            week_info = result["week_info"]
            print(f"   📊 周信息: 第{week_info['week_number']}周 ({week_info['start_date']} 到 {week_info['end_date']})")
    else:
        print(f"❌ 获取本周日程失败: {result.get('message')}")
    
    # 测试8: 检查时间冲突
    print("\n⚠️ 测试8: 检查时间冲突")
    result = check_schedule_conflicts(
        start_time="2024-12-15T09:30:00",
        end_time="2024-12-15T10:30:00"
    )
    if result.get("success"):
        if result.get("has_conflict"):
            print(f"✅ 冲突检测成功，发现 {len(result['conflicts'])} 个冲突")
        else:
            print("✅ 冲突检测成功，无冲突")
    else:
        print(f"❌ 冲突检测失败: {result.get('message')}")
    
    # 测试9: 删除日程
    print("\n🗑️ 测试9: 删除日程")
    result = delete_schedule(schedule_id)
    if result.get("success"):
        print("✅ 日程删除成功")
    else:
        print(f"❌ 日程删除失败: {result.get('message')}")
    
    print("\n" + "=" * 50)
    print("🎉 基础功能测试完成！")
    print("=" * 50)
    return True


def test_database_operations():
    """测试数据库操作"""
    print("\n💾 测试数据库操作")
    
    try:
        from src.database import db_manager
        
        # 测试数据库连接
        result = db_manager.execute_query("SELECT COUNT(*) as count FROM schedules")
        print(f"✅ 数据库连接正常，当前日程数量: {result[0]['count']}")
        
        # 测试数据库统计
        result = db_manager.execute_query("""
            SELECT 
                COUNT(*) as total_schedules,
                COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_schedules,
                COUNT(CASE WHEN category = 'work' THEN 1 END) as work_schedules
            FROM schedules
        """)
        
        if result:
            stats = result[0]
            print(f"📊 数据库统计:")
            print(f"   总日程数: {stats['total_schedules']}")
            print(f"   已完成: {stats['completed_schedules']}")
            print(f"   工作日程: {stats['work_schedules']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据库操作失败: {e}")
        return False


if __name__ == "__main__":
    success = True
    
    success &= test_basic_functions()
    success &= test_database_operations()
    
    if success:
        print("\n🎊 所有测试通过！智能日程管理MCP工具基础功能正常")
        sys.exit(0)
    else:
        print("\n💥 部分测试失败，请检查错误信息")
        sys.exit(1)