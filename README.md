# 🌍 智能旅游规划助手

一个基于 Vue.js + FastAPI 的全栈旅游规划应用，集成高德地图 API 和大语言模型，为用户提供智能行程规划和费用管理功能。

> Important:
> 本仓库是从 https://github.com/zm249/photo-watermaker/tree/master/hw03-new 文件夹迁移而来
> 因此，commit 记录全部保留在原来链接的位置
> 本仓库用于触发 Github Actions 自动构建和部署
>
> 阿里云镜像仓库的地址
> crpi-nfmehxqugn98fy3j.cn-shanghai.personal.cr.aliyuncs.com/zhoumi/travel-planner-frontend
> crpi-nfmehxqugn98fy3j.cn-shanghai.personal.cr.aliyuncs.com/zhoumi/travel-planner-backend
> crpi-nfmehxqugn98fy3j.cn-shanghai.personal.cr.aliyuncs.com/zhoumi/travel-planner
>

![1762778269114](image/README/1762778269114.png)

## ✨ 核心功能

- 🗺️ **智能地图集成**: 基于高德地图的地理位置服务和路径规划
- 🤖 **AI 行程规划**: 集成 DeepSeek 和通义千问大语言模型
- 💰 **费用管理**: 完整的支出记录和统计分析
- 🗣️ **语音输入**: 支持语音转文字功能
- 👤 **用户系统**: JWT 身份认证和用户管理
- 📱 **响应式设计**: 支持移动端和桌面端
- 🐳 **容器化部署**: Docker 支持，GitHub Actions 自动构建

## 🛠️ 技术栈

### 前端
- **框架**: Vue.js 3 + Composition API
- **构建工具**: Vite
- **UI 组件**: Element Plus
- **地图服务**: 高德地图 API
- **语音输入**: Web Speech API
- **状态管理**: Vue 3 响应式系统

### 后端
- **框架**: FastAPI (Python)
- **数据库**: SQLite (开发) / PostgreSQL (生产)
- **认证**: JWT Token
- **AI 模型**: DeepSeek API, 通义千问 API
- **地图服务**: 高德地图 Web 服务 API

### 部署
- **容器化**: Docker + Docker Compose
- **CI/CD**: GitHub Actions
- **镜像仓库**: 阿里云容器镜像服务

## 🚀 快速开始

### 环境要求
- Node.js 20+
- Python 3.11+
- Docker (可选)

### 1. 克隆项目
```bash
git clone https://github.com/your-username/travel-planner.git
cd travel-planner
```

### 2. 后端配置
```bash
cd backend
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，添加 API 密钥
```

### 3. 前端配置
```bash
cd frontend
npm install

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，添加高德地图 API 密钥
```

### 4. 运行项目
```bash
# 后端
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 前端 (新终端)
cd frontend
npm run dev
```

访问 http://localhost:5173 查看应用

## 🔑 API 密钥配置

### 高德地图 API
1. 访问 [高德开放平台](https://lbs.amap.com/)
2. 创建应用并获取 Web 服务 API Key
3. 在前端 `.env` 中配置 `VITE_AMAP_API_KEY`
4. 在后端 `.env` 中配置 `AMAP_API_KEY`

### AI 模型 API
#### DeepSeek API
1. 访问 [DeepSeek 平台](https://platform.deepseek.com/)
2. 注册并获取 API Key
3. 在后端 `.env` 中配置 `DEEPSEEK_API_KEY`

#### 通义千问 API
1. 访问 [阿里云百炼平台](https://bailian.console.aliyun.com/)
2. 开通通义千问服务并获取 API Key
3. 在后端 `.env` 中配置 `QWEN_API_KEY`

## 📁 项目结构

```
travel-planner/
├── backend/                    # FastAPI 后端
│   ├── main.py                # 主应用入口
│   ├── models/                # 数据库模型
│   ├── services/              # 业务逻辑
│   ├── requirements.txt       # Python 依赖
│   └── Dockerfile            # Docker 配置
├── frontend/                   # Vue.js 前端
│   ├── src/
│   │   ├── components/        # Vue 组件
│   │   ├── views/            # 页面视图
│   │   ├── services/         # API 服务
│   │   └── utils/            # 工具函数
│   ├── package.json          # Node.js 依赖
│   └── Dockerfile           # Docker 配置
├── .github/workflows/         # GitHub Actions
│   └── docker-build.yml      # 自动构建工作流
├── docker-compose.yml        # Docker Compose 配置
└── README.md                 # 项目文档
```

## 🎯 功能说明

### 地图功能
- **地点搜索**: 支持关键词搜索和坐标查询
- **路径规划**: 步行、驾车、公交多种出行方式
- **地理编码**: 地址与坐标相互转换
- **地图展示**: 交互式地图界面

### AI 规划功能
- **智能推荐**: 基于用户偏好生成行程建议
- **费用估算**: 自动计算交通、住宿、餐饮费用
- **时间优化**: 智能安排游览顺序和时间
- **个性化定制**: 支持特殊需求和偏好设置

### 费用管理功能
- **支出记录**: 分类记录各项费用
- **统计分析**: 支出趋势和分类统计
- **预算管理**: 设置和跟踪预算目标
- **多人分摊**: 支持 AA 制费用计算

### 用户系统功能
- **用户注册**: 邮箱/用户名注册
- **JWT 认证**: 安全的身份验证
- **个人资料**: 用户信息管理
- **数据同步**: 跨设备数据同步

## 📖 API 文档

后端 API 文档可在运行项目后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

主要 API 端点：
```
POST   /api/auth/register          # 用户注册
POST   /api/auth/login             # 用户登录
GET    /api/trips                  # 获取行程列表
POST   /api/trips                  # 创建新行程
GET    /api/trips/{id}             # 获取行程详情
PUT    /api/trips/{id}             # 更新行程
DELETE /api/trips/{id}             # 删除行程
POST   /api/expenses               # 记录费用
GET    /api/expenses/stats         # 费用统计
POST   /api/ai/plan-trip          # AI 行程规划
POST   /api/ai/calculate-expense   # AI 费用计算
```

## 🐳 Docker 部署

### 本地构建
```bash
# 构建并运行组合应用
docker build -t travel-planner .
docker run -d -p 80:80 -p 8000:8000 travel-planner

# 或使用 Docker Compose
docker-compose up -d
```

### 生产部署
项目配置 GitHub Actions 自动构建，推送代码到 main 分支后会自动：
1. 构建 Docker 镜像
2. 推送到阿里云镜像仓库
3. 可手动部署到生产服务器

详细部署说明请参考 [DOCKER_SETUP.md](DOCKER_SETUP.md)

## 🔧 开发说明

### 前端开发
```bash
cd frontend
npm run dev      # 开发服务器
npm run build    # 生产构建
npm run preview  # 预览构建结果
```

### 后端开发
```bash
cd backend
python main.py   # 运行开发服务器
pytest          # 运行测试
```

### 代码规范
- 前端: ESLint + Prettier
- 后端: Black + isort
- Git 提交: Conventional Commits

## 📝 更新日志

### v1.0.0 (2024-01)
- ✨ 基础功能实现
- 🗺️ 地图集成
- 🤖 AI 行程规划
- 💰 费用管理系统
- 👤 用户认证系统

### v1.1.0 (2024-02)
- 🗣️ 语音输入功能
- 📱 移动端优化
- 🐳 Docker 支持
- 🚀 GitHub Actions 自动构建

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## 🐛 问题反馈

如遇到问题，请通过以下方式反馈：
- 提交 GitHub Issue
- 发送邮件至: your-email@example.com
- 加入讨论群组

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- [高德地图](https://lbs.amap.com/) 提供地图服务
- [DeepSeek](https://platform.deepseek.com/) 提供 AI 模型
- [阿里云通义千问](https://bailian.console.aliyun.com/) 提供大语言模型
- [Vue.js](https://vuejs.org/) 前端框架
- [FastAPI](https://fastapi.tiangolo.com/) 后端框架

---

⭐ 如果这个项目对你有帮助，请给个 Star 支持一下！