#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试路径修复
"""

import os
import sys

# 添加项目根目录到sys.path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_path_conversion():
    """测试路径转换功能"""
    print("🔧 测试路径转换功能")
    
    # 测试相对路径
    relative_path = "outputs/测试文件.xlsx"
    abs_path = os.path.abspath(relative_path)
    
    print(f"   相对路径: {relative_path}")
    print(f"   绝对路径: {abs_path}")
    print(f"   当前工作目录: {os.getcwd()}")
    
    # 测试文件不存在的情况
    if not os.path.exists(abs_path):
        print(f"   ⚠️  测试文件不存在（这是正常的）")
    else:
        print(f"   ✅ 文件存在")
    
    print()
    return abs_path

def test_encoding():
    """测试编码设置"""
    print("🔧 测试编码设置")
    
    # 测试Python的编码设置
    import locale
    print(f"   系统默认编码: {locale.getpreferredencoding()}")
    print(f"   文件系统编码: {sys.getfilesystemencoding()}")
    
    # 测试中文输出
    chinese_text = "商品信息智能解析系统 - 数据透视表"
    print(f"   中文测试: {chinese_text}")
    
    print()
    return True

if __name__ == "__main__":
    print("🧪 路径和编码修复测试")
    print("=" * 50)
    print()
    
    try:
        # 测试路径转换
        test_path = test_path_conversion()
        
        # 测试编码
        test_encoding()
        
        print("✅ 所有测试完成")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
    
    input("按回车键退出...")