#!/usr/bin/env python3
"""
测试 Qwen-Flash API 集成
"""
import asyncio
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.ai_service import AIService

async def test_qwen_flash():
    """测试 Qwen-Flash API"""
    print("🚀 开始测试 Qwen-Flash API 集成...")
    print("=" * 60)
    
    # 创建 AI 服务实例
    ai_service = AIService()
    
    # 测试参数
    destination = "杭州"
    duration = 2
    budget = 2000
    travelers = 1
    preferences = "自然风光，轻松休闲"
    
    try:
        print(f"开始生成行程规划: 目的地={destination}, 天数={duration}, 预算={budget}, 人数={travelers}, 偏好={preferences}")
        
        # 生成行程
        result = await ai_service.generate_itinerary(
            destination=destination,
            duration=duration,
            budget=budget,
            travelers=travelers,
            preferences=preferences
        )
        
        print("✅ Qwen-Flash API 测试成功!")
        print(f"目的地: {result['destination']}")
        print(f"总费用: ¥{result['total_estimated_cost']}")
        print(f"行程天数: {result['duration']}天")
        print(f"住宿建议: {result['accommodation'][:100]}...")
        print(f"交通建议: {result['transportation'][:100]}...")
        print(f"当地美食: {result['local_cuisine'][:100]}...")
        print(f"天气信息: {result['weather_info'][:100]}...")
        
        print("\n📅 详细行程:")
        for day_data in result['itinerary']:
            print(f"\n第{day_data['day']}天:")
            for activity in day_data['activities']:
                print(f"  {activity['time']} - {activity['activity']} ({activity['location']})")
                print(f"    费用: ¥{activity['estimated_cost']} | 时长: {activity['duration']}")
                print(f"    描述: {activity['description'][:80]}...")
        
        print("\n💡 旅行贴士:")
        for tip in result['tips'][:3]:
            print(f"  • {tip}")
            
    except Exception as e:
        print(f"❌ Qwen-Flash API 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_qwen_flash())