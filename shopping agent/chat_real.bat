@echo off
REM AI购物助手 - 真实MCP数据版
REM 使用真正的MCP web_reader获取实时网络数据

echo.
echo ============================================
echo   AI购物助手 - 真实MCP数据版
echo ============================================
echo.
echo 正在启动...
echo.

REM 检查Node.js是否安装（MCP需要）
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [错误] 需要安装Node.js才能使用MCP功能
    echo 请从 https://nodejs.org/ 下载安装
    pause
    exit /b 1
)

REM 运行真实MCP版本的购物助手
python chat_real.py

pause
