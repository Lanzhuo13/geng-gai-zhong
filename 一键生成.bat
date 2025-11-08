@echo off
chcp 65001 >nul
echo 商品信息智能解析系统 - 静态数据透视表生成器
echo ===========================================

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.7+
    pause
    exit /b 1
)

REM 检查输入文件
echo.
echo 检查输入文件...
if not exist "inputs" (
    echo 创建inputs目录
    mkdir inputs
)

if not exist "outputs" (
    echo 创建outputs目录
    mkdir outputs
)

REM 列出可用的输入文件
echo.
echo 可用的输入文件:
dir /b inputs\*.xlsx 2>nul
if errorlevel 1 (
    echo 未找到Excel文件，请将文件放入inputs目录
    echo 文件要求: 必须包含[类型, 图案, 颜色, 规格, 数量, 备注]列
    pause
    exit /b 1
)

REM 运行生成器
echo.
echo 开始生成静态数据透视表...
python 使用示例.py

echo.
echo 处理完成！
echo 生成的文件保存在 outputs 目录中
echo.
pause