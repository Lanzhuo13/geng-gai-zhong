@echo off
chcp 65001 >nul
title 数据透视表生成工具

echo.
echo ========================================
echo    数据透视表生成工具
echo ========================================
echo.
echo 功能特色：
echo * 配置解耦 - 完全自定义所有参数
echo * 0值自定义 - 灵活的显示格式
echo * 公式校验 - 自动检测数据异常  
echo * 自动打开 - 生成后立即查看
echo.
echo 正在启动透视表工具...
echo.

python 数据透视表系统集成版.py

echo.
echo 操作完成！
pause