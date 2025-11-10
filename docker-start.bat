@echo off
REM Docker 快速启动脚本 (Windows)

echo 🚀 AI Travel Planner Docker 启动脚本
echo ==================================

REM 检查 Docker 是否安装
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker 未安装，请先安装 Docker
    pause
    exit /b 1
)

REM 检查 Docker Compose 是否安装
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose 未安装，请先安装 Docker Compose
    pause
    exit /b 1
)

:menu
echo.
echo 请选择启动方式：
echo 1. 单独启动后端服务 (端口 8000)
echo 2. 单独启动前端服务 (端口 80)
echo 3. 启动组合服务 (前端端口 8080, 后端端口 8001)
echo 4. 启动所有服务 (前后端分离)
echo 5. 停止所有服务
echo 6. 查看日志
echo 7. 清理数据
echo 8. 退出

set /p choice=请输入选项 (1-8): 

if "%choice%"=="1" goto start_backend
if "%choice%"=="2" goto start_frontend
if "%choice%"=="3" goto start_combined
if "%choice%"=="4" goto start_all
if "%choice%"=="5" goto stop_all
if "%choice%"=="6" goto view_logs
if "%choice%"=="7" goto cleanup
if "%choice%"=="8" goto end

echo ❌ 无效选项
goto menu

:start_backend
echo 🏗️  构建并启动后端服务...
docker-compose up -d backend
echo ✅ 后端服务已启动，访问: http://localhost:8000
echo.
goto menu

:start_frontend
echo 🏗️  构建并启动前端服务...
docker-compose up -d frontend
echo ✅ 前端服务已启动，访问: http://localhost
echo.
goto menu

:start_combined
echo 🏗️  构建并启动组合服务...
docker-compose --profile combined up -d combined
echo ✅ 组合服务已启动
echo 🌐 前端访问: http://localhost:8080
echo 🔧 API 访问: http://localhost:8001
echo.
goto menu

:start_all
echo 🏗️  构建并启动所有服务...
docker-compose up -d
echo ✅ 所有服务已启动
echo 🌐 前端访问: http://localhost
echo 🔧 API 访问: http://localhost:8000
echo.
goto menu

:stop_all
echo 🛑 停止所有服务...
docker-compose down
echo ✅ 所有服务已停止
echo.
goto menu

:view_logs
echo.
echo 📋 查看服务日志...
echo 选择要查看的服务：
echo 1. 后端服务
echo 2. 前端服务
echo 3. 组合服务
echo 4. 所有服务
echo 5. 返回主菜单

set /p log_choice=请输入选项 (1-5): 

if "%log_choice%"=="1" docker-compose logs -f backend
if "%log_choice%"=="2" docker-compose logs -f frontend
if "%log_choice%"=="3" docker-compose logs -f combined
if "%log_choice%"=="4" docker-compose logs -f
if "%log_choice%"=="5" goto menu

echo.
goto menu

:cleanup
echo 🧹 清理数据...
set /p confirm=确定要清理所有数据吗？这将删除数据库和上传的文件 (y/N): 
if /i "%confirm%"=="y" (
    docker-compose down -v
    echo ✅ 数据已清理
) else (
    echo ❌ 取消清理
)
echo.
goto menu

:end
echo.
echo 🎉 操作完成！
echo.
echo 📋 常用命令：
echo   查看状态: docker-compose ps
echo   停止服务: docker-compose down
echo   重启服务: docker-compose restart
echo   查看日志: docker-compose logs -f [service-name]
echo.
echo 📖 更多信息请查看 DOCKER_SETUP.md
echo.
pause