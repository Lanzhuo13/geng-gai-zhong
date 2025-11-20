@echo off
chcp 65001 >nul
title 商品信息智能解析系统 - 完整版

echo ========================================
echo    商品信息智能解析系统 - 完整版
echo ========================================
echo.
echo 🌟 系统特色：
echo 1. 📊 数据智能解析 - 自动识别、合并、排序
echo 2. 📈 优化版透视表 - 配置解耦、公式校验、自动打开
echo 3. 📊 标准版透视表 - 稳定可靠、兼容性好
echo 4. 🔄 智能模式选择 - 根据数据特征推荐最佳方案
echo 5. 🎯 自动生成 - 数据解析后自动生成透视表
echo.
echo 🚀 启动选项：
echo 方法1：直接运行完整系统（推荐）
echo 方法2：仅启动透视表工具
echo 方法3：系统配置和测试
echo.

set PYTHONIOENCODING=utf-8

:menu
echo.
echo 请选择启动模式：
echo 1. 🌟 完整数据解析系统（数据解析+透视表）
echo 2. 📊 仅透视表工具（独立使用）
echo 3. 🔧 系统配置管理
echo 4. 🧪 系统测试工具
echo 5. ❌ 退出
echo.

set /p choice="请输入选择 (1-5): "

if "%choice%"=="1" (
    echo.
    echo 🌟 启动完整数据解析系统...
    echo 📋 将Excel文件放入 'inputs' 文件夹
    echo 🔄 系统将自动解析数据并生成透视表
    echo.
    python main_large_data.py
    pause
) else if "%choice%"=="2" (
    echo.
    echo 📊 启动透视表工具...
    echo 💡 支持优化版和标准版两种模式
    echo.
    python 数据透视表系统集成版.py
    pause
) else if "%choice%"=="3" (
    echo.
    echo 🔧 系统配置管理...
    set PYTHONIOENCODING=utf-8 && python -c "from config.pivot_integration_config import pivot_integration_config; import json; print('📋 当前透视表集成配置:'); print(f'   默认模式: {pivot_integration_config.default_mode}'); print(f'   自动生成: {pivot_integration_config.integration_options.get(\\\"auto_generate\\\", True)}'); print(f'   错误降级: {pivot_integration_config.integration_options.get(\\\"error_fallback\\\", True)}'); print(f'   详细日志: {pivot_integration_config.integration_options.get(\\\"log_details\\\", True)}'); print(); pivot_integration_config.save_user_preferences(); print('✅ 用户偏好已保存到配置文件'); print(); print('📝 配置文件位置: config/user_pivot_preferences.json'); print('💡 您可以手动编辑此文件来自定义配置')"
    pause
) else if "%choice%"=="4" (
    echo.
    echo 🧪 运行系统测试...
    echo 🔍 检查所有模块和功能是否正常
    echo.
    set PYTHONIOENCODING=utf-8 && python 测试集成系统.py
    pause
) else if "%choice%"=="5" (
    echo.
    echo 👋 感谢使用，再见！
    echo.
    timeout /t 2 >nul
    exit
) else (
    echo.
    echo ❌ 无效选择，请重新输入
    goto menu
)