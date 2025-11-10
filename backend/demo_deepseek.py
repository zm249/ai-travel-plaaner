#!/usr/bin/env python3
"""
DeepSeek API 集成演示脚本
展示如何使用 DeepSeek API 生成旅行规划
"""

import asyncio
import os
from services.ai_service import AIService

async def demo_deepseek_integration():
    """演示 DeepSeek API 集成功能"""
    
    print("🚀 DeepSeek API 集成演示")
    print("=" * 50)
    
    # 测试不同的 API 类型
    api_types = ["deepseek", "openai", "claude", "mock"]
    
    for api_type in api_types:
        print(f"\n🔄 测试 {api_type.upper()} API...")
        
        # 设置环境变量
        os.environ["AI_API_TYPE"] = api_type
        
        # 如果没有设置 API 密钥，使用模拟密钥进行测试
        if api_type == "deepseek" and not os.getenv("DEEPSEEK_API_KEY"):
            os.environ["DEEPSEEK_API_KEY"] = "demo-key-for-testing"
        elif api_type == "openai" and not os.getenv("OPENAI_API_KEY"):
            os.environ["OPENAI_API_KEY"] = "demo-key-for-testing"
        elif api_type == "claude" and not os.getenv("CLAUDE_API_KEY"):
            os.environ["CLAUDE_API_KEY"] = "demo-key-for-testing"
        
        try:
            # 初始化 AI 服务
            ai_service = AIService()
            
            # 生成旅行规划
            result = await ai_service.generate_itinerary(
                destination="杭州",
                duration=3,
                budget=3000,
                travelers=2,
                preferences="自然风光，文化体验，美食探索"
            )
            
            print(f"✅ {api_type.upper()} 成功!")
            print(f"📍 目的地: {result['destination']}")
            print(f"💰 总费用: ¥{result['total_estimated_cost']}")
            print(f"📅 天数: {result['duration']}")
            print(f"👥 人数: {result['travelers']}")
            print(f"🎯 偏好: {result['preferences']}")
            
            # 显示部分行程
            if result['itinerary']:
                first_day = result['itinerary'][0]
                print(f"📋 第一天活动数: {len(first_day.get('activities', []))}")
                if first_day.get('activities'):
                    first_activity = first_day['activities'][0]
                    print(f"🕘 第一个活动: {first_activity['time']} - {first_activity['activity']}")
            
            print(f"💡 贴士数量: {len(result.get('tips', []))}")
            
        except Exception as e:
            print(f"❌ {api_type.upper()} 失败: {str(e)}")
        
        # 清理环境变量
        if api_type == "deepseek":
            os.environ.pop("DEEPSEEK_API_KEY", None)
        elif api_type == "openai":
            os.environ.pop("OPENAI_API_KEY", None)
        elif api_type == "claude":
            os.environ.pop("CLAUDE_API_KEY", None)
    
    print("\n" + "=" * 50)
    print("✨ 演示完成!")
    print("\n💡 使用说明:")
    print("1. 设置 AI_API_TYPE=deepseek 启用 DeepSeek API")
    print("2. 设置 DEEPSEEK_API_KEY=你的API密钥")
    print("3. 支持模型: deepseek-chat, deepseek-coder")
    print("4. 如遇问题，系统会自动回退到模拟数据")

if __name__ == "__main__":
    asyncio.run(demo_deepseek_integration())