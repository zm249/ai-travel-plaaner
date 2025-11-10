# LLM API 配置指南

本系统支持调用真实的 LLM API 来生成旅行规划，目前支持 OpenAI 和 Claude API。

## 快速开始

1. **复制配置文件**
   ```bash
   cp .env.llm.example .env
   ```

2. **配置 API 密钥**
   编辑 `.env` 文件，填入您的 API 密钥：
   
   ### 使用 OpenAI API
   ```env
   AI_API_TYPE=openai
   OPENAI_API_KEY=sk-your-openai-api-key-here
   OPENAI_MODEL=gpt-3.5-turbo
   ```
   
   ### 使用 Claude API
   ```env
   AI_API_TYPE=claude
   CLAUDE_API_KEY=your-claude-api-key-here
   CLAUDE_MODEL=claude-3-sonnet-20240229
   ```

3. **启动服务**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

## 支持的 API 类型

### OpenAI API
- **模型**: gpt-3.5-turbo, gpt-4, gpt-4-turbo
- **费用**: 按 token 计费
- **特点**: 响应速度快，性价比高

### Claude API
- **模型**: claude-3-sonnet-20240229, claude-3-opus-20240229
- **费用**: 按 token 计费
- **特点**: 逻辑推理能力强，适合复杂规划

### 自定义 API（兼容 OpenAI 接口）
支持任何兼容 OpenAI API 格式的服务，如：
- Azure OpenAI Service
- 百度文心一言
- 阿里通义千问
- 其他第三方 API 代理

配置示例：
```env
AI_API_TYPE=openai
OPENAI_API_KEY=your-api-key
OPENAI_API_BASE=https://your-custom-api.com/v1
OPENAI_MODEL=gpt-3.5-turbo
```

## 功能特点

### 智能行程规划
- **个性化推荐**: 根据用户偏好定制行程
- **费用估算**: 提供详细的费用预算
- **时间安排**: 合理规划每日活动时间
- **地点信息**: 包含具体位置和交通建议

### 错误处理
- **API 容错**: API 调用失败时自动回退到模拟数据
- **格式验证**: 严格验证 API 返回的数据格式
- **超时处理**: 设置合理的超时时间

### 数据格式
系统要求 API 返回以下字段：
```json
{
  "destination": "目的地名称",
  "duration": 5,
  "budget": 5000,
  "travelers": 2,
  "preferences": "美食,文化",
  "itinerary": [
    {
      "day": 1,
      "activities": [
        {
          "time": "09:00",
          "activity": "活动名称",
          "description": "详细描述",
          "estimated_cost": 100,
          "location": "具体地点",
          "duration": "2小时"
        }
      ]
    }
  ],
  "total_estimated_cost": 4800,
  "tips": ["实用建议1", "实用建议2"],
  "best_travel_time": "最佳旅游时间",
  "transportation": "交通建议",
  "accommodation": "住宿建议",
  "local_cuisine": "美食推荐",
  "weather_info": "天气信息"
}
```

## 故障排除

### API 调用失败
1. 检查 API 密钥是否正确
2. 确认账户余额是否充足
3. 检查网络连接是否正常
4. 查看后端日志了解详细错误信息

### 响应速度慢
1. 选择更快的模型（如 gpt-3.5-turbo）
2. 减少 max_tokens 参数
3. 使用本地缓存机制

### 数据格式错误
1. 检查 API 返回的 JSON 格式
2. 确认所有必需字段都存在
3. 验证字段数据类型是否正确

## 安全建议

1. **保护 API 密钥**: 不要将密钥提交到代码仓库
2. **设置预算限制**: 在 API 提供商处设置消费上限
3. **监控使用情况**: 定期检查 API 调用次数和费用
4. **使用 HTTPS**: 确保所有 API 调用都使用加密连接

## 获取 API 密钥

### OpenAI
1. 访问 [OpenAI 官网](https://platform.openai.com)
2. 注册账户并完成验证
3. 在 API Keys 页面创建新的密钥

### Claude
1. 访问 [Anthropic 官网](https://console.anthropic.com)
2. 注册开发者账户
3. 在 API Keys 页面生成密钥

## 性能优化

1. **缓存机制**: 对相似的请求结果进行缓存
2. **批量处理**: 合并多个请求减少 API 调用次数
3. **异步处理**: 使用异步方式调用 API 提高并发能力
4. **超时设置**: 合理设置超时时间避免长时间等待

## 更新日志

### v1.0.0
- ✨ 支持 OpenAI API 调用
- ✨ 支持 Claude API 调用
- ✨ 智能错误处理和回退机制
- ✨ 详细的数据格式验证
- ✨ 个性化行程规划