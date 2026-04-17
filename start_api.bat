@echo off
chcp 65001 >nul
echo ========================================
echo   LOF基金数据API服务启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.10+
    pause
    exit /b 1
)

echo [1/3] 检查依赖包...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装API相关依赖...
    pip install fastapi uvicorn pydantic
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)

echo [2/3] 检查数据库文件...
if not exist "lof_funds.db" (
    echo [警告] 数据库文件不存在，正在初始化...
    python main.py init
    if errorlevel 1 (
        echo [错误] 数据库初始化失败
        pause
        exit /b 1
    )
    
    echo [提示] 建议先执行数据同步: python main.py sync
    choice /C YN /M "是否现在开始同步数据"
    if errorlevel 2 goto skip_sync
    python main.py sync
    :skip_sync
)

echo [3/3] 启动API服务...
echo.
echo ========================================
echo   API服务信息
echo ========================================
echo   地址: http://localhost:8000
echo   文档: http://localhost:8000/docs
echo   ReDoc: http://localhost:8000/redoc
echo ========================================
echo.
echo 按 Ctrl+C 停止服务
echo.

python api_server.py

pause
