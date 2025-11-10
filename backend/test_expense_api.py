import requests
import json

# 测试创建费用记录的API
base_url = "http://localhost:8000"

# 首先注册一个用户
register_data = {
    "username": "testuser123",
    "email": "testuser123@example.com",
    "password": "testpassword123",
    "full_name": "测试用户"
}

try:
    # 尝试注册
    print("尝试注册用户...")
    register_response = requests.post(f"{base_url}/api/register", json=register_data)
    print(f"注册响应: {register_response.status_code}")
    
    if register_response.status_code == 201:
        print("注册成功")
    else:
        print(f"注册失败: {register_response.text}")
        print("尝试直接登录...")
    
    # 尝试登录
    login_data = {
        "username": "testuser123",
        "password": "testpassword123"
    }
    
    login_response = requests.post(f"{base_url}/api/login", json=login_data)
    print(f"登录响应: {login_response.status_code}")
    
    if login_response.status_code == 200:
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print(f"获取token成功: {token[:20]}...")
        
        # 首先创建行程
        itinerary_data = {
            "destination": "北京",
            "duration": 5,
            "budget": 5000,
            "travelers": 2,
            "preferences": "文化,历史,美食"
        }
        
        print("创建行程...")
        itinerary_response = requests.post(
            f"{base_url}/api/generate-itinerary",
            json=itinerary_data,
            headers=headers
        )
        
        print(f"创建行程响应: {itinerary_response.status_code}")
        print(f"创建行程响应内容: {itinerary_response.text}")
        
        if itinerary_response.status_code == 200:
            itinerary_id = itinerary_response.json()["id"]
            print(f"行程创建成功，ID: {itinerary_id}")
            
            # 测试费用创建
            expense_data = {
                "title": "测试费用",
                "amount": 100.50,
                "category": "交通",
                "description": "测试描述",
                "expense_date": "2024-01-15"
            }
            
            print(f"发送费用创建请求到行程 {itinerary_id}: {json.dumps(expense_data, ensure_ascii=False)}")
            response = requests.post(
                f"{base_url}/api/itineraries/{itinerary_id}/expenses",
                json=expense_data,
                headers=headers
            )
            
            print(f"响应状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            
            if response.status_code == 422:
                try:
                    error_detail = response.json()
                    print(f"422错误详情: {json.dumps(error_detail, ensure_ascii=False, indent=2)}")
                except:
                    print(f"422错误内容: {response.text}")
        else:
            print(f"创建行程失败: {itinerary_response.text}")
    else:
        print(f"登录失败: {login_response.text}")
        
except Exception as e:
    print(f"请求异常: {e}")
    import traceback
    print(f"详细错误: {traceback.format_exc()}")