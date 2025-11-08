#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试静态数据透视表生成器
"""

import pandas as pd
import sys
import os

# 添加模块路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.pivot_table_generator import StaticPivotTableGenerator, create_simple_pivot_table

def test_data_structure():
    """测试输入数据文件结构"""
    print("=== 测试数据文件结构 ===")
    
    test_files = [
        "inputs/测试数据.xlsx",
        "inputs/test.xlsx", 
        "inputs/复合样本.xlsx"
    ]
    
    for file_path in test_files:
        if os.path.exists(file_path):
            try:
                df = pd.read_excel(file_path)
                print(f"\n📊 文件: {file_path}")
                print(f"   数据行数: {len(df)}")
                print(f"   列名: {list(df.columns)}")
                print(f"   前3行数据:")
                print(df.head(3).to_string())
                
                # 检查必要列
                required_cols = ['类型', '图案', '颜色', '规格', '数量', '备注']
                missing_cols = [col for col in required_cols if col not in df.columns]
                if missing_cols:
                    print(f"   ⚠️ 缺少列: {missing_cols}")
                else:
                    print("   ✅ 所有必要列都存在")
                    
            except Exception as e:
                print(f"   ❌ 读取失败: {e}")
        else:
            print(f"\n📁 文件不存在: {file_path}")

def test_pivot_generator():
    """测试透视表生成器"""
    print("\n=== 测试透视表生成器 ===")
    
    # 找到合适的测试文件
    test_files = [
        "inputs/测试数据.xlsx",
        "inputs/test.xlsx", 
        "inputs/复合样本.xlsx"
    ]
    
    input_file = None
    for file_path in test_files:
        if os.path.exists(file_path):
            try:
                df = pd.read_excel(file_path)
                required_cols = ['类型', '图案', '颜色', '规格', '数量', '备注']
                missing_cols = [col for col in required_cols if col not in df.columns]
                if not missing_cols:
                    input_file = file_path
                    print(f"✅ 使用测试文件: {file_path}")
                    break
            except:
                continue
    
    if not input_file:
        print("❌ 没有找到包含所有必要列的测试文件，创建示例数据...")
        # 创建示例数据
        create_sample_data()
        input_file = "inputs/示例数据.xlsx"
    
    # 测试生成器
    try:
        print(f"\n🔧 测试完整类...")
        generator = StaticPivotTableGenerator()
        result1 = generator.generate_static_pivot_table(input_file, "outputs/test_pivot_full.xlsx")
        
        if result1 and os.path.exists(result1):
            print(f"✅ 完整类测试成功: {result1}")
            
            # 检查生成的文件
            check_output_file(result1)
        else:
            print("❌ 完整类测试失败")
        
        print(f"\n🔧 测试简化函数...")
        result2 = create_simple_pivot_table(input_file, "outputs/test_pivot_simple.xlsx")
        
        if result2 and os.path.exists(result2):
            print(f"✅ 简化函数测试成功: {result2}")
            check_output_file(result2)
        else:
            print("❌ 简化函数测试失败")
            
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

def create_sample_data():
    """创建示例测试数据"""
    print("\n📝 创建示例测试数据...")
    
    sample_data = {
        '备注': ['样品1', '样品2', '样品3', '样品4', '样品5', '样品6'],
        '类型': ['A型', 'B型', 'A型', 'C型', 'B型', 'A型'],
        '图案': ['圆形', '方形', '三角形', '圆形', '方形', '三角形'],
        '颜色': ['红色', '蓝色', '绿色', '红色', '蓝色', '绿色'],
        '规格': ['S', 'M', 'L', 'S', 'M', 'L'],
        '数量': [10, 20, 15, 25, 30, 12]
    }
    
    df = pd.DataFrame(sample_data)
    
    # 确保outputs目录存在
    os.makedirs("inputs", exist_ok=True)
    
    df.to_excel("inputs/示例数据.xlsx", index=False)
    print("✅ 示例数据创建完成: inputs/示例数据.xlsx")
    print(df.to_string())

def check_output_file(file_path):
    """检查生成的输出文件"""
    try:
        import openpyxl
        wb = openpyxl.load_workbook(file_path)
        
        print(f"\n📋 检查输出文件: {file_path}")
        print(f"   工作表数量: {len(wb.sheetnames)}")
        print(f"   工作表名: {wb.sheetnames}")
        
        # 检查数据透视表工作表
        if "数据透视表" in wb.sheetnames:
            ws = wb["数据透视表"]
            print(f"   📊 数据透视表工作表:")
            print(f"      行数: {ws.max_row}")
            print(f"      列数: {ws.max_column}")
            
            # 检查前几行数据
            print(f"      前3行数据:")
            for row in range(1, min(4, ws.max_row + 1)):
                row_data = []
                for col in range(1, min(6, ws.max_column + 1)):
                    cell_value = ws.cell(row=row, column=col).value
                    row_data.append(str(cell_value)[:20])  # 限制显示长度
                print(f"        第{row}行: {row_data}")
        
        # 检查原始数据工作表
        if "原始数据" in wb.sheetnames:
            ws = wb["原始数据"]
            print(f"   📄 原始数据工作表:")
            print(f"      行数: {ws.max_row}")
            print(f"      列数: {ws.max_column}")
        
        wb.close()
        print("   ✅ 文件结构检查完成")
        
    except Exception as e:
        print(f"   ❌ 文件检查失败: {e}")

def test_modify_function():
    """测试数据修改功能"""
    print("\n=== 测试数据修改功能 ===")
    
    test_file = "outputs/test_modify.xlsx"
    
    # 先创建一个测试文件
    try:
        from modules.pivot_table_generator import create_simple_pivot_table
        result = create_simple_pivot_table("inputs/示例数据.xlsx", test_file)
        
        if result:
            print(f"✅ 创建测试文件: {test_file}")
            
            # 测试修改功能
            from modules.pivot_table_generator import modify_pivot_data
            
            modifications = [
                (5, 2, "修改后的类型"),  # 修改第5行第2列
                (6, 3, "修改后的图案"),  # 修改第6行第3列
                (7, 4, "修改后的颜色")   # 修改第7行第4列
            ]
            
            success = modify_pivot_data(test_file, "数据透视表", modifications)
            
            if success:
                print("✅ 数据修改功能测试成功")
            else:
                print("❌ 数据修改功能测试失败")
        
    except Exception as e:
        print(f"❌ 修改功能测试失败: {e}")

def main():
    """主测试函数"""
    print("🚀 开始测试静态数据透视表生成器")
    print("=" * 50)
    
    # 确保输出目录存在
    os.makedirs("outputs", exist_ok=True)
    
    # 测试数据文件结构
    test_data_structure()
    
    # 测试透视表生成器
    test_pivot_generator()
    
    # 测试修改功能（可选）
    # test_modify_function()
    
    print("\n" + "=" * 50)
    print("🎉 测试完成！")
    print("📁 生成的测试文件保存在 outputs/ 目录中")

if __name__ == "__main__":
    main()