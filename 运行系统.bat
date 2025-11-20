@echo off
chcp 65001 >nul
title 商品信息智能解析系统

echo.
echo ========================================
echo    商品信息智能解析系统
echo ========================================
echo.
echo 功能说明：
echo 1. 数据智能解析 - 自动处理Excel数据
echo 2. 透视表生成 - 创建数据透视分析表
echo 3. 自动打开 - 生成后立即查看结果
echo.
echo 使用说明：
echo - 将Excel文件放入inputs文件夹
echo - 选择功能模式开始处理
echo.
echo 正在启动系统...
echo.

set PYTHONIOENCODING=utf-8
python main_large_data.py

echo.
echo 系统运行完成！
pause