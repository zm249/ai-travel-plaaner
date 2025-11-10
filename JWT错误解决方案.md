# JWT "Subject must be a string" 错误解决方案

## 问题原因

错误信息：`JWT verification error: Subject must be a string`

**根本原因**：
1. JWT 标准 (RFC 7519) 要求 `sub` (subject) 字段必须是字符串类型
2. `python-jose` 库在解码 JWT 时会严格验证这一点
3. 如果 token 中的 `sub` 字段是整数，解码时会直接失败

## 已实施的修复

### 1. 修复 `create_access_token` 函数
- 确保 `sub` 字段始终转换为字符串
- 即使传入整数，也会自动转换为字符串

### 2. 改进 `verify_token` 函数
- 添加了详细的错误日志
- 捕获并处理各种 JWT 错误

### 3. 改进 `get_current_user` 函数
- 更好的错误处理
- 更清晰的错误信息

## 解决方案

### 方案 1：清除旧 Token（推荐）

如果错误仍然出现，可能是因为：
- 浏览器中存储的是旧 token（修复前创建的）
- 旧 token 中的 `sub` 是整数类型

**解决方法**：
1. **清除浏览器中的 token**：
   - 打开浏览器开发者工具 (F12)
   - 进入 Application/Storage 标签
   - 找到 Local Storage
   - 删除 `token` 和 `user` 键
   - 或者直接清除所有 Local Storage

2. **重新登录**：
   - 访问登录页面
   - 重新输入用户名和密码
   - 获取新的 token（新 token 中的 `sub` 是字符串）

### 方案 2：检查代码

确保所有创建 token 的地方都使用字符串：

```python
# ✅ 正确：使用字符串
access_token = create_access_token(data={"sub": str(user.id)})

# ❌ 错误：使用整数
access_token = create_access_token(data={"sub": user.id})
```

### 方案 3：验证修复

运行以下命令验证修复：

```bash
cd backend
python -c "
from services.auth_service import create_access_token, verify_token
from datetime import timedelta

# 测试创建和验证 token
token = create_access_token(data={'sub': 123})  # 测试整数
print('Token created:', token[:50] + '...')

payload = verify_token(token)
print('Token verified:', payload)
print('Subject type:', type(payload['sub']))
print('Subject value:', payload['sub'])
"
```

## 测试步骤

### 1. 清除旧 Token
```javascript
// 在浏览器控制台中运行
localStorage.removeItem('token');
localStorage.removeItem('user');
```

### 2. 重新登录
- 访问 `http://localhost:5173/login`
- 输入用户名和密码
- 登录成功后，检查新的 token

### 3. 验证新 Token
```javascript
// 在浏览器控制台中运行
const token = localStorage.getItem('token');
if (token) {
    const payload = JSON.parse(atob(token.split('.')[1]));
    console.log('Token subject:', payload.sub);
    console.log('Subject type:', typeof payload.sub);
    // 应该显示：Subject type: string
}
```

## 预防措施

### 1. 代码层面
- ✅ 所有创建 token 的地方都使用 `str(user.id)`
- ✅ `create_access_token` 函数内部确保 `sub` 是字符串
- ✅ 添加了错误日志，便于调试

### 2. 用户层面
- 如果遇到 401 错误，清除 token 并重新登录
- 定期清除浏览器缓存和 Local Storage

## 常见问题

### Q: 为什么旧 token 会失败？
A: 因为旧 token 是在修复前创建的，其中的 `sub` 字段可能是整数类型，不符合 JWT 标准。

### Q: 如何判断 token 是否有效？
A: 检查浏览器控制台中的错误信息，如果看到 "Subject must be a string"，说明 token 需要更新。

### Q: 修复后还会出现问题吗？
A: 不会。修复后，所有新创建的 token 都使用字符串类型的 `sub`，符合 JWT 标准。

## 代码变更总结

### 修改的文件

1. **backend/services/auth_service.py**
   - `create_access_token`: 确保 `sub` 字段是字符串
   - `verify_token`: 改进错误处理和日志

2. **backend/dependencies.py**
   - `get_current_user`: 改进错误处理和用户ID转换

### 关键代码变更

```python
# 创建 token 时确保 sub 是字符串
def create_access_token(data: dict, ...):
    to_encode = data.copy()
    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])  # 强制转换为字符串
    ...
```

## 验证修复

运行以下测试确保修复生效：

```bash
# 1. 启动后端服务
cd backend
uvicorn main:app --reload

# 2. 清除浏览器 Local Storage
# 在浏览器控制台运行：localStorage.clear()

# 3. 重新注册/登录
# 访问 http://localhost:5173/register 或 /login

# 4. 测试 API
# 使用新 token 访问需要认证的 API
```

## 总结

- ✅ 问题已修复：所有新创建的 token 都使用字符串类型的 `sub`
- ✅ 错误处理改进：添加了详细的错误日志
- ✅ 需要操作：清除旧的 token 并重新登录

如果问题仍然存在，请检查：
1. 是否清除了旧的 token
2. 是否重新登录获取了新 token
3. 后端服务是否已重启（应用新代码）

