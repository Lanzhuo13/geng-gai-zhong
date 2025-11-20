#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
配置管理工具
提供图形化界面管理系统配置
"""

import os
import sys
import json
from datetime import datetime

# 添加项目根目录到sys.path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

try:
    from config.unified_config import UnifiedConfig
except ImportError:
    print("❌ 无法导入配置模块，请确保文件存在")
    sys.exit(1)

class ConfigManager:
    """配置管理器"""
    
    def __init__(self):
        self.config = UnifiedConfig()
        self.running = True
    
    def run(self):
        """运行配置管理器"""
        while self.running:
            self._show_main_menu()
            choice = input("请选择操作 (1-8): ").strip()
            
            try:
                if choice == "1":
                    self._show_current_config()
                elif choice == "2":
                    self._edit_pivot_config()
                elif choice == "3":
                    self._edit_data_config()
                elif choice == "4":
                    self._edit_ui_config()
                elif choice == "5":
                    self._reset_config()
                elif choice == "6":
                    self._export_config()
                elif choice == "7":
                    self._import_config()
                elif choice == "8":
                    self._save_and_exit()
                else:
                    print("❌ 无效选择，请重新输入")
                    input("按回车继续...")
            except KeyboardInterrupt:
                print("
👋 配置管理已取消")
                break
            except Exception as e:
                print(f"❌ 操作失败: {str(e)}")
                input("按回车继续...")
    
    def _show_main_menu(self):
        """显示主菜单"""
        os.system('cls' if os.name == 'nt' else 'clear')
        print("🔧 统一配置管理工具")
        print("=" * 60)
        print()
        print("📋 功能菜单:")
        print("1. 📖 查看当前配置")
        print("2. 📊 编辑透视表配置")
        print("3. 📁 编辑数据处理配置")
        print("4. 🎨 编辑界面配置")
        print("5. 🔄 重置为默认配置")
        print("6. 📤 导出配置文件")
        print("7. 📥 导入配置文件")
        print("8. 💾 保存并退出")
        print()
        print("=" * 60)
    
    def _show_current_config(self):
        """显示当前配置"""
        os.system('cls' if os.name == 'nt' else 'clear')
        print("📖 当前配置状态")
        print("=" * 60)
        self.config.print_config_summary()
        
        print("
📊 透视表详细配置:")
        pivot = self.config.pivot
        print(f"   • 必填列: {pivot['data_structure']['required_cols']}")
        print(f"   • 行分组: {pivot['data_structure']['row_groups']}")
        print(f"   • 聚合字段: {pivot['data_structure']['agg_field']}")
        print(f"   • 0值显示: '{pivot['value_display']['zero_display']}'")
        print(f"   • 空值显示: '{pivot['value_display']['null_display']}'")
        
        print("
📁 数据处理配置:")
        data = self.config.data
        print(f"   • 输入目录: {data['input']['default_folder']}")
        print(f"   • 输出目录: {data['output']['default_folder']}")
        print(f"   • 自动合并重复: {data['processing']['merge_duplicates']}")
        print(f"   • 错误时继续: {data['error_handling']['continue_on_error']}")
        
        input("
按回车返回主菜单...")
    
    def _edit_pivot_config(self):
        """编辑透视表配置"""
        os.system('cls' if os.name == 'nt' else 'clear')
        print("📊 透视表配置编辑")
        print("=" * 60)
        
        while True:
            print("
选择要编辑的配置项:")
            print("1. 🔄 默认模式")
            print("2. ⚡ 自动生成透视表")
            print("3. 🔤 自动打开文件")
            print("4. 📏 自动调整列宽")
            print("5. 📄 文本换行控制")
            print("6. 🔢 0值显示")
            print("7. 🈳 空值显示")
            print("8. 📋 必填列")
            print("0. ⬅️ 返回主菜单")
            
            choice = input("请选择 (0-7): ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                self._edit_mode()
            elif choice == "2":
                self._edit_auto_generate()
            elif choice == "3":
                self._edit_auto_open()
            elif choice == "4":
                self._edit_auto_adjust_columns()
        elif choice == "5":
            self._edit_text_wrapping()
        elif choice == "6":
            self._edit_zero_display()
        elif choice == "7":
            self._edit_null_display()
        elif choice == "8":
            self._edit_required_cols()
        else:
            print("❌ 无效选择")
    
    def _edit_mode(self):
        """编辑默认模式"""
        current = self.config.pivot['integration']['default_mode']
        print(f"
当前默认模式: {current}")
        print("可选模式:")
        print("1. optimized - 优化版（配置解耦、公式校验等）")
        print("2. standard - 标准版（稳定兼容）")
        
        choice = input("请选择模式 (1-2): ").strip()
        if choice == "1":
            self.config.pivot['integration']['default_mode'] = 'optimized'
            print("✅ 已设置为优化版")
        elif choice == "2":
            self.config.pivot['integration']['default_mode'] = 'standard'
            print("✅ 已设置为标准版")
        else:
            print("❌ 无效选择")
    
    def _edit_auto_generate(self):
        """编辑自动生成"""
        current = self.config.pivot['integration']['auto_generate']
        print(f"
当前设置: 自动生成透视表 = {current}")
        
        choice = input("是否自动生成透视表? (y/n): ").strip().lower()
        if choice in ['y', 'yes', '是', '1']:
            self.config.pivot['integration']['auto_generate'] = True
            print("✅ 已启用自动生成")
        elif choice in ['n', 'no', '否', '0']:
            self.config.pivot['integration']['auto_generate'] = False
            print("✅ 已禁用自动生成")
        else:
            print("❌ 无效选择")
    
    def _edit_auto_open(self):
        """编辑自动打开"""
        current = self.config.pivot['output']['auto_open']
        print(f"
当前设置: 自动打开文件 = {current}")
        
        choice = input("是否自动打开生成的文件? (y/n): ").strip().lower()
        if choice in ['y', 'yes', '是', '1']:
            self.config.pivot['output']['auto_open'] = True
            print("✅ 已启用自动打开")
        elif choice in ['n', 'no', '否', '0']:
            self.config.pivot['output']['auto_open'] = False
            print("✅ 已禁用自动打开")
        else:
            print("❌ 无效选择")
    
    def _edit_auto_adjust_columns(self):
        """编辑自动调整列宽"""
        current = self.config.pivot['column_width']['auto_adjust']
        print(f"
当前设置: 自动调整列宽 = {current}")
        
        choice = input("是否自动调整列宽? (y/n): ").strip().lower()
        if choice in ['y', 'yes', '是', '1']:
            self.config.pivot['column_width']['auto_adjust'] = True
            print("✅ 已启用自动调整列宽")
        elif choice in ['n', 'no', '否', '0']:
            self.config.pivot['column_width']['auto_adjust'] = False
            print("✅ 已禁用自动调整列宽")
        else:
            print("❌ 无效选择")
    
    def _edit_zero_display(self):
        """编辑0值显示"""
        current = self.config.pivot['value_display']['zero_display']
        print(f"
当前0值显示: '{current}'")
        print("常用选项:")
        print("1. 空字符串（默认）")
        print("2. 0")
        print("3. -")
        print("4. 自定义")
        
        choice = input("请选择 (1-4): ").strip()
        if choice == "1":
            self.config.pivot['value_display']['zero_display'] = ""
            print("✅ 0值将显示为空")
        elif choice == "2":
            self.config.pivot['value_display']['zero_display'] = "0"
            print("✅ 0值将显示为 0")
        elif choice == "3":
            self.config.pivot['value_display']['zero_display'] = "-"
            print("✅ 0值将显示为 -")
        elif choice == "4":
            custom = input("请输入自定义显示内容: ").strip()
            self.config.pivot['value_display']['zero_display'] = custom
            print(f"✅ 0值将显示为 '{custom}'")
        else:
            print("❌ 无效选择")
    
    def _edit_null_display(self):
        """编辑空值显示"""
        current = self.config.pivot['value_display']['null_display']
        print(f"
当前空值显示: '{current}'")
        print("常用选项:")
        print("1. 无（默认）")
        print("2. --")
        print("3. 空字符串")
        print("4. 自定义")
        
        choice = input("请选择 (1-4): ").strip()
        if choice == "1":
            self.config.pivot['value_display']['null_display'] = "无"
            print("✅ 空值将显示为 '无'")
        elif choice == "2":
            self.config.pivot['value_display']['null_display'] = "--"
            print("✅ 空值将显示为 '--'")
        elif choice == "3":
            self.config.pivot['value_display']['null_display'] = ""
            print("✅ 空值将显示为空")
        elif choice == "4":
            custom = input("请输入自定义显示内容: ").strip()
            self.config.pivot['value_display']['null_display'] = custom
            print(f"✅ 空值将显示为 '{custom}'")
        else:
            print("❌ 无效选择")
    
    def _edit_text_wrapping(self):
        """编辑文本换行控制"""
        current = self.config.pivot['column_width']['no_wrap_text']
        target_cols = self.config.pivot['column_width']['target_columns']
        print(f"
当前文本换行设置: {current}")
        print(f"目标列: {target_cols}")
        
        choice = input("是否禁用类型、图案、颜色列的自动换行? (y/n): ").strip().lower()
        if choice in ['y', 'yes', '是', '1']:
            self.config.pivot['column_width']['no_wrap_text'] = True
            print("✅ 类型、图案、颜色列将不再自动换行")
        elif choice in ['n', 'no', '否', '0']:
            self.config.pivot['column_width']['no_wrap_text'] = False
            print("✅ 类型、图案、颜色列将自动换行")
        else:
            print("❌ 无效选择")
    
    def _edit_required_cols(self):
        """编辑必填列"""
        current = self.config.pivot['data_structure']['required_cols']
        print(f"
当前必填列: {current}")
        
        action = input("操作 (添加/删除/重置): ").strip().lower()
        if action == "添加":
            col = input("请输入要添加的列名: ").strip()
            if col and col not in current:
                current.append(col)
                print(f"✅ 已添加列: {col}")
            else:
                print("❌ 列已存在或输入为空")
        elif action == "删除":
            col = input("请输入要删除的列名: ").strip()
            if col in current:
                current.remove(col)
                print(f"✅ 已删除列: {col}")
            else:
                print("❌ 列不存在")
        elif action == "重置":
            default = ["类型", "图案", "颜色", "规格", "数量", "备注"]
            self.config.pivot['data_structure']['required_cols'] = default
            print("✅ 已重置为默认必填列")
        else:
            print("❌ 无效操作")
    
    def _edit_data_config(self):
        """编辑数据配置"""
        os.system('cls' if os.name == 'nt' else 'clear')
        print("📁 数据处理配置编辑")
        print("=" * 60)
        
        print("配置项:")
        print("1. 🔧 继续处理错误")
        print("2. 📄 保存到原始文件")
        print("3. 📂 创建独立输出文件")
        print("4. 🔄 合并重复数据")
        
        choice = input("请选择配置项 (1-4): ").strip()
        
        if choice == "1":
            current = self.config.data['error_handling']['continue_on_error']
            print(f"当前设置: 遇到错误时继续 = {current}")
            new_choice = input("是否遇到错误时继续处理? (y/n): ").strip().lower()
            self.config.data['error_handling']['continue_on_error'] = new_choice in ['y', 'yes', '是', '1']
        elif choice == "2":
            current = self.config.data['output']['save_to_original']
            print(f"当前设置: 保存到原始文件 = {current}")
            new_choice = input("是否保存到原始文件? (y/n): ").strip().lower()
            self.config.data['output']['save_to_original'] = new_choice in ['y', 'yes', '是', '1']
        elif choice == "3":
            current = self.config.data['output']['create_independent_file']
            print(f"当前设置: 创建独立文件 = {current}")
            new_choice = input("是否创建独立输出文件? (y/n): ").strip().lower()
            self.config.data['output']['create_independent_file'] = new_choice in ['y', 'yes', '是', '1']
        elif choice == "4":
            current = self.config.data['processing']['merge_duplicates']
            print(f"当前设置: 合并重复数据 = {current}")
            new_choice = input("是否合并重复数据? (y/n): ").strip().lower()
            self.config.data['processing']['merge_duplicates'] = new_choice in ['y', 'yes', '是', '1']
    
    def _edit_ui_config(self):
        """编辑界面配置"""
        os.system('cls' if os.name == 'nt' else 'clear')
        print("🎨 界面配置编辑")
        print("=" * 60)
        
        print("配置项:")
        print("1. 📊 显示进度信息")
        print("2. 📈 显示统计信息")
        print("3. 🌈 彩色输出")
        print("4. ⏸️ 完成后暂停")
        
        choice = input("请选择配置项 (1-4): ").strip()
        
        if choice == "1":
            current = self.config.ui['console']['show_progress']
            print(f"当前设置: 显示进度 = {current}")
            new_choice = input("是否显示处理进度? (y/n): ").strip().lower()
            self.config.ui['console']['show_progress'] = new_choice in ['y', 'yes', '是', '1']
        elif choice == "2":
            current = self.config.ui['console']['show_statistics']
            print(f"当前设置: 显示统计 = {current}")
            new_choice = input("是否显示处理统计? (y/n): ").strip().lower()
            self.config.ui['console']['show_statistics'] = new_choice in ['y', 'yes', '是', '1']
        elif choice == "3":
            current = self.config.ui['console']['colored_output']
            print(f"当前设置: 彩色输出 = {current}")
            new_choice = input("是否使用彩色输出? (y/n): ").strip().lower()
            self.config.ui['console']['colored_output'] = new_choice in ['y', 'yes', '是', '1']
        elif choice == "4":
            current = self.config.ui['console']['pause_on_completion']
            print(f"当前设置: 完成后暂停 = {current}")
            new_choice = input("是否完成后暂停等待? (y/n): ").strip().lower()
            self.config.ui['console']['pause_on_completion'] = new_choice in ['y', 'yes', '是', '1']
    
    def _reset_config(self):
        """重置配置"""
        print("
⚠️  警告: 此操作将重置所有配置为默认值")
        confirm = input("确定要重置吗? (输入 'yes' 确认): ").strip()
        
        if confirm.lower() == 'yes':
            self.config.reset_to_default()
            print("✅ 配置已重置为默认值")
        else:
            print("❌ 操作已取消")
    
    def _export_config(self):
        """导出配置"""
        export_path = input(f"
输入导出路径 (留空使用默认): ").strip()
        if not export_path:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            export_path = os.path.join('config', f'my_config_{timestamp}.json')
        
        result = self.config.export_config(export_path)
        if result:
            print(f"✅ 配置已导出到: {result}")
        else:
            print("❌ 导出失败")
    
    def _import_config(self):
        """导入配置"""
        import_path = input("
输入配置文件路径: ").strip()
        
        if not os.path.exists(import_path):
            print("❌ 文件不存在")
            return
        
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
            
            self.config._deep_update(imported_config)
            print("✅ 配置已导入成功")
        except Exception as e:
            print(f"❌ 导入失败: {str(e)}")
    
    def _save_and_exit(self):
        """保存并退出"""
        success = self.config.save_user_preferences()
        if success:
            print("✅ 配置已保存")
        else:
            print("❌ 保存失败")
        
        self.running = False

def main():
    """主函数"""
    print("🔧 启动配置管理工具...")
    
    try:
        manager = ConfigManager()
        manager.run()
    except KeyboardInterrupt:
        print("
👋 配置管理已退出")
    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")

if __name__ == "__main__":
    main()