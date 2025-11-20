@echo off
chcp 65001 >nul
title 商品信息智能解析系统 - 系统管理

echo ========================================
echo    商品信息智能解析系统 - 系统管理
echo ========================================
echo.
echo 🌟 管理功能：
echo 1. 🔧 配置管理 - 统一管理系统配置
echo 2. 🔄 配置迁移 - 迁移旧配置到新系统
echo 3. 📊 数据解析 - 运行完整数据解析系统
echo 4. 📈 透视表工具 - 独立透视表功能
echo 5. 🧪 系统测试 - 测试系统功能
echo 6. 📤 导出配置 - 导出当前配置
echo 7. 📥 导入配置 - 导入配置文件
echo 8. 🔍 查看配置 - 查看当前配置状态
echo 9. ❌ 退出
echo.
echo 💡 推荐首次使用运行配置迁移
echo.

set PYTHONIOENCODING=utf-8

:menu
echo.
echo 请选择功能 (1-9):
set /p choice="请输入选择: "

if "%choice%"=="1" (
    echo.
    echo 🔧 启动配置管理工具...
    echo 💡 可以图形化管理系统所有配置
    echo.
    python 配置管理工具.py
    pause
    goto menu
) else if "%choice%"=="2" (
    echo.
    echo 🔄 运行配置迁移工具...
    echo 💡 将现有配置迁移到统一配置系统
    echo.
    python 迁移配置到统一配置.py
    pause
    goto menu
) else if "%choice%"=="3" (
    echo.
    echo 📊 启动数据解析系统...
    echo 📋 将Excel文件放入 'inputs' 文件夹
    echo 🔄 系统将自动解析数据并生成透视表
    echo.
    python main_large_data.py
    pause
    goto menu
) else if "%choice%"=="4" (
    echo.
    echo 📈 启动透视表工具...
    echo 💡 支持优化版和标准版两种模式
    echo.
    python 数据透视表系统集成版.py
    pause
    goto menu
) else if "%choice%"=="5" (
    echo.
    echo 🧪 运行系统测试...
    echo 🔍 检查所有模块和功能是否正常
    echo.
    python 测试集成系统.py
    pause
    goto menu
) else if "%choice%"=="6" (
    echo.
    echo 📤 导出当前配置...
    echo 💡 将当前配置导出到文件
    echo.
    set PYTHONIOENCODING=utf-8 && python -c "
from config.unified_config import get_config
import os
from datetime import datetime

config = get_config()
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
export_path = config.export_config()
if export_path:
    print(f'✅ 配置已导出到: {export_path}')
else:
    print('❌ 导出失败')
"
    pause
    goto menu
) else if "%choice%"=="7" (
    echo.
    echo 📥 导入配置文件...
    echo 📁 请提供配置文件的完整路径
    echo.
    set /p config_path="请输入配置文件路径: "
    if "%config_path%"=="" (
        echo ❌ 路径不能为空
    ) else (
        set PYTHONIOENCODING=utf-8 && python -c "
import json
import os
from config.unified_config import get_config

config_path = '%config_path%'
if os.path.exists(config_path):
    try:
        config = get_config()
        with open(config_path, 'r', encoding='utf-8') as f:
            imported_config = json.load(f)
        config._deep_update(imported_config)
        config.save_user_preferences()
        print('✅ 配置导入成功')
    except Exception as e:
        print(f'❌ 导入失败: {str(e)}')
else:
    print('❌ 文件不存在')
"
    )
    pause
    goto menu
) else if "%choice%"=="8" (
    echo.
    echo 🔍 查看当前配置状态...
    echo.
    set PYTHONIOENCODING=utf-8 && python -c "
from config.unified_config import get_config

config = get_config()
config.print_config_summary()

print()
print('📊 透视表配置详情:')
print(f'   • 默认模式: {config.pivot[\"integration\"][\"default_mode\"]}')
print(f'   • 自动生成: {config.pivot[\"integration\"][\"auto_generate\"]}')
print(f'   • 自动打开: {config.pivot[\"output\"][\"auto_open\"]}')
print(f'   • 自动调列宽: {config.pivot[\"column_width\"][\"auto_adjust\"]}')
print(f'   • 0值显示: \"{config.pivot[\"value_display\"][\"zero_display\"]}\"')
print(f'   • 空值显示: \"{config.pivot[\"value_display\"][\"null_display\"]}\"')

print()
print('📁 路径配置:')
print(f'   • 输入目录: {config.get_path(\"directories.inputs\")}')
print(f'   • 输出目录: {config.get_path(\"directories.outputs\")}')
print(f'   • 备份目录: {config.get_path(\"directories.backup\")}')

print()
print('🎨 界面配置:')
print(f'   • 显示进度: {config.ui[\"console\"][\"show_progress\"]}')
print(f'   • 显示统计: {config.ui[\"console\"][\"show_statistics\"]}')
print(f'   • 彩色输出: {config.ui[\"console\"][\"colored_output\"]}')
print(f'   • 完成后暂停: {config.ui[\"console\"][\"pause_on_completion\"]}')
"
    pause
    goto menu
) else if "%choice%"=="9" (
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