#!/bin/bash
# 新闻舆情分析系统 - Linux/Mac 启动脚本

echo "========================================"
echo "新闻舆情分析系统"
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
if [ ! -f "data/news_crawler.db" ]; then
    echo "[INFO] 初始化数据库..."
    venv/bin/python run.py --init
fi

echo ""
echo "启动后端服务..."
echo "访问地址: http://localhost:8000"
echo "API文档: http://localhost:8000/docs"
echo ""

venv/bin/python run.py