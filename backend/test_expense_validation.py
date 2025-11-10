import requests
import json

# 测试创建费用记录的API - 测试错误数据格式
base_url = "http://localhost:8000"

# 首先登录获取token
login_data = {
    "username": "testuser123",
    "password": "testpassword123"
}

try:
    # 登录
    login_response = requests.post(f"{base_url}/api/login", json=login_data)
    print(f"登录响应: {login_response.status_code}")
    
    if login_response.status_code == 200:
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print(f"获取token成功: {token[:20]}...")
        
        # 测试1: 缺少必填字段
        print("\n=== 测试1: 缺少必填字段 ===")
        expense_data_invalid1 = {
            "amount": 100.50,
            "category": "交通",
            "description": "测试描述",
            "expense_date": "2024-01-15"
        }
        
        response1 = requests.post(
            f"{base_url}/api/itineraries/4/expenses",
            json=expense_data_invalid1,
            headers=headers
        )
        
        print(f"响应状态码: {response1.status_code}")
        print(f"响应内容: {response1.text}")
        
        # 测试2: 金额格式错误
        print("\n=== 测试2: 金额格式错误 ===")
        expense_data_invalid2 = {
            "title": "测试费用",
            "amount": "invalid_amount",
            "category": "交通",
            "description": "测试描述",
            "expense_date": "2024-01-15"
        }
        
        response2 = requests.post(
            f"{base_url}/api/itineraries/4/expenses",
            json=expense_data_invalid2,
            headers=headers
        )
        
        print(f"响应状态码: {response2.status_code}")
        print(f"响应内容: {response2.text}")
        
        # 测试3: 日期格式错误
        print("\n=== 测试3: 日期格式错误 ===")
        expense_data_invalid3 = {
            "title": "测试费用",
            "amount": 100.50,
            "category": "交通",
            "description": "测试描述",
            "expense_date": "invalid_date"
        }
        
        response3 = requests.post(
            f"{base_url}/api/itineraries/4/expenses",
            json=expense_data_invalid3,
            headers=headers
        )
        
        print(f"响应状态码: {response3.status_code}")
        print(f"响应内容: {response3.text}")
        
        # 测试4: 分类无效
        print("\n=== 测试4: 分类无效 ===")
        expense_data_invalid4 = {
            "title": "测试费用",
            "amount": 100.50,
            "category": "无效分类",
            "description": "测试描述",
            "expense_date": "2024-01-15"
        }
        
        response4 = requests.post(
            f"{base_url}/api/itineraries/4/expenses",
            json=expense_data_invalid4,
            headers=headers
        )
        
        print(f"响应状态码: {response4.status_code}")
        print(f"响应内容: {response4.text}")
        
    else:
        print(f"登录失败: {login_response.text}")
        
except Exception as e:
    print(f"请求异常: {e}")
    import traceback
    print(f"详细错误: {traceback.format_exc()}")