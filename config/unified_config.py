#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
统一配置管理器
集中管理整个系统的所有配置项
"""

import os
import json
from datetime import datetime
from typing import Dict, Any, Optional
import logging

class UnifiedConfig:
    """统一配置类 - 集中管理所有系统配置"""
    
    def __init__(self):
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.config_dir = os.path.join(self.project_root, 'config')
        self.user_config_file = os.path.join(self.config_dir, 'user_preferences.json')
        
        # 初始化所有配置
        self._init_system_config()
        self._init_pivot_config()
        self._init_data_config()
        self._init_ui_config()
        self._init_path_config()
        
        # 加载用户自定义配置
        self._load_user_preferences()
    
    def _init_system_config(self):
        """系统基础配置"""
        self.system = {
            'name': '商品信息智能解析系统',
            'version': '2.0.0',
            'author': 'AI Assistant',
            'encoding': 'utf-8',
            'timezone': 'Asia/Shanghai',
            'language': 'zh-CN',
            'debug': False,
            'log_level': 'INFO',
            'log_format': '%(asctime)s - %(levelname)s - %(message)s'
        }
    
    def _init_pivot_config(self):
        """数据透视表配置"""
        self.pivot = {
            # 数据结构配置
            'data_structure': {
                'required_cols': ["类型", "图案", "颜色", "规格", "数量", "备注"],
                'row_groups': ["类型", "图案", "颜色"],
                'col_group': "规格",
                'agg_field': "数量",
                'agg_func': "sum"
            },
            
            # 规格排序配置
            'spec_order': {
                'defined': ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"],
                'undefined_position': 'last'  # last/first
            },
            
            # 值显示配置
            'value_display': {
                'zero_display': "",        # 0值显示
                'null_display': "无",       # 空值显示
                'negative_display': None    # 负数显示（可选）
            },
            
            # 集成配置
            'integration': {
                'default_mode': 'optimized',    # optimized/standard
                'auto_generate': True,
                'error_fallback': True,
                'log_details': True,
                'smart_mode_selection': True
            },
            
            # 输出配置
            'output': {
                'pivot_sheet': '数据透视表',
                'data_sheet': '原始数据',
                'title': '产品数据透视表',
                'timestamp_format': '%m%d%H%M',
                'overwrite': False,
                'auto_open': True,
                'auto_adjust_columns': True
            },
            
            # 列宽配置
            'column_width': {
                'auto_adjust': True,
                'target_columns': ["类型", "图案", "颜色"],
                'min_width': 8,
                'max_width': 20,
                'chinese_char_multiplier': 1.5,
                'sample_rows': 50,
                'standard_widths': [8, 10, 12, 14, 16, 18, 20, 25],
                'no_wrap_text': True  # 类型、图案、颜色列不自动换行
            }
        }
    
    def _init_data_config(self):
        """数据处理配置"""
        self.data = {
            # 输入配置
            'input': {
                'default_folder': 'inputs',
                'supported_formats': ['.xlsx', '.xls'],
                'auto_detect_encoding': True,
                'skip_empty_rows': True,
                'trim_whitespace': True
            },
            
            # 输出配置
            'output': {
                'default_folder': 'outputs',
                'backup_folder': 'backup',
                'auto_create_folders': True,
                'save_to_original': True,
                'create_independent_file': True
            },
            
            # 处理配置
            'processing': {
                'merge_duplicates': True,
                'sort_by_spec': True,
                'calculate_totals': True,
                'error_correction': True,
                'data_validation': True,
                'large_data_threshold': 1000
            },
            
            # 错误处理配置
            'error_handling': {
                'continue_on_error': True,
                'log_errors': True,
                'save_error_report': True,
                'max_errors': 100
            }
        }
    
    def _init_ui_config(self):
        """用户界面配置"""
        self.ui = {
            # 控制台配置
            'console': {
                'clear_screen': True,
                'show_progress': True,
                'show_statistics': True,
                'colored_output': True,
                'pause_on_completion': True
            },
            
            # 批处理配置
            'batch': {
                'encoding': 'utf-8',
                'chcp_code': '65001',
                'python_encoding': 'utf-8',
                'auto_fix_encoding': True
            },
            
            # 提示信息配置
            'messages': {
                'welcome': True,
                'instructions': True,
                'completion_summary': True,
                'error_details': True,
                'file_paths': True
            }
        }
    
    def _init_path_config(self):
        """路径配置"""
        self.paths = {
            # 目录路径
            'directories': {
                'root': self.project_root,
                'config': self.config_dir,
                'inputs': os.path.join(self.project_root, 'inputs'),
                'outputs': os.path.join(self.project_root, 'outputs'),
                'backup': os.path.join(self.project_root, 'backup'),
                'logs': os.path.join(self.project_root, 'logs'),
                'temp': os.path.join(self.project_root, 'temp')
            },
            
            # 文件路径
            'files': {
                'user_config': self.user_config_file,
                'error_log': os.path.join(self.project_root, 'logs', 'error.log'),
                'system_log': os.path.join(self.project_root, 'logs', 'system.log')
            },
            
            # 模块路径
            'modules': {
                'pivot_table': os.path.join(self.project_root, 'modules', 'pivot_table_module'),
                'static_pivot': os.path.join(self.project_root, 'modules', 'static_pivot_module'),
                'data_processor': os.path.join(self.project_root, 'modules', 'data_processor')
            }
        }
    
    def _load_user_preferences(self):
        """加载用户自定义配置"""
        try:
            if os.path.exists(self.user_config_file):
                with open(self.user_config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                
                # 递归更新配置
                self._deep_update(user_config)
                logging.info(f"用户配置已加载: {self.user_config_file}")
        except Exception as e:
            logging.warning(f"加载用户配置失败: {str(e)}")
    
    def _deep_update(self, user_config: Dict[str, Any]):
        """递归更新配置"""
        for key, value in user_config.items():
            if hasattr(self, key) and isinstance(value, dict):
                if isinstance(getattr(self, key), dict):
                    self._update_dict(getattr(self, key), value)
                else:
                    setattr(self, key, value)
            else:
                setattr(self, key, value)
    
    def _update_dict(self, base_dict: Dict, update_dict: Dict):
        """递归更新字典"""
        for key, value in update_dict.items():
            if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                self._update_dict(base_dict[key], value)
            else:
                base_dict[key] = value
    
    def save_user_preferences(self):
        """保存用户自定义配置"""
        try:
            # 确保配置目录存在
            os.makedirs(self.config_dir, exist_ok=True)
            
            # 准备保存的配置（只保存用户修改的部分）
            user_config = {
                'pivot': self.pivot,
                'data': self.data,
                'ui': self.ui,
                'system': {
                    'debug': self.system['debug'],
                    'log_level': self.system['log_level']
                }
            }
            
            with open(self.user_config_file, 'w', encoding='utf-8') as f:
                json.dump(user_config, f, ensure_ascii=False, indent=2)
            
            logging.info(f"用户配置已保存: {self.user_config_file}")
            return True
        except Exception as e:
            logging.error(f"保存用户配置失败: {str(e)}")
            return False
    
    def get_pivot_config_class(self):
        """获取透视表配置类（兼容现有代码）"""
        from modules.pivot_table_module.static_pivot_generator import PivotConfig
        
        # 创建配置类实例
        config = PivotConfig()
        
        # 更新配置
        data_struct = self.pivot['data_structure']
        config.required_cols = data_struct['required_cols']
        config.row_groups = data_struct['row_groups']
        config.col_group = data_struct['col_group']
        config.agg_field = data_struct['agg_field']
        config.agg_func = data_struct['agg_func']
        
        config.spec_order = self.pivot['spec_order']['defined']
        config.unspec_order = self.pivot['spec_order']['undefined_position']
        
        config.zero_display = self.pivot['value_display']['zero_display']
        config.null_display = self.pivot['value_display']['null_display']
        
        config.output.update(self.pivot['output'])
        
        return config
    
    def get_path(self, path_key: str) -> str:
        """获取路径"""
        if '.' in path_key:
            # 支持嵌套路径，如 'directories.inputs'
            keys = path_key.split('.')
            value = self.paths
            for key in keys:
                value = value[key]
            return value
        else:
            return self.paths.get(path_key, '')
    
    def get_config_value(self, section: str, key: str, default=None):
        """获取配置值"""
        section_obj = getattr(self, section, None)
        if section_obj and key in section_obj:
            return section_obj[key]
        return default
    
    def set_config_value(self, section: str, key: str, value: Any):
        """设置配置值"""
        if hasattr(self, section):
            section_obj = getattr(self, section)
            if isinstance(section_obj, dict):
                section_obj[key] = value
            else:
                setattr(self, section, value)
    
    def reset_to_default(self):
        """重置为默认配置"""
        self.__init__()
        # 删除用户配置文件
        if os.path.exists(self.user_config_file):
            os.remove(self.user_config_file)
        logging.info("配置已重置为默认值")
    
    def export_config(self, export_path: Optional[str] = None) -> str:
        """导出完整配置"""
        if not export_path:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            export_path = os.path.join(self.config_dir, f'config_export_{timestamp}.json')
        
        config_dict = {
            'system': self.system,
            'pivot': self.pivot,
            'data': self.data,
            'ui': self.ui,
            'paths': self.paths,
            'export_time': datetime.now().isoformat(),
            'version': self.system['version']
        }
        
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, ensure_ascii=False, indent=2)
            logging.info(f"配置已导出: {export_path}")
            return export_path
        except Exception as e:
            logging.error(f"导出配置失败: {str(e)}")
            return ''
    
    def print_config_summary(self):
        """打印配置摘要"""
        print("📋 统一配置摘要")
        print("=" * 50)
        print(f"🏷️  系统名称: {self.system['name']}")
        print(f"🔢 版本: {self.system['version']}")
        print(f"📊 透视表默认模式: {self.pivot['integration']['default_mode']}")
        print(f"🎯 自动生成透视表: {self.pivot['integration']['auto_generate']}")
        print(f"📁 输入目录: {self.get_path('directories.inputs')}")
        print(f"📁 输出目录: {self.get_path('directories.outputs')}")
        print(f"🔤 编码: {self.system['encoding']}")
        print(f"⚡ 自动打开文件: {self.pivot['output']['auto_open']}")
        print("=" * 50)

# 创建全局配置实例
unified_config = UnifiedConfig()

# 便捷函数
def get_config():
    """获取全局配置实例"""
    return unified_config

def get_pivot_config():
    """获取透视表配置（兼容现有代码）"""
    return unified_config.get_pivot_config_class()

def save_config():
    """保存用户配置"""
    return unified_config.save_user_preferences()

if __name__ == "__main__":
    # 测试配置系统
    config = get_config()
    config.print_config_summary()