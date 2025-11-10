#!/usr/bin/env python3
"""
验证 Qwen-Flash API 配置和集成状态
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def check_qwen_flash_config():
    """检查 Qwen-Flash 配置状态"""
    print("🔍 检查 Qwen-Flash API 配置...")
    print("=" * 50)
    
    # 检查 API 类型
    api_type = os.getenv('AI_API_TYPE', '未设置')
    print(f"✅ AI_API_TYPE: {api_type}")
    
    # 检查 Qwen-Flash 相关配置
    qwen_api_key = os.getenv('QWEN_API_KEY', '未设置')
    qwen_model = os.getenv('QWEN_MODEL', '未设置')
    qwen_api_base = os.getenv('QWEN_API_BASE', '未设置')
    
    print(f"✅ QWEN_API_KEY: {'已设置' if qwen_api_key != '未设置' and qwen_api_key != 'your_qwen_flash_api_key_here' else '未设置（需要替换为实际密钥）'}")
    print(f"✅ QWEN_MODEL: {qwen_model}")
    print(f"✅ QWEN_API_BASE: {qwen_api_base}")
    
    # 检查配置状态
    if api_type == 'qwen-flash':
        print("\n🎯 API 类型已正确设置为 qwen-flash")
        if qwen_api_key and qwen_api_key != 'your_qwen_flash_api_key_here':
            print("🔑 Qwen-Flash API 密钥已配置")
            return True
        else:
            print("⚠️  请替换 QWEN_API_KEY 为实际的 API 密钥")
            return False
    else:
        print(f"⚠️  API 类型未设置为 qwen-flash，当前为: {api_type}")
        return False

if __name__ == "__main__":
    is_configured = check_qwen_flash_config()
    if is_configured:
        print("\n✨ Qwen-Flash API 配置完成！可以开始使用 qwen-flash 生成行程规划。")
    else:
        print("\n📋 请完成上述配置后再使用 Qwen-Flash API。")