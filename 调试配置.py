#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from config.unified_config import get_config

def debug_config():
    config = get_config()
    pivot_config = config.pivot
    column_config = pivot_config['column_width']
    
    print("🔍 统一配置调试:")
    print(f"no_wrap_text: {column_config.get('no_wrap_text', 'NOT_FOUND')}")
    print(f"target_columns: {column_config.get('target_columns', 'NOT_FOUND')}")
    
    no_wrap_text = column_config.get('no_wrap_text', False)
    if no_wrap_text:
        no_wrap_columns = column_config['target_columns']
    else:
        no_wrap_columns = []
    
    print(f"计算出的no_wrap_columns: {no_wrap_columns}")

if __name__ == "__main__":
    debug_config()