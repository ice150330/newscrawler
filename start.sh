#!/bin/bash
# 新闻舆情分析系统 - Linux/Mac 启动脚本

echo "========================================"
echo "新闻舆情分析系统启动脚本"
echo "========================================"

cd "$(dirname "$0")/backend"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "[ERROR] 未找到虚拟环境，请先运行以下命令:"
    echo "  cd backend"
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

# 初始化数据库（首次运行）
if [ ! -f "data/news.db" ]; then
    echo "[INFO] 初始化数据库..."
    venv/bin/python run.py init
fi

echo ""
echo "选择启动模式:"
echo "  1. 启动后端 Web 服务"
echo "  2. 启动后端 Celery Worker"  
echo "  3. 启动完整后端 (Web + Worker)"
echo "  4. 启动爬虫 (命令行)"
echo "  5. 运行分析 (命令行)"
echo ""

read -p "请输入选项 (1-5): " choice

case $choice in
    1)
        echo "[INFO] 启动后端 Web 服务..."
        venv/bin/python run.py web --reload
        ;;
    2)
        echo "[INFO] 启动 Celery Worker..."
        venv/bin/python run.py worker
        ;;
    3)
        echo "[INFO] 启动完整后端服务..."
        echo "[INFO] 启动 Web 服务..."
        venv/bin/python run.py web --reload &
        WEB_PID=$!
        sleep 2
        echo "[INFO] 启动 Celery Worker..."
        venv/bin/python run.py worker
        ;;
    4)
        echo "[INFO] 列出可用爬虫:"
        venv/bin/python run.py list
        read -p "请输入爬虫名称 (留空启动全部): " spider_name
        if [ -z "$spider_name" ]; then
            venv/bin/python run.py spider
        else
            venv/bin/python run.py spider $spider_name
        fi
        ;;
    5)
        echo "[INFO] 运行分析任务..."
        venv/bin/python run.py analysis
        ;;
    *)
        echo "[ERROR] 无效选项"
        exit 1
        ;;
esac