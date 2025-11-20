#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动透视表生成器
独立的自动化数据透视表生成和文件打开工具
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.static_pivot_module import StaticPivotModule
import glob
from datetime import datetime

def show_banner():
    """显示程序横幅"""
    print("=" * 70)
    print("           自动数据透视表生成器 v2.0")
    print("=" * 70)
    print("✨ 特点：自动化生成 + 自动打开 + 完善错误处理")
    print("📁 输入：inputs文件夹中的Excel文件")
    print("📊 输出：outputs文件夹中的透视表文件")
    print("🚀 流程：处理完成 → 自动打开 → 无需人工干预")
    print("=" * 70)

def check_inputs():
    """检查输入文件"""
    input_folder = "inputs"
    if not os.path.exists(input_folder):
        print(f"❌ 输入文件夹不存在: {input_folder}")
        return []
    
    excel_files = glob.glob(os.path.join(input_folder, "*.xlsx")) + \
                  glob.glob(os.path.join(input_folder, "*.xls"))
    
    if not excel_files:
        print(f"❌ 在 {input_folder} 文件夹中未找到Excel文件")
        print("请将Excel文件放入inputs文件夹中")
        return []
    
    return excel_files

def process_single_file(file_path):
    """处理单个文件"""
    try:
        print(f"\n🔄 正在处理: {os.path.basename(file_path)}")
        
        # 创建静态透视表模块，配置自动打开
        config = {
            'auto_open': True,
            'output_timestamp': True,
            'backup_original': True,
            'spec_order': ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"]
        }
        
        pivot_module = StaticPivotModule(config)
        output_file = pivot_module.generate_static_pivot_table(file_path)
        
        if output_file:
            print(f"✅ 处理成功: {os.path.basename(output_file)}")
            print("📂 文件已自动打开")
            return True
        else:
            print(f"❌ 处理失败: {os.path.basename(file_path)}")
            return False
            
    except Exception as e:
        print(f"❌ 处理 {os.path.basename(file_path)} 时出错: {str(e)}")
        return False

def process_all_files():
    """处理所有文件"""
    excel_files = check_inputs()
    if not excel_files:
        return False
    
    print(f"📊 找到 {len(excel_files)} 个Excel文件")
    
    # 配置模块
    config = {
        'auto_open': False,  # 批量处理时不自动打开
        'output_timestamp': True,
        'backup_original': True
    }
    
    pivot_module = StaticPivotModule(config)
    
    success_count = 0
    failed_files = []
    
    print("\n🚀 开始批量处理...")
    
    for i, file_path in enumerate(excel_files, 1):
        print(f"[{i}/{len(excel_files)}] {os.path.basename(file_path)}")
        
        output_file = pivot_module.generate_static_pivot_table(file_path)
        
        if output_file:
            success_count += 1
            print(f"    ✅ 成功: {os.path.basename(output_file)}")
        else:
            failed_files.append(os.path.basename(file_path))
            print(f"    ❌ 失败")
    
    # 显示结果汇总
    print("\n" + "=" * 50)
    print("批量处理结果汇总")
    print("=" * 50)
    print(f"总计文件数: {len(excel_files)}")
    print(f"成功处理: {success_count}")
    print(f"处理失败: {len(failed_files)}")
    
    if success_count > 0:
        print(f"\n✅ 成功生成的文件保存在: outputs 文件夹")
        
        # 询问是否打开输出文件夹
        open_folder = input("\n是否打开输出文件夹查看结果？(y/n): ").lower()
        if open_folder in ['y', 'yes', '是']:
            try:
                os.startfile(os.path.abspath("outputs"))
            except:
                print("❌ 无法打开文件夹")
    
    if failed_files:
        print(f"\n❌ 失败的文件:")
        for file in failed_files:
            print(f"  - {file}")
    
    return success_count > 0

def interactive_mode():
    """交互模式"""
    excel_files = check_inputs()
    if not excel_files:
        return
    
    print("\n📋 可用的Excel文件:")
    for i, file in enumerate(excel_files, 1):
        print(f"{i}. {os.path.basename(file)}")
    
    while True:
        try:
            choice = input(f"\n请选择文件编号 (1-{len(excel_files)}): ").strip()
            if choice.lower() in ['q', 'quit', '退出']:
                break
                
            file_idx = int(choice) - 1
            if 0 <= file_idx < len(excel_files):
                selected_file = excel_files[file_idx]
                process_single_file(selected_file)
                
                continue_choice = input("\n是否继续处理其他文件？(y/n): ").lower()
                if continue_choice not in ['y', 'yes', '是']:
                    break
            else:
                print("❌ 编号无效，请重新选择")
                
        except ValueError:
            print("❌ 请输入有效的数字编号")
        except KeyboardInterrupt:
            print("\n\n👋 程序已退出")
            break

def main():
    """主函数"""
    show_banner()
    
    # 检查输入文件
    excel_files = check_inputs()
    if not excel_files:
        print("\n📖 使用说明:")
        print("1. 将Excel文件放入 'inputs' 文件夹")
        print("2. 确保文件包含以下列：类型、图案、颜色、规格、数量、备注")
        print("3. 重新运行此程序")
        input("\n按回车键退出...")
        return
    
    print(f"\n请选择处理方式:")
    print("1. 交互模式（选择单个文件处理，处理完成自动打开）")
    print("2. 批量模式（处理所有文件，不自动打开）")
    print("3. 自动模式（处理第一个找到的文件）")
    print("4. 退出")
    
    while True:
        try:
            choice = input("\n请选择 (1-4): ").strip()
            
            if choice == '1':
                print("\n🔄 进入交互模式...")
                interactive_mode()
                break
            elif choice == '2':
                print("\n🔄 进入批量模式...")
                process_all_files()
                break
            elif choice == '3':
                print("\n🔄 自动模式...")
                process_single_file(excel_files[0])
                break
            elif choice == '4':
                print("\n👋 退出程序")
                break
            else:
                print("❌ 选择无效，请输入1-4")
                
        except KeyboardInterrupt:
            print("\n\n👋 程序已退出")
            break
        except Exception as e:
            print(f"❌ 发生错误: {str(e)}")
    
    print("\n✨ 感谢使用自动透视表生成器！")

if __name__ == "__main__":
    main()