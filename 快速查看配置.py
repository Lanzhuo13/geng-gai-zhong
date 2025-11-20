#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from config.unified_config import get_config

def show_current_config():
    """显示当前配置"""
    config = get_config()
    
    print('📋 当前配置状态:')
    print('=' * 45)
    print(f'🎯 透视表模式: {config.pivot["integration"]["default_mode"]}')
    print(f'⚡ 自动生成: {config.pivot["integration"]["auto_generate"]}')
    print(f'🔤 自动打开: {config.pivot["output"]["auto_open"]}')
    print(f'📏 自动调列宽: {config.pivot["column_width"]["auto_adjust"]}')
    print(f'📄 文本换行控制: {"关闭" if config.pivot["column_width"]["no_wrap_text"] else "开启"}')
    print(f'🔢 0值显示: "{config.pivot["value_display"]["zero_display"]}"')
    print(f'🈳 空值显示: "{config.pivot["value_display"]["null_display"]}"')
    print(f'📁 输入目录: {config.get_path("directories.inputs")}')
    print(f'📁 输出目录: {config.get_path("directories.outputs")}')
    print('=' * 45)
    
    if config.pivot["column_width"]["no_wrap_text"]:
        print('💡 类型、图案、颜色列已禁用自动换行')
    else:
        print('💡 类型、图案、颜色列使用自动换行')

if __name__ == "__main__":
    show_current_config()
    input("按回车键退出...")