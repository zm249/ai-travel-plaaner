# Docker 部署指南

## 概述

本项目支持通过 Docker 容器化部署，包括前端 Vue.js 应用和后端 FastAPI 应用。GitHub Actions 会自动构建 Docker 镜像并推送到阿里云镜像仓库。

## 项目结构

```
.
├── backend/
│   ├── Dockerfile              # 后端 Dockerfile
│   ├── .dockerignore          # 后端 Docker 忽略文件
│   └── ...                    # 后端代码
├── frontend/
│   ├── Dockerfile              # 前端 Dockerfile
│   ├── nginx.conf             # 前端 nginx 配置
│   ├── .dockerignore          # 前端 Docker 忽略文件
│   └── ...                    # 前端代码
├── .github/workflows/
│   └── docker-build.yml       # GitHub Actions 工作流
├── Dockerfile                  # 组合应用 Dockerfile
├── nginx-combined.conf         # 组合应用 nginx 配置
└── DOCKER_SETUP.md            # 本文件
```

## 阿里云镜像仓库配置

### 1. 创建阿里云镜像仓库

1. 登录阿里云控制台
2. 进入「容器镜像服务」
3. 创建命名空间（如：`travel-planner`）
4. 创建镜像仓库：
   - `travel-planner-backend`（后端镜像）
   - `travel-planner-frontend`（前端镜像）
   - `travel-planner`（组合镜像）

### 2. 配置 GitHub Secrets

在 GitHub 仓库中设置以下 Secrets：

- `ALIYUN_USERNAME`: 阿里云账号用户名
- `ALIYUN_PASSWORD`: 阿里云镜像仓库密码（或访问令牌）

### 3. 修改工作流配置

编辑 `.github/workflows/docker-build.yml`：

```yaml
env:
  ALIYUN_REGISTRY: registry.cn-hangzhou.aliyuncs.com
  ALIYUN_NAMESPACE: your-namespace  # 替换为你的命名空间
```

## 本地构建和测试

### 构建后端镜像

```bash
cd backend
docker build -t travel-planner-backend .
```

### 构建前端镜像

```bash
cd frontend
docker build -t travel-planner-frontend .
```

### 构建组合镜像

```bash
docker build -t travel-planner .
```

### 运行容器

#### 单独运行后端

```bash
docker run -d -p 8000:8000 --name backend travel-planner-backend
```

#### 单独运行前端

```bash
docker run -d -p 80:80 --name frontend travel-planner-frontend
```

#### 运行组合应用

```bash
docker run -d -p 80:80 -p 8000:8000 --name app travel-planner
```

## Docker Compose 配置

创建 `docker-compose.yml`：

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///travel_planner.db
      - JWT_SECRET_KEY=your-secret-key
    volumes:
      - ./data:/app/uploads
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped

  combined:
    build: .
    ports:
      - "80:80"
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///app/backend/travel_planner.db
      - JWT_SECRET_KEY=your-secret-key
    volumes:
      - ./data:/app/backend/uploads
    restart: unless-stopped
```

## 环境变量配置

### 后端环境变量

- `DATABASE_URL`: 数据库连接字符串
- `JWT_SECRET_KEY`: JWT 密钥
- `AMAP_API_KEY`: 高德地图 API 密钥
- `DEEPSEEK_API_KEY`: DeepSeek API 密钥
- `QWEN_API_KEY`: 通义千问 API 密钥

### 前端环境变量

前端在构建时会嵌入环境变量，可以在 `vite.config.js` 中配置。

## 部署步骤

### 1. 推送到 GitHub

```bash
git add .
git commit -m "Add Docker support and GitHub Actions"
git push origin main
```

### 2. GitHub Actions 自动构建

推送后，GitHub Actions 会自动：
1. 构建后端镜像
2. 构建前端镜像
3. 构建组合镜像
4. 推送到阿里云镜像仓库

### 3. 在服务器上拉取和运行

```bash
# 登录阿里云镜像仓库
docker login registry.cn-hangzhou.aliyuncs.com

# 拉取镜像
docker pull registry.cn-hangzhou.aliyuncs.com/your-namespace/travel-planner:latest

# 运行容器
docker run -d -p 80:80 -p 8000:8000 --name travel-planner \
  -e DATABASE_URL="sqlite:///app/backend/travel_planner.db" \
  -e JWT_SECRET_KEY="your-secret-key" \
  -v $(pwd)/data:/app/backend/uploads \
  registry.cn-hangzhou.aliyuncs.com/your-namespace/travel-planner:latest
```

## 监控和日志

### 查看容器日志

```bash
# 查看实时日志
docker logs -f travel-planner

# 查看最近100行日志
docker logs --tail 100 travel-planner
```

### 健康检查

容器包含健康检查配置，可以通过以下命令查看状态：

```bash
docker ps
docker inspect travel-planner | grep -A 10 Health
```

## 故障排除

### 构建失败

1. 检查网络连接
2. 确认阿里云镜像仓库凭据正确
3. 查看 GitHub Actions 日志

### 运行失败

1. 检查端口冲突
2. 确认环境变量配置正确
3. 查看容器日志：`docker logs container-name`

### 性能优化

1. 使用多阶段构建减小镜像大小
2. 配置适当的缓存策略
3. 使用 CDN 加速静态资源

## 安全建议

1. 使用强密码和访问令牌
2. 定期更新基础镜像
3. 配置防火墙规则
4. 使用 HTTPS 证书
5. 定期备份数据

## 更新和维护

### 更新应用

1. 修改代码并推送到 GitHub
2. GitHub Actions 会自动构建新镜像
3. 在服务器上拉取新镜像并重启容器

### 数据备份

```bash
# 备份数据库和上传文件
docker exec travel-planner tar -czf /tmp/backup.tar.gz /app/backend/travel_planner.db /app/backend/uploads
docker cp travel-planner:/tmp/backup.tar.gz ./backup-$(date +%Y%m%d).tar.gz
```

## 支持

如有问题，请查看：
- GitHub Actions 构建日志
- 容器运行日志
- 阿里云镜像仓库状态