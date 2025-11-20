#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据透视表独立使用脚本
简化版静态透视表生成工具
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.pivot_table_module import StaticPivotTableGenerator
import pandas as pd
from datetime import datetime

def show_menu():
    """显示菜单"""
    print("=" * 60)
    print("           数据透视表生成工具")
    print("=" * 60)
    print("1. 生成单个文件的透视表")
    print("2. 批量处理文件夹中所有Excel文件")
    print("3. 查看输入数据格式要求")
    print("4. 退出")
    print("=" * 60)

def show_data_format():
    """显示数据格式要求"""
    print("\n📋 输入数据格式要求：")
    print("=" * 50)
    print("必须包含以下6列：")
    print("1. 类型  - 商品类型（如：T恤、裤子）")
    print("2. 图案  - 图案类型（如：纯色、条纹）")
    print("3. 颜色  - 颜色名称（如：红色、蓝色）")
    print("4. 规格  - 尺码规格（如：S、M、L、XL）")
    print("5. 数量  - 数量（必须是数字）")
    print("6. 备注  - 备注信息（可为空）")
    print("=" * 50)
    print("\n📊 数据示例：")
    print("| 类型 | 图案 | 颜色 | 规格 | 数量 | 备注 |")
    print("|------|------|------|------|------|------|")
    print("| T恤  | 纯色 | 红色 | S    | 10   | 无   |")
    print("| T恤  | 纯色 | 红色 | M    | 15   | 无   |")
    print("| T恤  | 条纹 | 蓝色 | L    | 8    | 新款 |")
    input("\n按回车键继续...")

def process_single_file():
    """处理单个文件"""
    print("\n📁 请选择输入文件：")
    
    # 获取inputs文件夹中的Excel文件
    input_folder = "inputs"
    if not os.path.exists(input_folder):
        print(f"❌ 找不到文件夹: {input_folder}")
        return
    
    excel_files = []
    for file in os.listdir(input_folder):
        if file.endswith(('.xlsx', '.xls')):
            excel_files.append(file)
    
    if not excel_files:
        print(f"❌ 在 {input_folder} 文件夹中未找到Excel文件")
        return
    
    print("可用的Excel文件：")
    for i, file in enumerate(excel_files, 1):
        print(f"{i}. {file}")
    
    while True:
        try:
            choice = int(input("\n请选择文件编号: "))
            if 1 <= choice <= len(excel_files):
                selected_file = excel_files[choice - 1]
                break
            else:
                print("❌ 编号无效，请重新选择")
        except ValueError:
            print("❌ 请输入数字编号")
    
    input_file = os.path.join(input_folder, selected_file)
    print(f"\n🔄 正在处理文件: {selected_file}")
    
    # 创建透视表生成器
    generator = StaticPivotTableGenerator()
    
    # 生成透视表
    output_file = generator.generate_static_pivot_table(input_file)
    
    if output_file:
        print(f"✅ 透视表生成成功!")
        print(f"📄 输出文件: {output_file}")
        
        # 询问是否打开文件
        open_file = input("\n是否立即打开生成的文件？(y/n): ").lower()
        if open_file in ['y', 'yes', '是']:
            os.startfile(os.path.abspath(output_file))
    else:
        print("❌ 透视表生成失败，请检查数据格式")

def process_batch():
    """批量处理文件"""
    print("\n📁 批量处理模式")
    
    input_folder = "inputs"
    output_folder = "outputs"
    
    if not os.path.exists(input_folder):
        print(f"❌ 找不到文件夹: {input_folder}")
        return
    
    # 确保输出文件夹存在
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # 获取所有Excel文件
    excel_files = []
    for file in os.listdir(input_folder):
        if file.endswith(('.xlsx', '.xls')):
            excel_files.append(file)
    
    if not excel_files:
        print(f"❌ 在 {input_folder} 文件夹中未找到Excel文件")
        return
    
    print(f"📊 找到 {len(excel_files)} 个Excel文件")
    confirm = input("是否开始批量处理？(y/n): ").lower()
    
    if confirm not in ['y', 'yes', '是']:
        return
    
    # 创建透视表生成器
    generator = StaticPivotTableGenerator()
    successful = []
    failed = []
    
    for i, file in enumerate(excel_files, 1):
        print(f"\n[{i}/{len(excel_files)}] 正在处理: {file}")
        
        input_file = os.path.join(input_folder, file)
        output_file = generator.generate_static_pivot_table(input_file)
        
        if output_file:
            successful.append((file, output_file))
            print(f"✅ 成功: {os.path.basename(output_file)}")
        else:
            failed.append(file)
            print(f"❌ 失败: {file}")
    
    # 显示结果汇总
    print("\n" + "=" * 60)
    print("批量处理结果汇总")
    print("=" * 60)
    print(f"总计文件数: {len(excel_files)}")
    print(f"成功处理: {len(successful)}")
    print(f"处理失败: {len(failed)}")
    
    if successful:
        print("\n✅ 成功处理的文件:")
        for original, output in successful:
            print(f"  {original} → {os.path.basename(output)}")
    
    if failed:
        print("\n❌ 处理失败的文件:")
        for file in failed:
            print(f"  {file}")

def main():
    """主函数"""
    while True:
        show_menu()
        
        try:
            choice = input("\n请选择功能 (1-4): ").strip()
            
            if choice == '1':
                process_single_file()
            elif choice == '2':
                process_batch()
            elif choice == '3':
                show_data_format()
            elif choice == '4':
                print("\n👋 感谢使用，再见！")
                break
            else:
                print("❌ 选择无效，请输入1-4的数字")
                
        except KeyboardInterrupt:
            print("\n\n👋 程序已退出")
            break
        except Exception as e:
            print(f"❌ 发生错误: {e}")
        
        input("\n按回车键继续...")

if __name__ == "__main__":
    main()