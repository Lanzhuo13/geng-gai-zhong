#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
静态数据透视表生成器 - 使用示例
"""

import os
import sys

# 添加模块路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.pivot_table_generator import create_simple_pivot_table, StaticPivotTableGenerator

def main():
    """主函数 - 演示各种用法"""
    
    # 检查输入文件是否存在
    input_files = [
        "inputs/产品数据.xlsx",
        "inputs/test.xlsx", 
        "inputs/复合样本.xlsx"
    ]
    
    available_files = []
    for file_path in input_files:
        if os.path.exists(file_path):
            available_files.append(file_path)
            print(f"✓ 找到输入文件: {file_path}")
    
    if not available_files:
        print("❌ 未找到任何输入文件，请检查inputs目录")
        return
    
    # 方法1: 快速使用（推荐）
    print("\n=== 方法1: 快速使用 ===")
    for input_file in available_files:
        print(f"\n正在处理: {input_file}")
        
        # 生成输出文件名
        base_name = os.path.splitext(os.path.basename(input_file))[0]
        output_file = f"outputs/{base_name}_静态透视表.xlsx"
        
        # 生成透视表
        result = create_simple_pivot_table(input_file, output_file)
        
        if result:
            print(f"✅ 生成成功: {result}")
        else:
            print("❌ 生成失败")
    
    # 方法2: 完整类使用
    print("\n=== 方法2: 完整类使用 ===")
    generator = StaticPivotTableGenerator()
    
    for input_file in available_files:
        print(f"\n正在处理: {input_file}")
        
        # 自定义输出路径
        base_name = os.path.splitext(os.path.basename(input_file))[0]
        output_file = f"outputs/{base_name}_高级版.xlsx"
        
        result = generator.generate_static_pivot_table(input_file, output_file)
        
        if result:
            print(f"✅ 生成成功: {result}")
        else:
            print("❌ 生成失败")
    
    print("\n=== 使用说明 ===")
    print("1. 输入文件要求:")
    print("   - 必须包含: 类型, 图案, 颜色, 规格, 数量, 备注 列")
    print("   - 文件路径: inputs/目录下的Excel文件")
    print("")
    print("2. 输出文件:")
    print("   - 位置: outputs/目录")
    print("   - 包含: 数据透视表 + 原始数据 两个工作表")
    print("   - 功能: 筛选按钮 + 公式计算 + 自定义样式")
    print("")
    print("3. 高级功能:")
    print("   - 自定义样式: 修改颜色、字体等")
    print("   - 数据修改: 可修改生成文件的数据")
    print("   - 行高列宽: 固定行高24，规格列宽7")

if __name__ == "__main__":
    main()