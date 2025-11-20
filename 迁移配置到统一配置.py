#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
配置迁移工具
将现有的分散配置迁移到统一配置系统
"""

import os
import sys
import json
from datetime import datetime

# 添加项目根目录到sys.path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def migrate_config():
    """迁移现有配置到统一配置"""
    print("🔄 开始配置迁移...")
    print("=" * 50)
    
    try:
        # 1. 检查现有配置文件
        existing_configs = {}
        
        # 检查透视表集成配置
        pivot_integration_file = os.path.join('config', 'pivot_integration_config.py')
        if os.path.exists(pivot_integration_file):
            print("📊 发现透视表集成配置")
            # 这里可以解析现有的配置文件并提取设置
            # 由于是Python文件，我们需要更复杂的解析逻辑
            existing_configs['pivot_integration'] = extract_pivot_integration_config()
        
        # 检查用户偏好配置
        user_preferences_file = os.path.join('config', 'user_pivot_preferences.json')
        if os.path.exists(user_preferences_file):
            print("👤 发现用户偏好配置")
            with open(user_preferences_file, 'r', encoding='utf-8') as f:
                existing_configs['user_preferences'] = json.load(f)
        
        # 2. 创建统一配置
        from config.unified_config import UnifiedConfig
        unified_config = UnifiedConfig()
        
        # 3. 迁移现有配置
        if existing_configs:
            print("📥 正在迁移现有配置...")
            
            # 迁移用户偏好
            if 'user_preferences' in existing_configs:
                migrate_user_preferences(unified_config, existing_configs['user_preferences'])
            
            # 迁移透视表集成配置
            if 'pivot_integration' in existing_configs:
                migrate_pivot_integration(unified_config, existing_configs['pivot_integration'])
            
            print("✅ 配置迁移完成")
        else:
            print("ℹ️  未发现现有配置，使用默认配置")
        
        # 4. 保存统一配置
        success = unified_config.save_user_preferences()
        if success:
            print("💾 统一配置已保存")
        
        # 5. 备份旧配置文件
        backup_old_configs()
        
        print("\n🎉 配置迁移完成！")
        print("现在可以使用:")
        print("  - python 配置管理工具.py  # 图形化配置管理")
        print("  - python main_large_data.py # 主程序使用统一配置")
        
    except Exception as e:
        print(f"❌ 迁移失败: {str(e)}")
        import traceback
        traceback.print_exc()

def extract_pivot_integration_config():
    """从透视表集成配置文件提取设置"""
    config = {}
    
    try:
        # 读取配置文件内容
        with open('config/pivot_integration_config.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 简单的字符串匹配提取配置值
        # 注意：这是一个简化版本，实际生产环境可能需要更复杂的解析
        
        if "default_mode = 'optimized'" in content:
            config['default_mode'] = 'optimized'
        elif "default_mode = 'standard'" in content:
            config['default_mode'] = 'standard'
        
        if "auto_generate = True" in content:
            config['auto_generate'] = True
        elif "auto_generate = False" in content:
            config['auto_generate'] = False
        
        if "error_fallback = True" in content:
            config['error_fallback'] = True
        elif "error_fallback = False" in content:
            config['error_fallback'] = False
        
        return config
        
    except Exception as e:
        print(f"⚠️  提取透视表配置失败: {str(e)}")
        return {}

def migrate_user_preferences(unified_config, user_prefs):
    """迁移用户偏好设置"""
    try:
        # 迁移透视表相关设置
        if 'pivot' in user_prefs:
            pivot_prefs = user_prefs['pivot']
            
            # 更新集成设置
            if 'integration' in pivot_prefs:
                integration = pivot_prefs['integration']
                if 'default_mode' in integration:
                    unified_config.pivot['integration']['default_mode'] = integration['default_mode']
                if 'auto_generate' in integration:
                    unified_config.pivot['integration']['auto_generate'] = integration['auto_generate']
                if 'error_fallback' in integration:
                    unified_config.pivot['integration']['error_fallback'] = integration['error_fallback']
            
            # 更新输出设置
            if 'output' in pivot_prefs:
                output = pivot_prefs['output']
                if 'auto_open' in output:
                    unified_config.pivot['output']['auto_open'] = output['auto_open']
                if 'timestamp_format' in output:
                    unified_config.pivot['output']['timestamp_format'] = output['timestamp_format']
        
        print("✅ 用户偏好迁移完成")
        
    except Exception as e:
        print(f"⚠️  用户偏好迁移失败: {str(e)}")

def migrate_pivot_integration(unified_config, pivot_config):
    """迁移透视表集成配置"""
    try:
        if 'default_mode' in pivot_config:
            unified_config.pivot['integration']['default_mode'] = pivot_config['default_mode']
        
        if 'auto_generate' in pivot_config:
            unified_config.pivot['integration']['auto_generate'] = pivot_config['auto_generate']
        
        if 'error_fallback' in pivot_config:
            unified_config.pivot['integration']['error_fallback'] = pivot_config['error_fallback']
        
        print("✅ 透视表集成配置迁移完成")
        
    except Exception as e:
        print(f"⚠️  透视表集成配置迁移失败: {str(e)}")

def backup_old_configs():
    """备份旧配置文件"""
    backup_dir = os.path.join('config', 'backup', datetime.now().strftime('%Y%m%d_%H%M%S'))
    os.makedirs(backup_dir, exist_ok=True)
    
    files_to_backup = [
        'config/pivot_integration_config.py',
        'config/user_pivot_preferences.json'
    ]
    
    for file_path in files_to_backup:
        if os.path.exists(file_path):
            filename = os.path.basename(file_path)
            backup_path = os.path.join(backup_dir, filename)
            
            try:
                import shutil
                shutil.copy2(file_path, backup_path)
                print(f"📦 已备份: {file_path} -> {backup_path}")
            except Exception as e:
                print(f"⚠️  备份失败 {file_path}: {str(e)}")

def main():
    """主函数"""
    print("🔄 配置迁移工具")
    print("将现有分散配置迁移到统一配置系统")
    print()
    
    # 检查是否需要迁移
    config_dir = 'config'
    if not os.path.exists(config_dir):
        print("ℹ️  配置目录不存在，无需迁移")
        return
    
    confirm = input("确定要开始配置迁移吗? (y/n): ").strip().lower()
    if confirm in ['y', 'yes', '是']:
        migrate_config()
    else:
        print("❌ 迁移已取消")

if __name__ == "__main__":
    main()