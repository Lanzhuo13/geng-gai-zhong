#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检测公式引用范围是否正常
"""

import pandas as pd
import sys
import os
import openpyxl

# 添加模块路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.pivot_table_generator import StaticPivotTableGenerator

def test_formula_range():
    """检测公式引用范围"""
    print("=== 检测公式引用范围 ===")
    
    # 创建测试文件
    input_file = "inputs/测试数据.xlsx"
    output_file = "outputs/test_formula_range.xlsx"
    
    try:
        # 生成透视表
        generator = StaticPivotTableGenerator()
        result = generator.generate_static_pivot_table(input_file, output_file)
        
        if result and os.path.exists(result):
            print(f"✅ 文件生成成功: {result}")
            
            # 详细检查公式范围
            check_formula_range_detailed(result)
            
        else:
            print("❌ 文件生成失败")
            
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

def check_formula_range_detailed(file_path):
    """详细检查公式引用范围"""
    print(f"\n📋 详细检查公式引用范围: {file_path}")
    
    try:
        wb = openpyxl.load_workbook(file_path, data_only=False)  # 保留公式
        
        if "数据透视表" in wb.sheetnames:
            ws = wb["数据透视表"]
            
            print(f"📊 数据透视表工作表结构:")
            print(f"   总行数: {ws.max_row}")
            print(f"   总列数: {ws.max_column}")
            
            # 分析数据结构
            header_row = 3  # 表头在第3行
            data_start_row = header_row + 1  # 数据从第4行开始
            
            # 计算实际数据行数
            data_rows = 0
            for row in range(data_start_row, ws.max_row + 1):
                if ws.cell(row=row, column=2).value is not None:  # 检查第2列是否有数据
                    data_rows += 1
            
            data_end_row = data_start_row + data_rows - 1
            total_row = data_end_row + 1
            
            print(f"\n📈 数据范围分析:")
            print(f"   表头行: {header_row}")
            print(f"   数据开始行: {data_start_row}")
            print(f"   数据结束行: {data_end_row}")
            print(f"   数据行数: {data_rows}")
            print(f"   总计行: {total_row}")
            
            # 检查列结构
            print(f"\n📊 列结构分析:")
            headers = []
            for col in range(1, ws.max_column + 1):
                header_value = ws.cell(row=header_row, column=col).value
                headers.append(f"{get_column_letter(col)}: {header_value}")
            print(f"   列头: {headers}")
            
            # 检查规格列位置
            spec_cols = []
            total_col = None
            for col in range(1, ws.max_column + 1):
                header_value = ws.cell(row=header_row, column=col).value
                if header_value and header_value != "备注" and header_value != "类型" and header_value != "图案" and header_value != "颜色" and header_value != "总计":
                    spec_cols.append((col, header_value))
                if header_value == "总计":
                    total_col = col
            
            print(f"   规格列位置: {spec_cols}")
            print(f"   总计列位置: {total_col}")
            
            # 检查行总计公式范围
            print(f"\n🔍 行总计公式范围检查:")
            for row in range(data_start_row, data_end_row + 1):
                cell = ws.cell(row=row, column=total_col)
                if cell.data_type == 'f':  # 公式类型
                    formula = cell.value
                    print(f"   第{row}行总计公式: {formula}")
                    
                    # 验证公式范围
                    if "SUM(" in formula:
                        # 提取SUM函数的范围
                        start_col = spec_cols[0][0] if spec_cols else 3
                        end_col = total_col - 1
                        expected_range = f"{get_column_letter(start_col)}{row}:{get_column_letter(end_col)}{row}"
                        
                        if expected_range in formula:
                            print(f"   ✅ 行总计公式范围正确")
                        else:
                            print(f"   ⚠️ 行总计公式范围可能不正确")
                            print(f"   期望范围: {expected_range}")
                
            # 检查列总计公式范围
            print(f"\n🔍 列总计公式范围检查:")
            for col_info in spec_cols:
                col, header = col_info
                cell = ws.cell(row=total_row, column=col)
                if cell.data_type == 'f':  # 公式类型
                    formula = cell.value
                    print(f"   第{get_column_letter(col)}列({header})总计公式: {formula}")
                    
                    # 验证公式范围
                    if "SUBTOTAL(109," in formula:
                        expected_range = f"{get_column_letter(col)}{data_start_row}:{get_column_letter(col)}{data_end_row}"
                        
                        if expected_range in formula:
                            print(f"   ✅ 列总计公式范围正确")
                        else:
                            print(f"   ⚠️ 列总计公式范围可能不正确")
                            print(f"   期望范围: {expected_range}")
            
            # 检查总计列的列总计公式
            if total_col:
                cell = ws.cell(row=total_row, column=total_col)
                if cell.data_type == 'f':
                    formula = cell.value
                    print(f"   总计列总计公式: {formula}")
                    
                    if "SUBTOTAL(109," in formula:
                        expected_range = f"{get_column_letter(total_col)}{data_start_row}:{get_column_letter(total_col)}{data_end_row}"
                        
                        if expected_range in formula:
                            print(f"   ✅ 总计列公式范围正确")
                        else:
                            print(f"   ⚠️ 总计列公式范围可能不正确")
                            print(f"   期望范围: {expected_range}")
            
            # 检查行高和列宽设置
            print(f"\n📏 行高和列宽检查:")
            
            # 检查行高
            for row in range(1, ws.max_row + 1):
                row_height = ws.row_dimensions[row].height
                if row_height:
                    print(f"   第{row}行高度: {row_height}")
                else:
                    print(f"   第{row}行高度: 默认")
            
            # 检查列宽
            for col in range(1, ws.max_column + 1):
                col_letter = get_column_letter(col)
                col_width = ws.column_dimensions[col_letter].width
                if col_width:
                    print(f"   第{col_letter}列宽度: {col_width}")
                else:
                    print(f"   第{col_letter}列宽度: 默认")
            
        else:
            print("❌ 数据透视表工作表不存在")
        
        wb.close()
        
    except Exception as e:
        print(f"❌ 详细检查失败: {e}")
        import traceback
        traceback.print_exc()

def get_column_letter(col_idx):
    """获取列字母"""
    from openpyxl.utils import get_column_letter
    return get_column_letter(col_idx)

def main():
    """主测试函数"""
    print("🔍 检测公式引用范围")
    print("=" * 50)
    
    # 确保输出目录存在
    os.makedirs("outputs", exist_ok=True)
    
    # 检测公式引用范围
    test_formula_range()
    
    print("\n" + "=" * 50)
    print("🎯 检测完成")

if __name__ == "__main__":
    main()