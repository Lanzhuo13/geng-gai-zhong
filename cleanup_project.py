#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目清理脚本
删除无关文件，保留核心功能文件
"""

import os
import shutil
import glob
from pathlib import Path

def cleanup_project():
    """清理项目目录中的无关文件"""
    
    # 项目根目录
    project_root = Path(__file__).parent
    
    print("开始清理项目目录...")
    
    # 1. 删除测试文件
    print("\n1. 删除测试文件...")
    test_files = list(project_root.glob("test_*.py")) + list(project_root.glob("test_*.xlsx"))
    for file in test_files:
        try:
            file.unlink()
            print(f"  已删除: {file.name}")
        except Exception as e:
            print(f"  删除失败: {file.name} - {e}")
    
    # 2. 删除调试文件
    print("\n2. 删除调试文件...")
    debug_files = list(project_root.glob("debug_*.py")) + list(project_root.glob("debug_*.xlsx"))
    for file in debug_files:
        try:
            file.unlink()
            print(f"  已删除: {file.name}")
        except Exception as e:
            print(f"  删除失败: {file.name} - {e}")
    
    # 3. 删除临时Excel文件
    print("\n3. 删除临时Excel文件...")
    temp_files = [
        "解析结果_10240022.xlsx",
        "test_class_method.xlsx"
    ]
    for file_name in temp_files:
        file_path = project_root / file_name
        if file_path.exists():
            try:
                file_path.unlink()
                print(f"  已删除: {file_name}")
            except Exception as e:
                print(f"  删除失败: {file_name} - {e}")
    
    # 4. 删除备份和旧版本文件
    print("\n4. 删除备份和旧版本文件...")
    backup_files = [
        "main_large_data_backup.py",
        "main_fixed.py",
        "main_gui.py"
    ]
    for file_name in backup_files:
        file_path = project_root / file_name
        if file_path.exists():
            try:
                file_path.unlink()
                print(f"  已删除: {file_name}")
            except Exception as e:
                print(f"  删除失败: {file_name} - {e}")
    
    # 5. 删除无用文件
    print("\n5. 删除无用文件...")
    useless_files = [
        "48ec90b8-7fb6-4435-92ed-642a8d18dfd4.png",
        "商品信息智能解析系统"
    ]
    for file_name in useless_files:
        file_path = project_root / file_name
        if file_path.exists():
            try:
                file_path.unlink()
                print(f"  已删除: {file_name}")
            except Exception as e:
                print(f"  删除失败: {file_name} - {e}")
    
    # 6. 清理outputs目录，只保留最新的5个解析结果文件
    print("\n6. 清理outputs目录...")
    outputs_dir = project_root / "outputs"
    if outputs_dir.exists():
        # 获取所有解析结果文件
        result_files = list(outputs_dir.glob("解析结果_*.xlsx"))
        # 按修改时间排序，保留最新的5个
        result_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        files_to_keep = result_files[:5]
        files_to_delete = result_files[5:]
        
        for file in files_to_delete:
            try:
                file.unlink()
                print(f"  已删除旧结果: {file.name}")
            except Exception as e:
                print(f"  删除失败: {file.name} - {e}")
        
        # 删除测试输出文件
        test_output_files = list(outputs_dir.glob("单独测试_*.xlsx"))
        for file in test_output_files:
            try:
                file.unlink()
                print(f"  已删除测试输出: {file.name}")
            except Exception as e:
                print(f"  删除失败: {file.name} - {e}")
    
    # 7. 清理__pycache__目录
    print("\n7. 清理__pycache__目录...")
    pycache_dirs = list(project_root.glob("**/__pycache__"))
    for dir_path in pycache_dirs:
        try:
            shutil.rmtree(dir_path)
            print(f"  已删除: {dir_path.relative_to(project_root)}")
        except Exception as e:
            print(f"  删除失败: {dir_path.relative_to(project_root)} - {e}")
    
    print("\n✅ 项目清理完成！")
    print("\n保留的核心文件:")
    print("  - main_large_data.py (主程序)")
    print("  - gui_interface.py (GUI界面)")
    print("  - config_gui.py (配置界面)")
    print("  - 运行系统.bat, 启动图形界面.bat, 一键生成.bat")
    print("  - config/, modules/, inputs/, outputs/ 目录")
    print("  - README.md, 使用说明.md, 小白使用指南.md, requirements.txt")

if __name__ == "__main__":
    cleanup_project()