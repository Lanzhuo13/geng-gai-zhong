@echo off
title Product Data Analysis System

echo.
echo ========================================
echo    Product Data Analysis System
echo ========================================
echo.
echo 1. Full System (Data Analysis + Pivot Table)
echo 2. Pivot Table Tool Only
echo 3. System Test
echo 4. Exit
echo.

:menu
set /p choice="Please select (1-4): "

if "%choice%"=="1" (
    echo.
    echo Starting Full Data Analysis System...
    python main_large_data.py
    pause
) else if "%choice%"=="2" (
    echo.
    echo Starting Pivot Table Tool...
    python 数据透视表系统集成版.py
    pause
) else if "%choice%"=="3" (
    echo.
    echo Running System Test...
    python 测试集成系统.py
    pause
) else if "%choice%"=="4" (
    exit
) else (
    echo.
    echo Invalid choice, please try again
    goto menu
)