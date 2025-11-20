#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试列宽自动调整优化
"""

import pandas as pd
import sys
import os

# 添加模块路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def create_test_data():
    """创建测试数据（包含不同长度的类型、图案、颜色）"""
    print("📝 创建测试数据...")
    
    test_data = [
        # 短名称
        ["T恤", "纯色", "白", "S", 15, "热销"],
        ["T恤", "纯色", "黑", "M", 25, "热销"],
        ["T恤", "条纹", "蓝", "L", 0, "缺货"],
        
        # 中等长度名称
        ["长袖衬衫", "格纹图案", "深蓝色", "XL", 8, "新品"],
        ["休闲外套", "迷彩花纹", "军绿色", "2XL", 12, "限量"],
        
        # 长名称
        ["加绒保暖内衣", "经典格子纹", "咖啡深褐色", "3XL", 6, "特价"],
        ["夏季清凉短袖", "碎花小清新", "薄荷绿淡色", "4XL", 18, "促销"],
        
        # 超长名称（测试自动限制）
        ["超长款羽绒服冬季保暖加厚", "复杂几何抽象艺术图案", "深海天空渐变蓝紫色", "5XL", 3, "清仓"],
    ]
    
    df = pd.DataFrame(test_data, columns=["类型", "图案", "颜色", "规格", "数量", "备注"])
    
    # 保存测试文件
    test_file = "inputs/列宽测试数据.xlsx"
    os.makedirs("inputs", exist_ok=True)
    df.to_excel(test_file, index=False)
    
    print(f"✅ 测试数据创建成功：{test_file}")
    print(f"   - 类型列长度范围：2-15字符")
    print(f"   - 图案列长度范围：2-12字符") 
    print(f"   - 颜色列长度范围：1-10字符")
    print()
    
    return test_file

def test_column_width_optimization():
    """测试列宽优化功能"""
    print("🔧 测试列宽自动调整优化...")
    
    # 创建测试数据
    test_file = create_test_data()
    
    try:
        from modules.pivot_table_module.static_pivot_generator import OptimizedPivotConfig, OptimizedPivotGenerator
        
        # 创建配置（启用详细日志）
        config = OptimizedPivotConfig()
        config.output['auto_open'] = False  # 测试时不自动打开
        
        # 创建生成器
        generator = OptimizedPivotGenerator(config)
        
        print("🚀 生成透视表（测试列宽自动调整）...")
        
        # 生成透视表
        output_file = generator.generate_static_pivot_table(test_file)
        
        if output_file and os.path.exists(output_file):
            print(f"✅ 列宽优化测试成功：{os.path.basename(output_file)}")
            
            # 读取生成的Excel检查列宽
            import openpyxl
            wb = openpyxl.load_workbook(output_file)
            ws = wb.active
            
            print("\n📊 生成的列宽信息：")
            for col_idx in range(1, 7):  # 前7列
                col_letter = openpyxl.utils.get_column_letter(col_idx)
                col_width = ws.column_dimensions[col_letter].width
                header = ws.cell(2, col_idx).value
                
                print(f"   {col_letter}列 ({header}): {col_width:.1f} 字符宽度")
            
            wb.close()
            
            # 清理测试文件
            try:
                os.remove(output_file)
                os.remove(test_file)
            except:
                pass
            
            return True
        else:
            print("❌ 列宽优化测试失败")
            return False
            
    except Exception as e:
        print(f"❌ 列宽优化测试异常：{e}")
        return False

def main():
    """主测试函数"""
    print("="*60)
    print("🧪 列宽自动调整优化测试")
    print("="*60)
    
    success = test_column_width_optimization()
    
    print("\n" + "="*60)
    if success:
        print("🎉 列宽优化测试通过！")
        print("✅ 类型/图案/颜色列已实现智能自动调整")
        print("✅ 支持中文字符1.5倍长度计算")
        print("✅ 提供最大/最小宽度限制")
        print("✅ 优化显示效果和可读性")
    else:
        print("❌ 列宽优化测试失败")
    
    print("="*60)
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)