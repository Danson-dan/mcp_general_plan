#!/usr/bin/env python3
"""
MCP客户端测试脚本
MCP Client Test Script
"""

import asyncio
import json
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test_mcp_connection():
    """测试MCP连接和工具调用"""
    print("🔌 正在连接到MCP服务器...")
    
    # 配置服务器参数
    server_params = StdioServerParameters(
        command="python",
        args=["main.py"],
        env=None
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # 初始化会话
            await session.initialize()
            print("✅ MCP连接成功！")
            
            # 获取可用工具列表
            result = await session.list_tools()
            print(f"\n🛠️ 可用工具数量: {len(result.tools)}")
            print("\n📋 可用工具列表:")
            for tool in result.tools:
                print(f"  - {tool.name}: {tool.description[:80]}...")
            
            # 测试创建日程工具
            print("\n📝 测试创建日程...")
            try:
                import datetime
                tomorrow = datetime.datetime.now() + datetime.timedelta(days=1)
                tomorrow_str = tomorrow.strftime("%Y-%m-%d")
                
                result = await session.call_tool(
                    "smart_create_schedule",
                    {
                        "title": "MCP测试会议",
                        "start_time": f"{tomorrow_str}T14:00:00",
                        "end_time": f"{tomorrow_str}T15:00:00",
                        "description": "通过MCP客户端创建的测试日程",
                        "category": "work",
                        "priority": "high",
                        "tags": ["MCP", "测试"]
                    }
                )
                
                if result.content:
                    schedule_data = json.loads(result.content[0].text)
                    if schedule_data.get("success"):
                        schedule_id = schedule_data["schedule"]["id"]
                        print(f"✅ 日程创建成功！ID: {schedule_id}")
                        
                        # 测试查询工具
                        print("\n📋 测试查询日程...")
                        query_result = await session.call_tool("get_schedules", {"limit": 5})
                        if query_result.content:
                            schedules = json.loads(query_result.content[0].text)
                            if schedules.get("success"):
                                print(f"✅ 查询成功！共找到 {len(schedules['schedules'])} 个日程")
                            else:
                                print(f"❌ 查询失败: {schedules.get('message')}")
                        
                        # 测试根据ID获取日程
                        print(f"\n🔍 测试获取日程详情 (ID: {schedule_id})...")
                        detail_result = await session.call_tool(
                            "get_schedule_by_id", 
                            {"schedule_id": schedule_id}
                        )
                        if detail_result.content:
                            detail = json.loads(detail_result.content[0].text)
                            if detail.get("success"):
                                schedule = detail["schedule"]
                                print(f"✅ 获取成功: {schedule['title']}")
                            else:
                                print(f"❌ 获取失败: {detail.get('message')}")
                        
                    else:
                        print(f"❌ 日程创建失败: {schedule_data.get('message')}")
                else:
                    print("❌ 创建日程返回空结果")
                    
            except Exception as e:
                print(f"❌ 测试工具调用失败: {e}")
            
            # 测试其他工具
            print("\n🔍 测试搜索功能...")
            try:
                search_result = await session.call_tool(
                    "search_schedules", 
                    {"keyword": "测试", "limit": 10}
                )
                if search_result.content:
                    search_data = json.loads(search_result.content[0].text)
                    if search_data.get("success"):
                        print(f"✅ 搜索成功！找到 {len(search_data['schedules'])} 个相关日程")
                    else:
                        print(f"❌ 搜索失败: {search_data.get('message')}")
            except Exception as e:
                print(f"❌ 搜索测试失败: {e}")
            
            print("\n🎯 测试今日日程...")
            try:
                today_result = await session.call_tool("get_today_schedules")
                if today_result.content:
                    today_data = json.loads(today_result.content[0].text)
                    if today_data.get("success"):
                        print(f"✅ 今日日程查询成功！共 {len(today_data['schedules'])} 个日程")
                    else:
                        print(f"❌ 今日日程查询失败: {today_data.get('message')}")
            except Exception as e:
                print(f"❌ 今日日程测试失败: {e}")
            
            print("\n🎉 MCP工具测试完成！")


def main():
    """主函数"""
    print("=" * 60)
    print("🧪 智能日程管理MCP工具客户端测试")
    print("=" * 60)
    
    try:
        asyncio.run(test_mcp_connection())
    except KeyboardInterrupt:
        print("\n⏹️ 测试中断")
    except Exception as e:
        print(f"\n💥 测试失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()