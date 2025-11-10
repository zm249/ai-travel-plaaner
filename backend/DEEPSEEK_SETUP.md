# DeepSeek API 集成指南

## 🚀 快速开始

DeepSeek 是一个新兴的中文 AI 模型，在旅行规划等中文场景下表现优异，成本更低，响应更快。

### 1. 获取 DeepSeek API 密钥

1. 访问 [DeepSeek 官网](https://deepseek.com)
2. 注册账号并登录
3. 在开发者控制台中创建 API 密钥
4. 复制生成的 API 密钥

### 2. 配置环境变量

复制环境配置文件：
```bash
cp .env.llm.example .env
```

编辑 `.env` 文件，添加 DeepSeek 配置：
```env
# API 类型设置为 deepseek
AI_API_TYPE=deepseek

# DeepSeek API 配置
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_API_BASE=https://api.deepseek.com/v1
```

### 3. 重启后端服务

```bash
cd backend
python main.py
```

## 📋 详细配置

### 环境变量说明

| 变量名 | 必填 | 默认值 | 说明 |
|--------|------|--------|------|
| `AI_API_TYPE` | 是 | `mock` | 设置为 `deepseek` 启用 DeepSeek API |
| `DEEPSEEK_API_KEY` | 是 | 无 | 从 DeepSeek 官网获取的 API 密钥 |
| `DEEPSEEK_MODEL` | 否 | `deepseek-chat` | 使用的模型名称 |
| `DEEPSEEK_API_BASE` | 否 | `https://api.deepseek.com/v1` | API 基础地址 |

### 支持的模型

- `deepseek-chat`: 通用对话模型，**推荐用于旅行规划**
- `deepseek-coder`: 代码生成模型（不推荐）

## 💻 使用示例

### 基本使用

```python
from services.ai_service import AIService

# 初始化 AI 服务（自动使用 DeepSeek）
ai_service = AIService()

# 生成旅行规划
itinerary = await ai_service.generate_itinerary(
    destination="杭州",
    duration=3,
    budget=2000,
    travelers=2,
    preferences="自然风光，文化体验"
)

print(f"目的地: {itinerary['destination']}")
print(f"总费用: ¥{itinerary['total_estimated_cost']}")
```

### 测试脚本

运行内置测试脚本验证集成：

```bash
# 基础测试
python test_deepseek.py

# 演示所有 API 类型
python demo_deepseek.py
```

## 🔧 故障排除

### 常见问题

#### 1. API 调用失败（404 错误）
```
Client error '404 Not Found' for url 'https://api.deepseek.com/v1'
```
**解决方案：**
- ✅ 检查 API 密钥是否正确设置
- ✅ 确认网络连接正常
- ✅ 验证 API 基础地址是否正确
- ✅ 检查 DeepSeek 服务状态

#### 2. 响应格式错误
- ✅ 系统会自动回退到模拟数据
- ✅ 检查控制台输出的详细错误信息

#### 3. 配额不足
- ✅ 检查 DeepSeek 控制台中的配额使用情况
- ✅ 考虑升级套餐或等待配额重置

### 调试模式

```env
DEBUG=true
LOG_LEVEL=DEBUG
```

## 📊 性能对比

| 特性 | DeepSeek | OpenAI | Claude |
|------|----------|---------|---------|
| **成本** | 💰 更低 | 💰💰 中等 | 💰💰💰 较高 |
| **中文支持** | ⭐⭐⭐⭐⭐ 优秀 | ⭐⭐⭐⭐ 良好 | ⭐⭐⭐ 一般 |
| **旅行规划** | ⭐⭐⭐⭐⭐ 专业优化 | ⭐⭐⭐⭐ 通用 | ⭐⭐⭐ 通用 |
| **响应速度** | ⚡⚡⚡⚡⚡ 极快 | ⚡⚡⚡ 中等 | ⚡⚡ 较慢 |

### 推荐使用场景

- ✅ **DeepSeek**: 中文旅行规划、成本敏感、快速响应
- ✅ **OpenAI**: 多语言支持、通用 AI 功能、稳定生产环境
- ✅ **Claude**: 复杂推理、长文本处理、高质量内容

## 🛡️ 生产环境建议

### 安全配置
```env
# 使用环境变量管理敏感信息
DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY}
AI_API_TYPE=deepseek
```

### 错误处理
```python
try:
    itinerary = await ai_service.generate_itinerary(...)
except Exception as e:
    logger.error(f"AI 服务调用失败: {e}")
    # 回退到模拟数据
```

### 成本控制
- 设置每日/每月 API 调用限额
- 监控 token 使用情况
- 实现请求缓存机制

## 🔗 相关资源

- 📚 [DeepSeek 官方文档](https://deepseek.com/docs)
- 📊 [API 状态页面](https://status.deepseek.com)
- 💰 [价格计算器](https://deepseek.com/pricing)
- 🔗 [API 测试工具](test_deepseek.py)
- 🎮 [演示脚本](demo_deepseek.py)
- ⚙️ [环境配置](.env.llm.example)

## ⚠️ 注意事项

### 使用限制
- 🆓 **免费额度**: 新用户有 100 万 token 免费额度
- ⏰ **速率限制**: 每分钟最多 100 次请求
- 📊 **配额管理**: 建议设置监控告警

### 数据安全
- 🔒 **密钥保护**: 切勿在客户端暴露 API 密钥
- 🌐 **网络安全**: 使用 HTTPS 进行所有 API 调用
- 📝 **日志安全**: 避免在日志中记录敏感信息

---

**💡 提示**: DeepSeek API 正在快速发展中，建议定期查看官方文档获取最新功能。