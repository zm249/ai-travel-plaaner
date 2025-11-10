# 费用API错误处理指南

## 概述
费用创建API (`POST /api/itineraries/{itinerary_id}/expenses`) 在遇到数据验证错误时会返回422状态码，并提供详细的错误信息。

## 错误响应格式

### 422验证错误响应
```json
{
  "detail": "请求数据验证失败",
  "errors": [
    {
      "type": "enum",
      "loc": ["body", "category"],
      "msg": "Input should be '交通', '住宿', '餐饮', '景点门票', '购物', '娱乐' or '其他'",
      "input": "FOOD",
      "ctx": "{'expected': '...'}"
    }
  ],
  "body": {
    "title": "书",
    "amount": 800,
    "category": "FOOD",
    "expense_date": "2025-11-08",
    "description": ""
  }
}
```

## 常见错误及解决方案

### 1. 分类错误
**错误示例**:
```json
{"category": "FOOD"}  // ❌ 错误
```

**正确分类**:
```json
{"category": "餐饮"}  // ✅ 正确
```

**有效分类列表**:
- `交通` - 交通费用
- `住宿` - 住宿费用  
- `餐饮` - 餐饮费用
- `景点门票` - 景点门票
- `购物` - 购物费用
- `娱乐` - 娱乐费用
- `其他` - 其他费用

### 2. 日期格式错误
**错误示例**:
```json
{"expense_date": "invalid_date"}  // ❌ 错误
```

**正确格式**:
```json
{"expense_date": "2024-01-15"}  // ✅ 正确 (ISO格式)
```

### 3. 金额格式错误
**错误示例**:
```json
{"amount": "invalid"}  // ❌ 错误
```

**正确格式**:
```json
{"amount": 100.50}  // ✅ 正确 (数字)
```

### 4. 缺少必填字段
**必填字段**:
- `title` (字符串) - 费用标题
- `amount` (数字) - 金额，必须大于0
- `category` (字符串) - 分类，必须是上述有效值之一
- `expense_date` (字符串) - 消费日期，必须是有效日期格式

**完整正确示例**:
```json
{
  "title": "午餐",
  "amount": 120.50,
  "category": "餐饮",
  "expense_date": "2024-01-15",
  "description": "团队午餐"  // 可选字段
}
```

## 前端处理建议

1. **分类选择器**: 使用下拉菜单而不是文本输入
2. **日期选择器**: 使用日期选择器组件
3. **金额输入**: 使用数字输入框，限制为正数
4. **表单验证**: 在提交前进行客户端验证
5. **错误显示**: 根据`errors`数组中的`loc`和`msg`字段显示具体错误信息

## 测试建议

使用测试脚本验证不同场景:
```bash
# 正常创建费用
python test_expense_api.py

# 测试各种错误情况
python test_expense_validation.py
```

## 成功响应
当数据验证通过时，API会返回200状态码:
```json
{
  "id": 1,
  "title": "午餐",
  "amount": 120.50,
  "category": "餐饮",
  "description": "团队午餐",
  "expense_date": "2024-01-15T00:00:00",
  "created_at": "2024-01-15T10:30:00"
}
```