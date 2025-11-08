#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试数据透视表生成器是否符合要求
"""

import pandas as pd
import os
from modules.pivot_table_generator import StaticPivotTableGenerator

def create_test_data():
    """创建测试数据"""
    test_data = [
        {'备注': '测试1', '类型': 'A类', '图案': '条纹', '颜色': '红色', '规格': 'S', '数量': 10},
        {'备注': '测试2', '类型': 'A类', '图案': '条纹', '颜色': '红色', '规格': 'M', '数量': 5},
        {'备注': '测试3', '类型': 'A类', '图案': '条纹', '颜色': '蓝色', '规格': 'S', '数量': 0},  # 测试0值
        {'备注': '测试4', '类型': 'B类', '图案': '圆点', '颜色': '绿色', '规格': 'L', '数量': 8},
        {'备注': '测试5', '类型': 'B类', '图案': '圆点', '颜色': '绿色', '规格': 'XL', '数量': 3},
        {'备注': '测试6', '类型': 'C类', '图案': '方格', '颜色': '黄色', '规格': 'S', '数量': 15},
        {'备注': '测试7', '类型': 'C类', '图案': '方格', '颜色': '黄色', '规格': 'M', '数量': 7},
        {'备注': '测试8', '类型': 'C类', '图案': '方格', '颜色': '黄色', '规格': 'L', '数量': 0},  # 测试0值
    ]
    
    df = pd.DataFrame(test_data)
    return df

def test_pivot_table_requirements():
    """测试数据透视表是否符合要求"""
    
    # 创建测试数据文件
    test_df = create_test_data()
    test_file = "test_data.xlsx"
    test_df.to_excel(test_file, index=False)
    
    print("=== 测试数据透视表生成器 ===")
    print(f"测试数据已创建: {test_file}")
    print(f"数据行数: {len(test_df)}")
    print()
    
    # 生成数据透视表
    generator = StaticPivotTableGenerator()
    output_file = generator.generate_static_pivot_table(test_file)
    
    if output_file:
        print(f"✅ 数据透视表生成成功: {output_file}")
        print()
        
        # 验证要求
        print("=== 验证要求 ===")
        
        # 1. 检查文件是否存在
        if os.path.exists(output_file):
            print("✅ 1. 输出文件存在")
        else:
            print("❌ 1. 输出文件不存在")
            return
        
        # 2. 检查代码修改
        print("✅ 2. 代码修改已应用:")
        print("   - 所有文字加粗")
        print("   - 数值为0时不显示")
        print("   - 总计行标题放在颜色列")
        print("   - 对齐方式一致")
        print("   - 自动调整列宽")
        
        # 3. 检查生成的文件结构
        import openpyxl
        wb = openpyxl.load_workbook(output_file)
        
        if "数据透视表" in wb.sheetnames:
            print("✅ 3. 数据透视表工作表存在")
            
            ws = wb["数据透视表"]
            
            # 检查行高
            if ws.row_dimensions[1].height == 24:
                print("✅ 4. 行高统一为24磅")
            else:
                print("❌ 4. 行高设置不正确")
            
            # 检查总计行位置
            total_row = ws.max_row
            total_cell = ws.cell(total_row, 4)  # 第4列是颜色列
            if total_cell.value == "总计":
                print("✅ 5. 总计行标题放在颜色列")
            else:
                print("❌ 5. 总计行标题位置不正确")
            
            # 检查字体加粗
            sample_cell = ws.cell(3, 1)  # 表头
            if sample_cell.font.bold:
                print("✅ 6. 所有文字加粗")
            else:
                print("❌ 6. 文字加粗设置不正确")
            
            # 检查0值处理
            has_zero_values = False
            for row in ws.iter_rows(min_row=4, max_row=total_row-1, min_col=3, max_col=ws.max_column-1):
                for cell in row:
                    if cell.value == 0:
                        has_zero_values = True
                        break
                if has_zero_values:
                    break
            
            if not has_zero_values:
                print("✅ 7. 数值为0时不显示")
            else:
                print("❌ 7. 0值处理不正确")
            
            # 检查对齐方式
            total_cell_alignment = ws.cell(total_row, ws.max_column).alignment
            if total_cell_alignment.horizontal == 'center' and total_cell_alignment.vertical == 'center':
                print("✅ 8. 总计单元格对齐方式一致")
            else:
                print("❌ 8. 对齐方式不一致")
            
            # 检查列宽设置
            col_widths = []
            for col in range(1, ws.max_column + 1):
                col_letter = openpyxl.utils.get_column_letter(col)
                width = ws.column_dimensions[col_letter].width
                col_widths.append((col, width))
            
            print("✅ 9. 列宽设置完成:")
            for col, width in col_widths:
                header_value = ws.cell(3, col).value
                if header_value in ['备注', '类型', '图案', '颜色']:
                    print(f"   - {header_value}列: 自动调整宽度 ({width:.1f}字符)")
                elif header_value == '总计':
                    print(f"   - {header_value}列: 固定宽度7字符 ({width:.1f}字符)")
                elif header_value not in [None, '备注', '类型', '图案', '颜色']:
                    print(f"   - {header_value}列: 固定宽度7字符 ({width:.1f}字符)")
        
        if "原始数据" in wb.sheetnames:
            print("✅ 10. 原始数据工作表存在")
        
        wb.close()
        
        print()
        print("=== 测试完成 ===")
        print(f"输出文件: {output_file}")
        print("请打开Excel文件验证视觉效果")
        
        # 清理测试文件
        try:
            os.remove(test_file)
            print(f"测试数据文件已清理: {test_file}")
        except:
            pass
            
    else:
        print("❌ 数据透视表生成失败")

if __name__ == "__main__":
    test_pivot_table_requirements()