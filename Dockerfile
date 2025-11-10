# 多阶段构建：前端构建阶段
FROM node:20-alpine as frontend-build

# 设置工作目录
WORKDIR /app/frontend

# 安装必要的构建工具
RUN apk add --no-cache python3 make g++

# 复制 package.json 和 package-lock.json
COPY frontend/package*.json ./

# 安装依赖（包括可选依赖）
RUN npm ci --include=optional

# 复制前端源代码并构建
COPY frontend/ ./
RUN npm run build

# 后端构建阶段
FROM python:3.11-slim as backend-build

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制后端依赖
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# 复制后端代码
COPY backend/ ./

# 最终生产镜像
FROM python:3.11-slim

# 安装 nginx 和必要的系统工具
RUN apt-get update && apt-get install -y \
    nginx \
    wget \
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 复制 Python 依赖
COPY --from=backend-build /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=backend-build /usr/local/bin /usr/local/bin

# 复制后端代码
COPY --from=backend-build /app ./backend

# 复制前端构建结果到 nginx 目录
COPY --from=frontend-build /app/frontend/dist /usr/share/nginx/html

# 复制 nginx 配置
COPY nginx-combined.conf /etc/nginx/nginx.conf

# 创建 uploads 目录
RUN mkdir -p /app/backend/uploads

# 暴露端口
EXPOSE 80 8000

# 创建启动脚本
RUN echo '#!/bin/bash\n\
# 启动 nginx\n\
nginx\n\
# 启动后端服务\n\
cd /app/backend\n\
uvicorn main:app --host 0.0.0.0 --port 8000 --reload\n\
' > /app/start.sh && chmod +x /app/start.sh

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost/ || exit 1

# 启动脚本
CMD ["/app/start.sh"]