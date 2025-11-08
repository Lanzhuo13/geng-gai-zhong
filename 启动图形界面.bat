@echo off
chcp 65001 >nul
echo ====================================
echo   商品信息智能解析系统 - 图形界面
echo ====================================
echo.

echo 正在检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未检测到Python，请先安装Python 3.8+
    echo 下载地址：https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python环境正常
echo.

echo 正在启动图形界面...
python gui_interface.py

echo.
echo ====================================
echo   图形界面已关闭
echo ====================================
echo 按任意键退出...
pause >nul