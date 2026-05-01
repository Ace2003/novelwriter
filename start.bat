@echo off
echo ========================================
echo   女频短篇小说生成器启动器
echo ========================================
echo.

echo 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo 检查依赖...
pip show openai >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)

echo.
echo ========================================
echo  配置说明:
echo ========================================
echo 1. 获取 API Key: https://platform.xiaomimimo.com
echo 2. 在 .env 文件中配置 MIMO_API_KEY=你的密钥
echo 3. 或者在启动后在侧边栏输入 API Key
echo.

if not exist ".env" (
    echo 正在创建 .env 文件...
    copy .env.example .env >nul
    echo 请编辑 .env 文件，填入你的 API Key
)

echo.
echo 正在启动服务器...
echo 启动后请在浏览器中访问: http://localhost:8501
echo.
echo ========================================
echo.

streamlit run app.py --server.port=8501

pause
