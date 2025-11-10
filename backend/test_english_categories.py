#!/usr/bin/env python3
"""
测试费用API的英文分类支持
"""
import requests
import json
from datetime import datetime

# API基础配置
BASE_URL = "http://localhost:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/auth/login"
CREATE_EXPENSE_ENDPOINT = f"{BASE_URL}/api/itineraries/7/expenses"

# 测试用户凭证
TEST_USER = {
    "username": "testuser",
    "password": "testpassword123"
}

def login():
    """用户登录获取token"""
    try:
        response = requests.post(LOGIN_ENDPOINT, json=TEST_USER)
        if response.status_code == 200:
            data = response.json()
            return data.get("access_token")
        else:
            print(f"登录失败: {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print(f"登录请求异常: {e}")
        return None

def test_english_categories(token):
    """测试英文分类"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 测试不同的英文分类
    test_cases = [
        {
            "title": "地铁票",
            "amount": 12.5,
            "category": "FOOD",  # 英文分类
            "expense_date": "2024-01-15",
            "description": "午餐费用"
        },
        {
            "title": "酒店住宿",
            "amount": 200,
            "category": "ACCOMMODATION",  # 英文分类
            "expense_date": "2024-01-15",
            "description": "酒店费用"
        },
        {
            "title": "景点门票",
            "amount": 50,
            "category": "ATTRACTION",  # 英文分类
            "expense_date": "2024-01-15",
            "description": "景点门票"
        },
        {
            "title": "购物",
            "amount": 100,
            "category": "SHOPPING",  # 英文分类
            "expense_date": "2024-01-15",
            "description": "纪念品"
        }
    ]
    
    print("测试英文分类映射...")
    
    for i, test_case in enumerate(test_cases):
        print(f"\n--- 测试用例 {i+1}: {test_case['category']} ---")
        
        try:
            response = requests.post(CREATE_EXPENSE_ENDPOINT, json=test_case, headers=headers)
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 成功创建费用记录")
                print(f"   英文分类: {test_case['category']}")
                print(f"   映射结果: {result['category']}")
                print(f"   费用ID: {result['id']}")
            else:
                print(f"❌ 请求失败: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   错误详情: {error_data}")
                except:
                    print(f"   响应内容: {response.text}")
                    
        except Exception as e:
            print(f"❌ 请求异常: {e}")

def test_chinese_categories(token):
    """测试中文分类（对比测试）"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    test_case = {
        "title": "出租车",
        "amount": 25,
        "category": "交通",  # 中文分类
        "expense_date": "2024-01-15",
        "description": "机场到酒店"
    }
    
    print(f"\n--- 中文分类对比测试 ---")
    
    try:
        response = requests.post(CREATE_EXPENSE_ENDPOINT, json=test_case, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 中文分类正常工作")
            print(f"   分类: {result['category']}")
            print(f"   费用ID: {result['id']}")
        else:
            print(f"❌ 中文分类测试失败: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")

def main():
    """主函数"""
    print("开始测试费用API的英文分类支持...")
    print(f"API地址: {BASE_URL}")
    print(f"测试时间: {datetime.now()}")
    
    # 1. 登录获取token
    print("\n--- 步骤1: 用户登录 ---")
    token = login()
    
    if not token:
        print("❌ 登录失败，无法继续测试")
        return
    
    print(f"✅ 登录成功，获取到token")
    
    # 2. 测试英文分类
    print("\n--- 步骤2: 测试英文分类映射 ---")
    test_english_categories(token)
    
    # 3. 测试中文分类（对比）
    print("\n--- 步骤3: 中文分类对比测试 ---")
    test_chinese_categories(token)
    
    print(f"\n--- 测试完成 ---")

if __name__ == "__main__":
    main()