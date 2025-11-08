@echo off
chcp 65001 >nul
echo ====================================
echo   商品信息智能解析系统 - 自动运行脚本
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

echo 正在检查依赖包...
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo ⚠️ 依赖包安装可能有问题，但继续尝试运行...
)

echo.
echo 正在启动商品信息智能解析系统...
echo.

python main_large_data.py

echo.
echo ====================================
echo   处理完成！
echo ====================================
echo 结果文件保存在 outputs 文件夹中

rem 查找并打开最新的Excel文件
for /f "delims=" %%i in ('dir /b /o-d "outputs\*.xlsx" 2^>nul') do (
    echo 正在打开最新生成的文件: %%i
    start "" "outputs\%%i"
    goto :file_opened
)

:file_opened
echo.
echo 按任意键退出...
pause >nul
