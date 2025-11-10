#!/bin/bash

# Docker 快速启动脚本

set -e

echo "🚀 AI Travel Planner Docker 启动脚本"
echo "=================================="

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装，请先安装 Docker"
    exit 1
fi

# 检查 Docker Compose 是否安装
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose 未安装，请先安装 Docker Compose"
    exit 1
fi

# 显示菜单
echo "请选择启动方式："
echo "1. 单独启动后端服务 (端口 8000)"
echo "2. 单独启动前端服务 (端口 80)"
echo "3. 启动组合服务 (前端端口 8080, 后端端口 8001)"
echo "4. 启动所有服务 (前后端分离)"
echo "5. 停止所有服务"
echo "6. 查看日志"
echo "7. 清理数据"

read -p "请输入选项 (1-7): " choice

case $choice in
    1)
        echo "🏗️  构建并启动后端服务..."
        docker-compose up -d backend
        echo "✅ 后端服务已启动，访问: http://localhost:8000"
        ;;
    2)
        echo "🏗️  构建并启动前端服务..."
        docker-compose up -d frontend
        echo "✅ 前端服务已启动，访问: http://localhost"
        ;;
    3)
        echo "🏗️  构建并启动组合服务..."
        docker-compose --profile combined up -d combined
        echo "✅ 组合服务已启动"
        echo "🌐 前端访问: http://localhost:8080"
        echo "🔧 API 访问: http://localhost:8001"
        ;;
    4)
        echo "🏗️  构建并启动所有服务..."
        docker-compose up -d
        echo "✅ 所有服务已启动"
        echo "🌐 前端访问: http://localhost"
        echo "🔧 API 访问: http://localhost:8000"
        ;;
    5)
        echo "🛑 停止所有服务..."
        docker-compose down
        echo "✅ 所有服务已停止"
        ;;
    6)
        echo "📋 查看服务日志..."
        echo "选择要查看的服务："
        echo "1. 后端服务"
        echo "2. 前端服务"
        echo "3. 组合服务"
        echo "4. 所有服务"
        
        read -p "请输入选项 (1-4): " log_choice
        
        case $log_choice in
            1)
                docker-compose logs -f backend
                ;;
            2)
                docker-compose logs -f frontend
                ;;
            3)
                docker-compose logs -f combined
                ;;
            4)
                docker-compose logs -f
                ;;
            *)
                echo "❌ 无效选项"
                ;;
        esac
        ;;
    7)
        echo "🧹 清理数据..."
        read -p "确定要清理所有数据吗？这将删除数据库和上传的文件 (y/N): " confirm
        if [[ $confirm == "y" || $confirm == "Y" ]]; then
            docker-compose down -v
            echo "✅ 数据已清理"
        else
            echo "❌ 取消清理"
        fi
        ;;
    *)
        echo "❌ 无效选项"
        exit 1
        ;;
esac

echo ""
echo "🎉 操作完成！"
echo ""
echo "📋 常用命令："
echo "  查看状态: docker-compose ps"
echo "  停止服务: docker-compose down"
echo "  重启服务: docker-compose restart"
echo "  查看日志: docker-compose logs -f [service-name]"
echo ""
echo "📖 更多信息请查看 DOCKER_SETUP.md"