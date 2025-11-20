#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# 独立验证PivotConfig的no_wrap_columns设置

import sys
import os
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_pivot_config():
    print("🔍 独立测试PivotConfig")
    
    try:
        from config.unified_config import get_config
        unified_config = get_config()
        print(f"✅ 统一配置加载成功")
        print(f"   no_wrap_text: {unified_config.pivot['column_width']['no_wrap_text']}")
        print(f"   target_columns: {unified_config.pivot['column_width']['target_columns']}")
        
    except Exception as e:
        print(f"❌ 统一配置加载失败: {e}")
        return
    
    try:
        from modules.pivot_table_module.static_pivot_generator import PivotConfig
        
        # 手动创建PivotConfig并查看过程
        config = PivotConfig.__new__(PivotConfig)  # 创建但不调用__init__
        
        # 手动调用_load_from_unified_config
        config._load_from_unified_config()
        
        print(f"✅ PivotConfig加载完成")
        print(f"   no_wrap_columns: {config.no_wrap_columns}")
        print(f"   类型: {type(config.no_wrap_columns)}")
        
        # 验证
        expected = ['类型', '图案', '颜色']
        if set(config.no_wrap_columns) == set(expected):
            print("🎉 配置验证成功！")
        else:
            print(f"❌ 配置验证失败！期望: {expected}, 实际: {config.no_wrap_columns}")
        
    except Exception as e:
        print(f"❌ PivotConfig测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_pivot_config()