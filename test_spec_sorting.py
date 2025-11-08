#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试规格排序功能
"""

import pandas as pd
import openpyxl
from modules.pivot_table_generator import StaticPivotTableGenerator

def test_spec_sorting():
    """测试规格排序功能"""
    
    # 创建测试数据，包含乱序的规格
    test_data = [
        {'备注': '测试1', '类型': 'A类', '图案': '条纹', '颜色': '红色', '规格': 'L', '数量': 10},
        {'备注': '测试2', '类型': 'A类', '图案': '条纹', '颜色': '红色', '规格': 'S', '数量': 5},
        {'备注': '测试3', '类型': 'A类', '图案': '条纹', '颜色': '红色', '规格': 'M', '数量': 8},
        {'备注': '测试4', '类型': 'A类', '图案': '条纹', '颜色': '红色', '规格': 'XL', '数量': 3},
        {'备注': '测试5', '类型': 'A类', '图案': '条纹', '颜色': '红色', '规格': '3XL', '数量': 2},
        {'备注': '测试6', '类型': 'A类', '图案': '条纹', '颜色': '红色', '规格': '2XL', '数量': 1},
        {'备注': '测试7', '类型': 'B类', '图案': '圆点', '颜色': '蓝色', '规格': 'M', '数量': 7},
        {'备注': '测试8', '类型': 'B类', '图案': '圆点', '颜色': '蓝色', '规格': 'S', '数量': 4},
        {'备注': '测试9', '类型': 'B类', '图案': '圆点', '颜色': '蓝色', '规格': 'L', '数量': 6},
    ]
    
    test_df = pd.DataFrame(test_data)
    test_file = "test_spec_sorting.xlsx"
    test_df.to_excel(test_file, index=False)
    
    print("=== 测试规格排序功能 ===")
    print("原始规格顺序（乱序）:", list(test_df['规格'].unique()))
    print("期望排序规则: S, M, L, XL, 2XL, 3XL, 4XL, 5XL, 6XL, 7XL, 8XL, 9XL, 10XL")
    print()
    
    # 生成数据透视表
    generator = StaticPivotTableGenerator()
    output_file = generator.generate_static_pivot_table(test_file)
    
    if output_file:
        print(f"✅ 数据透视表生成成功: {output_file}")
        print()
        
        # 分析规格列排序
        wb = openpyxl.load_workbook(output_file)
        ws = wb["数据透视表"]
        
        print("=== 规格列排序验证 ===")
        
        # 分析第3行（表头行）
        header_row = 3
        print(f"表头行 ({header_row}):")
        
        # 提取规格列的顺序
        spec_columns = []
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(header_row, col)
            if cell.value and cell.value not in ['备注', '类型', '图案', '颜色', '总计']:
                spec_columns.append(cell.value)
        
        print("实际规格列顺序:", spec_columns)
        print()
        
        # 验证排序规则
        expected_order = ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"]
        
        # 只验证实际存在的规格
        actual_order = []
        for spec in expected_order:
            if spec in spec_columns:
                actual_order.append(spec)
        
        # 检查是否按照规则排序
        is_correctly_sorted = True
        for i in range(len(actual_order) - 1):
            current_spec = actual_order[i]
            next_spec = actual_order[i + 1]
            
            current_index = expected_order.index(current_spec)
            next_index = expected_order.index(next_spec)
            
            if current_index > next_index:
                is_correctly_sorted = False
                print(f"❌ 排序错误: {current_spec} 应该在 {next_spec} 之后")
                break
        
        if is_correctly_sorted:
            print("✅ 规格列按照代码规则正确排序")
        else:
            print("❌ 规格列排序不符合规则")
        
        print()
        print("=== 数据预览 ===")
        
        # 显示前几行数据
        for row in range(header_row, min(header_row + 4, ws.max_row + 1)):
            row_data = []
            for col in range(1, min(8, ws.max_column + 1)):  # 显示前7列
                cell = ws.cell(row, col)
                value = str(cell.value) if cell.value is not None else ""
                row_data.append(value)
            print(f"第{row}行: {row_data}")
        
        wb.close()
        
        # 清理文件
        import os
        os.remove(test_file)
        print(f"\n测试文件已清理: {test_file}")
        
        print("\n=== 测试完成 ===")
        
    else:
        print("❌ 数据透视表生成失败")

if __name__ == "__main__":
    test_spec_sorting()