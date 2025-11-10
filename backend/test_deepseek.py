#!/usr/bin/env python3
"""
DeepSeek API 测试脚本
用于验证 DeepSeek API 集成是否正常工作
"""

import asyncio
import os
import sys
from dotenv import load_dotenv
from services.ai_service import AIService

# 加载环境变量
load_dotenv()

async def test_deepseek_api():
    """测试 DeepSeek API 调用"""
    print("🚀 开始测试 DeepSeek API...")
    
    # 确保配置了 DeepSeek
    os.environ['AI_API_TYPE'] = 'deepseek'
    
    # 检查 API Key
    api_key = os.getenv('DEEPSEEK_API_KEY') or os.getenv('AI_API_KEY')
    if not api_key:
        print("❌ 错误: 未找到 DeepSeek API Key")
        print("请在 .env 文件中设置 DEEPSEEK_API_KEY 或 AI_API_KEY")
        return
    
    print(f"✅ 找到 API Key: {api_key[:10]}...")
    
    try:
        # 创建 AI 服务实例
        ai_service = AIService()
        
        # 测试参数
        test_params = {
            'destination': '北京',
            'duration': 3,
            'budget': 3000,
            'travelers': 2,
            'preferences': '文化古迹，美食体验'
        }
        
        print(f"📝 测试参数: {test_params}")
        
        # 调用 API
        print("⏳ 正在调用 DeepSeek API...")
        result = await ai_service.generate_itinerary(**test_params)
        
        # 验证结果
        print("✅ API 调用成功!")
        print(f"📍 目的地: {result.get('destination')}")
        print(f"💰 预估总费用: ¥{result.get('total_estimated_cost')}")
        print(f"📅 行程天数: {len(result.get('itinerary', []))}")
        
        # 显示第一天行程
        if result.get('itinerary'):
            first_day = result['itinerary'][0]
            print(f"\n📅 第1天安排:")
            for activity in first_day.get('activities', []):
                print(f"  {activity['time']} - {activity['activity']}: {activity['description'][:50]}...")
        
        # 显示旅行贴士
        if result.get('tips'):
            print(f"\n💡 旅行贴士:")
            for tip in result['tips'][:3]:  # 只显示前3条
                print(f"  • {tip}")
        
        print("\n🎉 测试完成! DeepSeek API 集成成功!")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_comparison():
    """对比不同 API 的效果"""
    print("\n" + "="*50)
    print("🔍 对比测试: DeepSeek vs OpenAI vs 模拟数据")
    print("="*50)
    
    test_params = {
        'destination': '杭州',
        'duration': 2,
        'budget': 2000,
        'travelers': 1,
        'preferences': '自然风光，轻松休闲'
    }
    
    api_types = ['deepseek', 'openai', 'mock']
    
    for api_type in api_types:
        print(f"\n🔄 测试 {api_type.upper()}...")
        
        # 设置 API 类型
        if api_type == 'mock':
            # 模拟无 API Key 的情况
            os.environ['AI_API_TYPE'] = 'openai'
            original_key = os.environ.get('AI_API_KEY')
            os.environ['AI_API_KEY'] = ''
        else:
            os.environ['AI_API_TYPE'] = api_type
        
        try:
            ai_service = AIService()
            result = await ai_service.generate_itinerary(**test_params)
            
            print(f"✅ {api_type.upper()} 成功")
            print(f"  💰 总费用: ¥{result.get('total_estimated_cost')}")
            print(f"  📍 住宿建议: {result.get('accommodation', 'N/A')[:50]}...")
            
        except Exception as e:
            print(f"❌ {api_type.upper()} 失败: {str(e)}")
        
        finally:
            # 恢复 API Key
            if api_type == 'mock' and original_key:
                os.environ['AI_API_KEY'] = original_key

if __name__ == "__main__":
    print("🎯 DeepSeek API 集成测试")
    print("="*50)
    
    # 运行基础测试
    success = asyncio.run(test_deepseek_api())
    
    if success:
        # 运行对比测试
        asyncio.run(test_comparison())
        
        print("\n✨ 所有测试完成!")
        print("💡 提示: 要在生产环境使用 DeepSeek，请确保:")
        print("   1. 在 .env 文件中设置 AI_API_TYPE=deepseek")
        print("   2. 设置 DEEPSEEK_API_KEY 或 AI_API_KEY")
        print("   3. 重启后端服务")
    else:
        print("\n❌ 测试失败，请检查配置")
        sys.exit(1)