"""
AI 服务模块
支持多种 AI API 调用，包括 OpenAI、Claude 等
如果未配置 API Key，则返回增强的模拟数据
"""
import os
import json
import httpx
from typing import Dict, Any, Optional


class AIService:
    """AI 服务类，用于生成旅行计划"""
    
    def __init__(self):
        self.api_key = os.getenv("AI_API_KEY")
        self.api_type = os.getenv("AI_API_TYPE", "openai").lower()
        self.api_base_url = os.getenv("AI_API_BASE_URL", "")
        
        # DeepSeek 特定配置
        if self.api_type == "deepseek":
            self.api_key = os.getenv("DEEPSEEK_API_KEY", self.api_key)
            self.api_base_url = os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com/v1/chat/completions")
            self.model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        
        # Qwen-Flash 特定配置
        if self.api_type == "qwen-flash":
            self.api_key = os.getenv("QWEN_API_KEY", self.api_key)
            self.api_base_url = os.getenv("QWEN_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions")
            self.model = os.getenv("QWEN_MODEL", "qwen-flash")
        
    async def generate_itinerary(
        self, 
        destination: str,
        duration: int,
        budget: int,
        travelers: int,
        preferences: str
    ) -> Dict[str, Any]:
        """
        生成旅行计划
        
        Args:
            destination: 目的地
            duration: 旅行天数
            budget: 预算
            travelers: 同行人数
            preferences: 旅行偏好
            
        Returns:
            包含行程详情的字典
        """
        try:
            print(f"开始生成行程规划: 目的地={destination}, 天数={duration}, 预算={budget}, 人数={travelers}, 偏好={preferences}")
            
            # 根据 API 类型调用不同的服务
            if self.api_type == "openai" and self.api_key:
                print("使用OpenAI API生成行程")
                result = await self._call_openai_api(
                    destination, duration, budget, travelers, preferences
                )
                print("OpenAI API调用完成")
                return result
            elif self.api_type == "claude" and self.api_key:
                print("使用Claude API生成行程")
                result = await self._call_claude_api(
                    destination, duration, budget, travelers, preferences
                )
                print("Claude API调用完成")
                return result
            elif self.api_type == "deepseek" and self.api_key:
                print("使用DeepSeek API生成行程")
                result = await self._call_deepseek_api(
                    destination, duration, budget, travelers, preferences
                )
                print("DeepSeek API调用完成")
                return result
            elif self.api_type == "qwen-flash" and self.api_key:
                print("使用Qwen-Flash API生成行程")
                result = await self._call_qwen_flash_api(
                    destination, duration, budget, travelers, preferences
                )
                print("Qwen-Flash API调用完成")
                return result
            else:
                # 未配置 API Key 或未知类型，使用增强的模拟数据
                print("未配置API密钥，使用模拟数据生成行程")
                result = self._generate_mock_itinerary(
                    destination, duration, budget, travelers, preferences
                )
                print("模拟数据生成完成")
                return result
        except Exception as e:
            print(f"生成行程失败: {str(e)}")
            # 失败时返回模拟数据
            print("API调用失败，回退到模拟数据")
            result = self._generate_mock_itinerary(
                destination, duration, budget, travelers, preferences
            )
            print("回退模拟数据生成完成")
            return result
    
    async def _call_openai_api(
        self,
        destination: str,
        duration: int,
        budget: int,
        travelers: int,
        preferences: str
    ) -> Dict[str, Any]:
        """调用OpenAI API生成行程"""
        try:
            # 构建详细的提示
            prompt = self._build_prompt(destination, duration, budget, travelers, preferences)
            
            # 设置API基础URL（支持自定义API端点）
            api_url = self.api_base_url or "https://api.openai.com/v1/chat/completions"
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": os.getenv("AI_MODEL", "gpt-3.5-turbo"),
                        "messages": [
                            {
                                "role": "system", 
                                "content": """你是一个专业的旅行规划师，拥有丰富的旅游规划经验。
                                
你的任务是根据用户的需求制定详细、实用的旅行计划。请严格按照以下要求：

1. 返回格式必须是有效的JSON
2. 包含所有必需的字段：destination, duration, budget, travelers, preferences, itinerary, total_estimated_cost, tips, best_travel_time, transportation, accommodation, local_cuisine, weather_info
3. itinerary数组中的每个活动必须包含：time, activity, description, estimated_cost, location, duration
4. 费用估算要合理且符合当地实际情况
5. 建议要实用且具体
6. 考虑用户的特殊偏好和需求

请确保JSON格式正确，可以被Python的json.loads()直接解析。"""
                            },
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 3000,
                        "top_p": 0.9
                    }
                )
                response.raise_for_status()
                result = response.json()
                
                # 解析 AI 返回的内容
                content = result["choices"][0]["message"]["content"].strip()
                
                # 清理可能的markdown格式
                if content.startswith('```json'):
                    content = content[7:]
                if content.endswith('```'):
                    content = content[:-3]
                content = content.strip()
                
                # 尝试解析JSON
                try:
                    itinerary_data = json.loads(content)
                    
                    # 验证必需字段
                    required_fields = [
                        'destination', 'duration', 'budget', 'travelers', 'preferences',
                        'itinerary', 'total_estimated_cost', 'tips', 'best_travel_time',
                        'transportation', 'accommodation', 'local_cuisine', 'weather_info'
                    ]
                    
                    missing_fields = [field for field in required_fields if field not in itinerary_data]
                    if missing_fields:
                        print(f"OpenAI API返回的数据缺少必需字段: {missing_fields}，使用模拟数据")
                        return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                    
                    # 验证itinerary结构
                    if not isinstance(itinerary_data['itinerary'], list):
                        print("OpenAI API返回的itinerary格式不正确，使用模拟数据")
                        return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                    
                    # 验证每个活动的必需字段
                    for day_data in itinerary_data['itinerary']:
                        if 'activities' not in day_data:
                            print("OpenAI API返回的itinerary缺少activities字段，使用模拟数据")
                            return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                        
                        for activity in day_data['activities']:
                            activity_required_fields = ['time', 'activity', 'description', 'estimated_cost', 'location', 'duration']
                            missing_activity_fields = [field for field in activity_required_fields if field not in activity]
                            if missing_activity_fields:
                                print(f"OpenAI API返回的活动缺少字段: {missing_activity_fields}，使用模拟数据")
                                return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                    
                    print("成功从OpenAI API获取行程规划")
                    return itinerary_data
                    
                except json.JSONDecodeError as e:
                    print(f"OpenAI API返回的不是有效的JSON: {str(e)}，使用模拟数据")
                    return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                    
        except Exception as e:
            print(f"OpenAI API调用失败: {str(e)}，使用模拟数据")
            return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
    
    async def _call_claude_api(
        self,
        destination: str,
        duration: int,
        budget: int,
        travelers: int,
        preferences: str
    ) -> Dict[str, Any]:
        """调用 Claude API (Anthropic)"""
        api_url = self.api_base_url or "https://api.anthropic.com/v1/messages"
        
        prompt = self._build_prompt(destination, duration, budget, travelers, preferences)
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                api_url,
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json"
                },
                json={
                    "model": os.getenv("AI_MODEL", "claude-3-sonnet-20240229"),
                    "max_tokens": 3000,
                    "temperature": 0.7,
                    "messages": [
                        {
                            "role": "user",
                            "content": f"""你是一个专业的旅行规划师，拥有丰富的旅游规划经验。

你的任务是根据用户的需求制定详细、实用的旅行计划。请严格按照以下要求：

1. 返回格式必须是有效的JSON
2. 包含所有必需的字段：destination, duration, budget, travelers, preferences, itinerary, total_estimated_cost, tips, best_travel_time, transportation, accommodation, local_cuisine, weather_info
3. itinerary数组中的每个活动必须包含：time, activity, description, estimated_cost, location, duration
4. 费用估算要合理且符合当地实际情况
5. 建议要实用且具体
6. 考虑用户的特殊偏好和需求

用户需求：{prompt}

请确保JSON格式正确，可以被Python的json.loads()直接解析。"""
                        }
                    ]
                }
            )
            response.raise_for_status()
            result = response.json()
            print(f"DeepSeek API响应状态: {response.status_code}")
            print(f"DeepSeek API响应内容预览: {str(result)[:200]}...")
            
            # 解析 Claude 返回的内容
            content = result["content"][0]["text"].strip()
            
            # 清理可能的markdown格式
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            try:
                itinerary_data = json.loads(content)
                
                # 验证必需字段
                required_fields = [
                    'destination', 'duration', 'budget', 'travelers', 'preferences',
                    'itinerary', 'total_estimated_cost', 'tips', 'best_travel_time',
                    'transportation', 'accommodation', 'local_cuisine', 'weather_info'
                ]
                
                missing_fields = [field for field in required_fields if field not in itinerary_data]
                if missing_fields:
                    print(f"Claude API返回的数据缺少必需字段: {missing_fields}，使用模拟数据")
                    return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
                # 验证itinerary结构
                if not isinstance(itinerary_data['itinerary'], list):
                    print("Claude API返回的itinerary格式不正确，使用模拟数据")
                    return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
                # 验证每个活动的必需字段
                for day_data in itinerary_data['itinerary']:
                    if 'activities' not in day_data:
                        print("Claude API返回的itinerary缺少activities字段，使用模拟数据")
                        return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                    
                    for activity in day_data['activities']:
                        activity_required_fields = ['time', 'activity', 'description', 'estimated_cost', 'location', 'duration']
                        missing_activity_fields = [field for field in activity_required_fields if field not in activity]
                        if missing_activity_fields:
                            print(f"Claude API返回的活动缺少字段: {missing_activity_fields}，使用模拟数据")
                            return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
                print("成功从Claude API获取行程规划")
                return itinerary_data
                
            except json.JSONDecodeError as e:
                print(f"Claude API返回的不是有效的JSON: {str(e)}，使用模拟数据")
                return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
            except Exception as e:
                print(f"Claude API调用失败: {str(e)}，使用模拟数据")
                return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
    
    async def _call_deepseek_api(
        self,
        destination: str,
        duration: int,
        budget: int,
        travelers: int,
        preferences: str
    ) -> Dict[str, Any]:
        """调用 DeepSeek API"""
        api_url = self.api_base_url
        print(f"调用DeepSeek API: {api_url}")
        print(f"使用API密钥: {self.api_key[:10]}..." if self.api_key else "未配置API密钥")
        
        prompt = self._build_prompt(destination, duration, budget, travelers, preferences)
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.post(
                    api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model or "deepseek-chat",
                        "messages": [
                            {
                                "role": "system", 
                                "content": """你是一个专业的旅行规划师，拥有丰富的旅游规划经验。
                                
你的任务是根据用户的需求制定详细、实用的旅行计划。请严格按照以下要求：

1. 返回格式必须是有效的JSON
2. 包含所有必需的字段：destination, duration, budget, travelers, preferences, itinerary, total_estimated_cost, tips, best_travel_time, transportation, accommodation, local_cuisine, weather_info
3. itinerary数组中的每个活动必须包含：time, activity, description, estimated_cost, location, duration
4. 费用预估要合理且符合当地实际情况
5. 建议要实用且具体
6. 考虑用户的特殊偏好和需求

请确保JSON格式正确，可以被Python的json.loads()直接解析。"""
                            },
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 3000,
                        "top_p": 0.9
                    }
                )
                response.raise_for_status()
                result = response.json()
                print(f"DeepSeek API响应状态: {response.status_code}")
                print(f"DeepSeek API响应内容预览: {str(result)[:200]}...")
            except httpx.HTTPStatusError as e:
                print(f"DeepSeek HTTP错误: {e}")
                print(f"状态码: {e.response.status_code}")
                print(f"响应内容: {e.response.text}")
                return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
            except Exception as e:
                print(f"DeepSeek API调用失败: {str(e)}，使用模拟数据")
                print(f"错误类型: {type(e).__name__}")
                return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
            
            # 解析 DeepSeek 返回的内容
            content = result["choices"][0]["message"]["content"].strip()
            
            # 清理可能的markdown格式
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            try:
                itinerary_data = json.loads(content)
                
                # 验证必需字段
                required_fields = [
                    'destination', 'duration', 'budget', 'travelers', 'preferences',
                    'itinerary', 'total_estimated_cost', 'tips', 'best_travel_time',
                    'transportation', 'accommodation', 'local_cuisine', 'weather_info'
                ]
                
                missing_fields = [field for field in required_fields if field not in itinerary_data]
                if missing_fields:
                    print(f"DeepSeek API返回的数据缺少必需字段: {missing_fields}，使用模拟数据")
                    return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
                # 验证itinerary结构
                if not isinstance(itinerary_data['itinerary'], list):
                    print("DeepSeek API返回的itinerary格式不正确，使用模拟数据")
                    return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
                # 验证每个活动的必需字段
                for day_data in itinerary_data['itinerary']:
                    if 'activities' not in day_data:
                        print("DeepSeek API返回的itinerary缺少activities字段，使用模拟数据")
                        return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                    
                    for activity in day_data['activities']:
                        activity_required_fields = ['time', 'activity', 'description', 'estimated_cost', 'location', 'duration']
                        missing_activity_fields = [field for field in activity_required_fields if field not in activity]
                        if missing_activity_fields:
                            print(f"DeepSeek API返回的活动缺少字段: {missing_activity_fields}，使用模拟数据")
                            return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
                print("成功从DeepSeek API获取行程规划")
                return itinerary_data
                
            except json.JSONDecodeError as e:
                print(f"DeepSeek API返回的不是有效的JSON: {str(e)}，使用模拟数据")
                return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
            except Exception as e:
                print(f"DeepSeek API调用失败: {str(e)}，使用模拟数据")
                print(f"错误类型: {type(e).__name__}")
                if hasattr(e, 'response'):
                    print(f"HTTP状态码: {e.response.status_code if hasattr(e.response, 'status_code') else '未知'}")
                return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
    async def _call_qwen_flash_api(
        self,
        destination: str,
        duration: int,
        budget: int,
        travelers: int,
        preferences: str
    ) -> Dict[str, Any]:
        """调用 Qwen-Flash API"""
        api_url = self.api_base_url
        print(f"调用Qwen-Flash API: {api_url}")
        print(f"使用API密钥: {self.api_key[:10]}..." if self.api_key else "未配置API密钥")
        
        prompt = self._build_prompt(destination, duration, budget, travelers, preferences)
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.post(
                    api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model or "qwen-flash",
                        "messages": [
                            {
                                "role": "system", 
                                "content": """你是一个专业的旅行规划师，拥有丰富的旅游规划经验。
                                
你的任务是根据用户的需求制定详细、实用的旅行计划。请严格按照以下要求：

1. 返回格式必须是有效的JSON
2. 包含所有必需的字段：destination, duration, budget, travelers, preferences, itinerary, total_estimated_cost, tips, best_travel_time, transportation, accommodation, local_cuisine, weather_info
3. itinerary数组中的每个活动必须包含：time, activity, description, estimated_cost, location, duration
4. 费用预估要合理且符合当地实际情况
5. 建议要实用且具体
6. 考虑用户的特殊偏好和需求

请确保JSON格式正确，可以被Python的json.loads()直接解析。"""
                            },
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 3000,
                        "top_p": 0.9
                    }
                )
                response.raise_for_status()
                result = response.json()
                print(f"Qwen-Flash API响应状态: {response.status_code}")
                print(f"Qwen-Flash API响应内容预览: {str(result)[:200]}...")
            except httpx.HTTPStatusError as e:
                print(f"Qwen-Flash HTTP错误: {e}")
                print(f"状态码: {e.response.status_code}")
                print(f"响应内容: {e.response.text}")
                return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
            except Exception as e:
                print(f"Qwen-Flash API调用失败: {str(e)}，使用模拟数据")
                print(f"错误类型: {type(e).__name__}")
                return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
            
            # 解析 Qwen-Flash 返回的内容
            content = result["choices"][0]["message"]["content"].strip()
            
            # 清理可能的markdown格式
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            try:
                itinerary_data = json.loads(content)
                
                # 验证必需字段
                required_fields = [
                    'destination', 'duration', 'budget', 'travelers', 'preferences',
                    'itinerary', 'total_estimated_cost', 'tips', 'best_travel_time',
                    'transportation', 'accommodation', 'local_cuisine', 'weather_info'
                ]
                
                missing_fields = [field for field in required_fields if field not in itinerary_data]
                if missing_fields:
                    print(f"Qwen-Flash API返回的数据缺少必需字段: {missing_fields}，使用模拟数据")
                    return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
                # 验证itinerary结构
                if not isinstance(itinerary_data['itinerary'], list):
                    print("Qwen-Flash API返回的itinerary格式不正确，使用模拟数据")
                    return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
                # 验证每个活动的必需字段
                for day_data in itinerary_data['itinerary']:
                    if 'activities' not in day_data:
                        print("Qwen-Flash API返回的itinerary缺少activities字段，使用模拟数据")
                        return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                    
                    for activity in day_data['activities']:
                        activity_required_fields = ['time', 'activity', 'description', 'estimated_cost', 'location', 'duration']
                        missing_activity_fields = [field for field in activity_required_fields if field not in activity]
                        if missing_activity_fields:
                            print(f"Qwen-Flash API返回的活动缺少字段: {missing_activity_fields}，使用模拟数据")
                            return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
                print("成功从Qwen-Flash API获取行程规划")
                return itinerary_data
                
            except json.JSONDecodeError as e:
                print(f"Qwen-Flash API返回的不是有效的JSON: {str(e)}，使用模拟数据")
                return self._generate_mock_itinerary(destination, duration, budget, travelers, preferences)
                
    def _build_prompt(
        self,
        destination: str,
        duration: int,
        budget: int,
        travelers: int,
        preferences: str
    ) -> str:
        """构建 AI 提示词"""
        return f"""你是一个专业的旅行规划专家，拥有丰富的目的地知识和行程规划经验。请为以下旅行需求创建一个详细、实用且个性化的旅行计划。

**旅行需求详情：**
- 目的地: {destination}
- 旅行天数: {duration} 天
- 预算: {budget} 元
- 同行人数: {travelers} 人
- 旅行偏好: {preferences}

**请严格按照以下JSON格式返回旅行计划：**

```json
{{
  \"destination\": \"{destination}\",
  \"duration\": {duration},
  \"budget\": {budget},
  \"travelers\": {travelers},
  \"preferences\": \"{preferences}\",
  \"itinerary\": [
    {{
      \"day\": 1,
      \"activities\": [
        {{
          \"time\": \"09:00\",
          \"activity\": \"具体活动名称\",
          \"description\": \"详细的活动描述，包括地点、特色和注意事项\",
          \"estimated_cost\": 100,
          \"location\": \"具体地址或区域\",
          \"duration\": \"2小时\"
        }}
      ]
    }}
  ],
  \"total_estimated_cost\": 总费用数字,
  \"tips\": [
    \"实用的旅行建议\",
    \"基于目的地和偏好的个性化建议\"
  ],
  \"best_travel_time\": \"推荐的最佳出行时间\",
  \"transportation\": \"交通建议和费用预估\",
  \"accommodation\": \"住宿推荐和价格范围\",
  \"local_cuisine\": \"当地美食推荐\",
  \"weather_info\": \"天气情况和穿衣建议\"
}}
```

**重要要求：**
1. 确保返回的是有效的JSON格式，不要有任何语法错误
2. 根据目的地特色和用户偏好定制行程内容
3. 费用预估要合理且符合当地实际情况
4. 每天安排3-5个活动，时间分配要合理
5. 提供实用的旅行贴士，包括文化礼仪、安全注意事项等
6. 考虑季节因素和天气情况
7. 根据预算合理分配各项费用

请开始生成专业的旅行计划："""
    
    def _generate_mock_itinerary(
        self,
        destination: str,
        duration: int,
        budget: int,
        travelers: int,
        preferences: str
    ) -> Dict[str, Any]:
        """生成增强的模拟行程数据（符合LLM API格式）"""
        # 根据目的地生成特色活动
        destination_themes = {
            "北京": ["故宫", "天安门", "长城", "颐和园", "胡同游"],
            "上海": ["外滩", "东方明珠", "豫园", "南京路", "田子坊"],
            "杭州": ["西湖", "灵隐寺", "千岛湖", "宋城", "龙井茶园"],
            "成都": ["大熊猫基地", "宽窄巷子", "锦里", "都江堰", "青城山"],
            "西安": ["兵马俑", "大雁塔", "古城墙", "华清池", "回民街"],
            "深圳": ["世界之窗", "欢乐谷", "大梅沙", "华强北", "深圳湾公园"]
        }
        
        # 根据偏好调整活动类型
        preference_activities = {
            "美食": ["当地特色餐厅", "美食街探索", "传统小吃体验", "高端餐厅"],
            "文化": ["博物馆", "历史古迹", "艺术展览", "传统表演"],
            "自然": ["公园", "山景", "湖泊", "自然保护区"],
            "购物": ["商业街", "特色市场", "购物中心", "当地特产"],
            "亲子": ["动物园", "主题公园", "儿童博物馆", "互动体验"]
        }
        
        # 生成每日行程
        itinerary = []
        daily_budget = budget // duration if duration > 0 else budget
        
        for day in range(1, duration + 1):
            activities = []
            
            if day == 1:
                # 第一天：抵达和适应
                activities.extend([
                    {
                        "time": "09:00",
                        "activity": f"抵达{destination}",
                        "description": f"抵达{destination}，办理酒店入住手续，休息调整状态。建议提前了解酒店周边环境和交通情况。",
                        "estimated_cost": 0,
                        "location": f"{destination}市区酒店",
                        "duration": "2小时"
                    },
                    {
                        "time": "14:00",
                        "activity": f"{destination}初印象",
                        "description": f"在酒店附近进行轻松的探索，熟悉当地环境，了解主要景点的位置和交通方式。可以咨询酒店前台获取当地旅游信息。",
                        "estimated_cost": int(daily_budget * 0.1),
                        "location": f"{destination}市中心",
                        "duration": "3小时"
                    },
                    {
                        "time": "19:00",
                        "activity": f"{destination}美食初体验",
                        "description": f"品尝{destination}的特色美食，体验当地饮食文化。建议选择当地人推荐的餐厅，可以尝试一些经典菜品。",
                        "estimated_cost": int(daily_budget * 0.3),
                        "location": f"{destination}特色餐厅",
                        "duration": "2小时"
                    }
                ])
            elif day == duration:
                # 最后一天：返程准备
                activities.extend([
                    {
                        "time": "09:00",
                        "activity": "最后购物时光",
                        "description": f"购买{destination}的特色纪念品和特产，为亲朋好友准备礼物。可以前往当地的传统市场或特色商店。",
                        "estimated_cost": int(daily_budget * 0.2),
                        "location": f"{destination}特色商店",
                        "duration": "2小时"
                    },
                    {
                        "time": "12:00",
                        "activity": "整理行李",
                        "description": "返回酒店整理行李，检查是否有遗漏物品。确保所有重要文件和贵重物品都已妥善保管。",
                        "estimated_cost": 0,
                        "location": "酒店",
                        "duration": "1小时"
                    },
                    {
                        "time": "14:00",
                        "activity": f"告别{destination}",
                        "description": f"前往机场或车站，结束愉快的{destination}之旅。建议提前2-3小时到达，确保有充足的时间办理相关手续。",
                        "estimated_cost": int(daily_budget * 0.1),
                        "location": f"{destination}机场/车站",
                        "duration": "3小时"
                    }
                ])
            else:
                # 中间天数：深度体验
                # 根据偏好生成特色活动
                base_activities = [
                    {
                        "time": "08:00",
                        "activity": "营养早餐",
                        "description": f"享用{destination}的特色早餐，为一天的行程做好准备。可以尝试当地的传统早餐食品。",
                        "estimated_cost": int(daily_budget * 0.08),
                        "location": f"{destination}当地早餐店",
                        "duration": "1小时"
                    },
                    {
                        "time": "10:00",
                        "activity": f"{destination}精华景点",
                        "description": f"参观{destination}最具代表性的景点，深入了解当地的历史文化。建议请专业导游讲解，获得更丰富的体验。",
                        "estimated_cost": int(daily_budget * 0.25),
                        "location": f"{destination}著名景点",
                        "duration": "3小时"
                    },
                    {
                        "time": "13:30",
                        "activity": "地道午餐",
                        "description": f"在{destination}当地人推荐的餐厅享用正宗午餐。可以尝试一些只有当地人才知道的美味佳肴。",
                        "estimated_cost": int(daily_budget * 0.15),
                        "location": f"{destination}当地人餐厅",
                        "duration": "1.5小时"
                    }
                ]
                
                # 下午活动根据偏好调整
                afternoon_activity = {
                    "time": "15:30",
                    "activity": "特色体验",
                    "description": f"根据您的'{preferences}'偏好，安排特色体验活动。",
                    "estimated_cost": int(daily_budget * 0.2),
                    "location": f"{destination}特色区域",
                    "duration": "2.5小时"
                }
                
                # 根据具体偏好定制下午活动
                if "美食" in preferences:
                    afternoon_activity["activity"] = f"{destination}美食探索"
                    afternoon_activity["description"] = f"深入探索{destination}的美食文化，参观当地市场，品尝街头小吃，了解当地食材和烹饪方法。"
                    afternoon_activity["location"] = f"{destination}传统市场"
                elif "文化" in preferences:
                    afternoon_activity["activity"] = f"{destination}文化体验"
                    afternoon_activity["description"] = f"参观{destination}的博物馆或艺术展览，了解当地的历史文化，欣赏传统艺术表演。"
                    afternoon_activity["location"] = f"{destination}文化场馆"
                elif "自然" in preferences:
                    afternoon_activity["activity"] = f"{destination}自然风光"
                    afternoon_activity["description"] = f"探索{destination}的自然美景，呼吸新鲜空气，享受大自然的宁静与美好。"
                    afternoon_activity["location"] = f"{destination}自然景区"
                elif "购物" in preferences:
                    afternoon_activity["activity"] = f"{destination}购物之旅"
                    afternoon_activity["description"] = f"在{destination}的特色商业街或传统市场购物，寻找独特的商品和纪念品。"
                    afternoon_activity["location"] = f"{destination}购物区"
                elif "亲子" in preferences:
                    afternoon_activity["activity"] = f"{destination}亲子时光"
                    afternoon_activity["description"] = f"选择适合全家参与的活动，创造美好的家庭回忆，让孩子们也能享受旅行的乐趣。"
                    afternoon_activity["location"] = f"{destination}家庭友好场所"
                
                evening_activity = {
                    "time": "19:30",
                    "activity": "晚餐与夜生活",
                    "description": f"享用{destination}的特色晚餐，体验当地的夜生活文化。可以选择有特色的餐厅或夜市。",
                    "estimated_cost": int(daily_budget * 0.2),
                    "location": f"{destination}夜市或特色餐厅",
                    "duration": "2小时"
                }
                
                activities.extend(base_activities)
                activities.append(afternoon_activity)
                activities.append(evening_activity)
            
            itinerary.append({
                "day": day,
                "activities": activities
            })
        
        # 计算总费用
        total_cost = sum(
            sum(act["estimated_cost"] for act in day["activities"])
            for day in itinerary
        )
        
        # 生成个性化提示
        tips = [
            f"{destination}最佳旅游季节通常是春秋两季，天气宜人适合户外活动",
            f"建议提前了解{destination}的当地文化和礼仪，尊重当地习俗",
            f"学习几句{destination}的常用语言，当地人会很欣赏您的努力",
            f"购买合适的旅行保险，确保旅途安全和医疗保障",
            f"保存重要联系方式，包括中国驻{destination}使领馆电话"
        ]
        
        # 根据偏好添加专门提示
        if "美食" in preferences:
            tips.extend([
                f"{destination}有很多隐藏的美食宝藏，可以向当地人询问推荐",
                "注意饮食卫生，选择干净卫生的餐厅用餐"
            ])
        if "文化" in preferences:
            tips.extend([
                f"提前了解{destination}的历史文化背景，会让您的参观体验更丰富",
                "参观宗教场所时请遵守相关规定，保持尊重和礼貌"
            ])
        if "自然" in preferences:
            tips.extend([
                f"户外活动时注意安全，遵循'不留痕迹'的环保原则",
                "根据季节准备合适的户外装备和防护用品"
            ])
        if "购物" in preferences:
            tips.extend([
                f"了解{destination}的购物退税政策，可以节省不少费用",
                "比较价格后再购买，避免在旅游景点购买过贵的商品"
            ])
        if "亲子" in preferences:
            tips.extend([
                f"选择适合儿童的活动和场所，确保全家人都能享受旅行",
                "准备儿童常用药品和必需品，应对可能的需求"
            ])
        
        # 生成住宿和交通建议
        accommodation = f"推荐选择{destination}市中心或交通便利的区域住宿，方便出行和游览。预算型酒店每晚约200-400元，中档酒店约400-800元，高档酒店800元以上。"
        transportation = f"{destination}市内交通便利，可选择地铁、公交或出租车。建议办理当地交通卡，既方便又经济。主要景点间交通费用每天约50-100元。"
        
        return {
            "destination": destination,
            "duration": duration,
            "budget": budget,
            "travelers": travelers,
            "preferences": preferences,
            "itinerary": itinerary,
            "total_estimated_cost": total_cost,
            "tips": tips,
            "best_travel_time": "春秋两季（3-5月和9-11月）天气最为宜人",
            "transportation": transportation,
            "accommodation": accommodation,
            "local_cuisine": f"{destination}拥有丰富的美食文化，建议品尝当地特色菜肴和小吃。",
            "weather_info": "建议出行前查看天气预报，准备合适的衣物。春秋季节建议携带薄外套，夏季注意防晒，冬季注意保暖。"
        }

