#!/bin/bash

echo "========================================"
echo "  LOF基金数据API服务启动脚本"
echo "========================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未检测到Python3，请先安装Python 3.10+"
    exit 1
fi

echo "[1/3] 检查依赖包..."
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "[提示] 正在安装API相关依赖..."
    pip3 install fastapi uvicorn pydantic
    if [ $? -ne 0 ]; then
        echo "[错误] 依赖安装失败"
        exit 1
    fi
fi

echo "[2/3] 检查数据库文件..."
if [ ! -f "lof_funds.db" ]; then
    echo "[警告] 数据库文件不存在，正在初始化..."
    python3 main.py init
    if [ $? -ne 0 ]; then
        echo "[错误] 数据库初始化失败"
        exit 1
    fi
    
    echo "[提示] 建议先执行数据同步: python3 main.py sync"
    read -p "是否现在开始同步数据? (y/n): " choice
    if [ "$choice" = "y" ] || [ "$choice" = "Y" ]; then
        python3 main.py sync
    fi
fi

echo "[3/3] 启动API服务..."
echo ""
echo "========================================"
echo "  API服务信息"
echo "========================================"
echo "  地址: http://localhost:8000"
echo "  文档: http://localhost:8000/docs"
echo "  ReDoc: http://localhost:8000/redoc"
echo "========================================"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

python3 api_server.py
