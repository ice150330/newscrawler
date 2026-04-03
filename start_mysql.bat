@echo off
chcp 65001 >nul
echo ========================================
echo 新闻舆情分析系统 - 快速启动
echo ========================================
echo.

echo [1/4] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Python未安装或未添加到PATH
    echo 请安装Python 3.9+
    pause
    exit /b 1
)
echo ✓ Python已安装

echo.
echo [2/4] 检查MySQL服务...
sc query mysql >nul 2>&1
if errorlevel 1 (
    echo ⚠ MySQL服务未找到
    echo 请确保MySQL已安装并启动
    echo.
    echo 启动MySQL: net start mysql
    pause
    exit /b 1
)
echo ✓ MySQL服务运行中

echo.
echo [3/4] 激活虚拟环境...
cd backend
if not exist "venv\Scripts\activate.bat" (
    echo ✗ 虚拟环境不存在
    echo 请先运行: python -m venv venv
    pause
    exit /b 1
)
call venv\Scripts\activate.bat
echo ✓ 虚拟环境已激活

echo.
echo [4/4] 测试MySQL连接...
python test_mysql.py
if errorlevel 1 (
    echo.
    echo ⚠ MySQL连接测试失败
    echo 请运行: python init_mysql.py
    pause
    exit /b 1
)
echo ✓ MySQL连接正常

echo.
echo ========================================
echo 启动后端服务...
echo ========================================
echo 后端地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo ========================================
echo.
echo 按 Ctrl+C 停止服务
echo.

python run.py