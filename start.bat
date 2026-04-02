@echo off
REM 新闻舆情分析系统 - Windows 启动脚本

echo ========================================
echo 新闻舆情分析系统启动脚本
echo ========================================

REM 检查 Python 环境
cd /d "%~dp0backend"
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
if not exist "data\news.db" (
    echo [INFO] 初始化数据库...
    venv\Scripts\python.exe run.py init
)

echo.
echo 选择启动模式:
echo   1. 启动后端 Web 服务
echo   2. 启动后端 Celery Worker
echo   3. 启动完整后端 (Web + Worker)
echo   4. 启动爬虫 (命令行)
echo   5. 运行分析 (命令行)
echo.

set /p choice="请输入选项 (1-5): "

if "%choice%"=="1" (
    echo [INFO] 启动后端 Web 服务...
    venv\Scripts\python.exe run.py web --reload
) else if "%choice%"=="2" (
    echo [INFO] 启动 Celery Worker...
    venv\Scripts\python.exe run.py worker
) else if "%choice%"=="3" (
    echo [INFO] 启动完整后端服务...
    echo [INFO] 启动 Web 服务...
    start "FastAPI" venv\Scripts\python.exe run.py web --reload
    timeout /t 2 /nobreak > nul
    echo [INFO] 启动 Celery Worker...
    venv\Scripts\python.exe run.py worker
) else if "%choice%"=="4" (
    echo [INFO] 列出可用爬虫:
    venv\Scripts\python.exe run.py list
    set /p spider_name="请输入爬虫名称 (留空启动全部): "
    if "%spider_name%"=="" (
        venv\Scripts\python.exe run.py spider
    ) else (
        venv\Scripts\python.exe run.py spider %spider_name%
    )
) else if "%choice%"=="5" (
    echo [INFO] 运行分析任务...
    venv\Scripts\python.exe run.py analysis
) else (
    echo [ERROR] 无效选项
    pause
    exit /b 1
)

pause