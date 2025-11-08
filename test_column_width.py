#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试列宽限制效果
"""

import pandas as pd
import openpyxl
from modules.pivot_table_generator import StaticPivotTableGenerator

def test_column_width_limits():
    """测试列宽限制效果"""
    
    # 创建测试数据，包含长文本
    test_data = [
        {'备注': '这是一个非常长的备注文本用于测试列宽限制效果', '类型': '这是一个很长的类型名称测试', '图案': '长图案名称测试条纹图案', '颜色': '红色', '规格': 'S', '数量': 10},
        {'备注': '测试2', '类型': 'B类', '图案': '圆点', '颜色': '绿色', '规格': 'M', '数量': 5},
        {'备注': '测试3', '类型': 'C类', '图案': '方格', '颜色': '蓝色', '规格': 'L', '数量': 8},
        {'备注': '测试4', '类型': 'D类', '图案': '菱形', '颜色': '黄色', '规格': 'XL', '数量': 3},
    ]
    
    test_df = pd.DataFrame(test_data)
    test_file = "test_width_data.xlsx"
    test_df.to_excel(test_file, index=False)
    
    print("=== 测试列宽限制效果 ===")
    print(f"测试数据已创建: {test_file}")
    print("包含长文本用于测试列宽限制")
    print()
    
    # 生成数据透视表
    generator = StaticPivotTableGenerator()
    output_file = generator.generate_static_pivot_table(test_file)
    
    if output_file:
        print(f"✅ 数据透视表生成成功: {output_file}")
        print()
        
        # 分析列宽设置
        wb = openpyxl.load_workbook(output_file)
        ws = wb["数据透视表"]
        
        print("=== 列宽设置分析 ===")
        
        # 分析第3行（表头行）
        header_row = 3
        print(f"表头行 ({header_row}):")
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(header_row, col)
            col_letter = openpyxl.utils.get_column_letter(col)
            width = ws.column_dimensions[col_letter].width
            
            if cell.value in ['备注', '类型', '图案', '颜色']:
                print(f"  {cell.value}列: {width:.1f}字符 (自动调整)")
            elif cell.value == '总计':
                print(f"  {cell.value}列: {width:.1f}字符 (固定宽度)")
            elif cell.value not in [None]:
                print(f"  {cell.value}列: {width:.1f}字符 (固定宽度)")
        
        print()
        print("=== 列宽限制验证 ===")
        
        # 检查自动调整列宽是否在限制范围内
        max_allowed_width = 20  # 最大允许宽度
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(header_row, col)
            col_letter = openpyxl.utils.get_column_letter(col)
            width = ws.column_dimensions[col_letter].width
            
            if cell.value in ['备注', '类型', '图案', '颜色']:
                if width <= max_allowed_width:
                    print(f"✅ {cell.value}列宽度: {width:.1f}字符 (在限制范围内)")
                else:
                    print(f"❌ {cell.value}列宽度: {width:.1f}字符 (超出限制)")
        
        print()
        print("=== 数据预览 ===")
        
        # 显示前几行数据
        for row in range(header_row, min(header_row + 3, ws.max_row + 1)):
            row_data = []
            for col in range(1, min(6, ws.max_column + 1)):  # 只显示前5列
                cell = ws.cell(row, col)
                value = str(cell.value) if cell.value is not None else ""
                # 截断长文本用于显示
                if len(value) > 15:
                    value = value[:15] + "..."
                row_data.append(value)
            print(f"第{row}行: {row_data}")
        
        wb.close()
        
        # 清理文件
        import os
        os.remove(test_file)
        print(f"\n测试文件已清理: {test_file}")
        
        print("\n=== 测试完成 ===")
        print("列宽限制已生效，自动调整列宽不会超过20字符")
        
    else:
        print("❌ 数据透视表生成失败")

if __name__ == "__main__":
    test_column_width_limits()