#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试文本换行设置
"""

import os
import sys
import pandas as pd

# 添加项目根目录到sys.path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_text_wrapping_config():
    """测试文本换行配置"""
    print("📄 测试文本换行设置")
    print("=" * 50)
    
    try:
        from config.unified_config import get_config
        config = get_config()
        
        print("🔧 当前换行配置:")
        no_wrap_text = config.pivot['column_width']['no_wrap_text']
        target_columns = config.pivot['column_width']['target_columns']
        
        print(f"   • 禁用换行: {no_wrap_text}")
        print(f"   • 目标列: {target_columns}")
        
        if no_wrap_text:
            print("✅ 类型、图案、颜色列将不自动换行")
        else:
            print("ℹ️  类型、图案、颜色列将自动换行")
        
    except Exception as e:
        print(f"❌ 配置加载失败: {str(e)}")
        return False
    
    print()
    
    # 测试透视表生成器
    try:
        from modules.pivot_table_module.static_pivot_generator import PivotConfig
        
        # 创建测试数据
        test_data = pd.DataFrame({
            '类型': ['短袖', '长袖长裤', '连衣裙', '短袖'],
            '图案': ['纯色', '条纹', '花朵', '纯色'],
            '颜色': ['白色', '深蓝色', '红色', '黑色'],
            '规格': ['S', 'M', 'L', 'XL'],
            '数量': [10, 15, 8, 12],
            '备注': ['新款', '热销', '', '']
        })
        
        # 保存测试文件
        test_file = 'test_wrapping.xlsx'
        test_data.to_excel(test_file, index=False)
        print(f"📊 已创建测试文件: {test_file}")
        
        # 创建配置
        pivot_config = PivotConfig(use_unified_config=True)
        
        print(f"🔧 透视表配置:")
        print(f"   • 不换行列: {pivot_config.no_wrap_columns}")
        
        # 生成透视表
        from modules.pivot_table_module.static_pivot_generator import StaticPivotTableGenerator
        generator = StaticPivotTableGenerator(pivot_config)
        
        output = generator.generate_static_pivot_table(test_file)
        
        if output:
            print(f"✅ 测试透视表生成成功: {output}")
            
            # 清理测试文件
            try:
                os.remove(test_file)
                print("🧹 已清理测试文件")
            except:
                pass
        else:
            print("❌ 测试透视表生成失败")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

def main():
    """主函数"""
    print("🧪 文本换行设置测试工具")
    print()
    
    success = test_text_wrapping_config()
    
    if success:
        print("\n🎉 测试完成！")
        print("💡 建议：运行系统管理工具查看和修改换行设置")
    else:
        print("\n❌ 测试失败")
    
    input("\n按回车键退出...")

if __name__ == "__main__":
    main()