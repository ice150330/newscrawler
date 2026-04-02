@echo off
REM 新闻舆情分析系统 - Windows 启动脚本

echo ========================================
echo 新闻舆情分析系统
echo ========================================

cd /d "%~dp0backend"

REM 检查虚拟环境
if not exist "venv\Scripts\python.exe" (
    echo [ERROR] 未找到虚拟环境，请先运行以下命令:
    echo   cd backend
    echo   python -m venv venv
    echo   venv\Scripts\activate
    echo   pip install -r requirements.txt
    pause
    exit /b 1
)

REM 初始化数据库（首次运行）
if not exist "data\news_crawler.db" (
    echo [INFO] 初始化数据库...
    venv\Scripts\python.exe run.py --init
)

echo.
echo 启动后端服务...
echo 访问地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.

venv\Scripts\python.exe run.py

pause