# 使用 Node.js 作为基础镜像进行构建
FROM node:20-alpine as build-stage

# 设置工作目录
WORKDIR /app

# 安装必要的构建工具
RUN apk add --no-cache python3 make g++

# 复制 package.json 和 package-lock.json
COPY package*.json ./

# 安装依赖（包括可选依赖）
RUN npm ci --include=optional

# 复制前端源代码并构建
COPY . .
RUN npm run build

# 使用 nginx 作为生产环境服务器
FROM nginx:alpine as production-stage

# 复制构建结果到 nginx
COPY --from=build-stage /app/dist /usr/share/nginx/html

# 复制 nginx 配置文件
COPY nginx.conf /etc/nginx/nginx.conf

# 暴露端口
EXPOSE 80

# 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost/ || exit 1

# 启动 nginx
CMD ["nginx", "-g", "daemon off;"]