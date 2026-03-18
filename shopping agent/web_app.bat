@echo off
chcp 65001 > nul
echo ================================================
echo    🛒 AI购物助手 - 网页版启动器
echo ================================================
echo.
echo 正在启动Streamlit服务器...
echo 浏览器将自动打开网页界面
echo.
echo 按 Ctrl+C 停止服务器
echo ================================================
echo.

streamlit run web_app.py

pause
