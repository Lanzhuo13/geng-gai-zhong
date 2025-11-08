#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试总计行标题位置
"""

import pandas as pd
import openpyxl
from modules.pivot_table_generator import StaticPivotTableGenerator

def debug_pivot_position():
    """调试总计行标题位置"""
    
    # 创建测试数据
    test_data = [
        {'备注': '测试1', '类型': 'A类', '图案': '条纹', '颜色': '红色', '规格': 'S', '数量': 10},
        {'备注': '测试2', '类型': 'A类', '图案': '条纹', '颜色': '红色', '规格': 'M', '数量': 5},
    ]
    
    test_df = pd.DataFrame(test_data)
    test_file = "debug_test.xlsx"
    test_df.to_excel(test_file, index=False)
    
    print("=== 调试总计行标题位置 ===")
    
    # 生成数据透视表
    generator = StaticPivotTableGenerator()
    output_file = generator.generate_static_pivot_table(test_file)
    
    if output_file:
        print(f"输出文件: {output_file}")
        
        # 分析文件结构
        wb = openpyxl.load_workbook(output_file)
        ws = wb["数据透视表"]
        
        print("\n=== 表头结构分析 ===")
        
        # 分析第3行（表头行）
        header_row = 3
        print(f"表头行 ({header_row}):")
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(header_row, col)
            print(f"  第{col}列: '{cell.value}'")
        
        # 分析总计行
        total_row = ws.max_row
        print(f"\n总计行 ({total_row}):")
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(total_row, col)
            print(f"  第{col}列: '{cell.value}'")
        
        # 检查颜色列位置
        print("\n=== 颜色列位置检查 ===")
        color_col = None
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(header_row, col)
            if cell.value == "颜色":
                color_col = col
                print(f"颜色列位于第{col}列")
                break
        
        if color_col:
            total_cell = ws.cell(total_row, color_col)
            print(f"总计行颜色列的值: '{total_cell.value}'")
            
            if total_cell.value == "总计":
                print("✅ 总计行标题正确放置在颜色列")
            else:
                print("❌ 总计行标题未放置在颜色列")
                
                # 检查实际位置
                for col in range(1, ws.max_column + 1):
                    cell = ws.cell(total_row, col)
                    if cell.value == "总计":
                        print(f"总计行标题实际位于第{col}列")
                        break
        
        wb.close()
        
        # 清理文件
        import os
        os.remove(test_file)
        print(f"\n测试文件已清理: {test_file}")

if __name__ == "__main__":
    debug_pivot_position()