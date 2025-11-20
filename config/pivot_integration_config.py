#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
透视表集成配置管理
管理优化版和标准版透视表的配置和切换
"""

import os
from typing import Dict, Any, Optional

class PivotIntegrationConfig:
    """透视表集成配置类"""
    
    def __init__(self):
        self.default_mode = "optimized"  # 默认使用优化版
        self.fallback_enabled = True   # 启用降级机制
        
        # 优化版默认配置
        self.optimized_defaults = {
            'auto_open': True,
            'overwrite': False,
            'zero_display': "",
            'null_display': "无",
            'timestamp_format': "%m%d%H%M",
            'spec_order': ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"],
            'required_cols': ["类型", "图案", "颜色", "规格", "数量", "备注"],
            'row_groups': ["类型", "图案", "颜色"],
            'col_group': "规格",
            'agg_field': "数量",
            'agg_func': "sum"
        }
        
        # 标准版默认配置
        self.standard_defaults = {
            'auto_open': True,
            'output_timestamp': True,
            'backup_original': True,
            'spec_order': ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"],
            'required_columns': ['类型', '图案', '颜色', '规格', '数量', '备注']
        }
        
        # 集成选项
        self.integration_options = {
            'auto_generate': True,      # 数据解析后自动生成透视表
            'generate_mode': 'optimized', # 'optimized', 'standard', 'both'
            'error_fallback': True,     # 错误时降级到标准版
            'validate_data': True,       # 生成前验证数据
            'cleanup_temp': True,        # 清理临时文件
            'log_details': True          # 详细日志记录
        }
    
    def get_config(self, mode: str, **overrides) -> Dict[str, Any]:
        """
        获取指定模式的配置
        
        Args:
            mode: 'optimized' 或 'standard'
            **overrides: 覆盖的配置项
            
        Returns:
            配置字典
        """
        if mode == "optimized":
            config = self.optimized_defaults.copy()
        elif mode == "standard":
            config = self.standard_defaults.copy()
        else:
            raise ValueError(f"不支持的模式: {mode}")
        
        # 应用覆盖配置
        config.update(overrides)
        return config
    
    def get_integration_config(self) -> Dict[str, Any]:
        """获取集成配置"""
        return self.integration_options.copy()
    
    def update_integration_config(self, **updates):
        """更新集成配置"""
        self.integration_options.update(updates)
    
    def save_user_preferences(self, file_path: str = None):
        """保存用户偏好到文件"""
        if file_path is None:
            file_path = os.path.join(os.path.dirname(__file__), "user_pivot_preferences.json")
        
        import json
        user_prefs = {
            'default_mode': self.default_mode,
            'integration_options': self.integration_options,
            'optimized_overrides': {},
            'standard_overrides': {}
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(user_prefs, f, ensure_ascii=False, indent=2)
    
    def load_user_preferences(self, file_path: str = None):
        """从文件加载用户偏好"""
        if file_path is None:
            file_path = os.path.join(os.path.dirname(__file__), "user_pivot_preferences.json")
        
        if not os.path.exists(file_path):
            return False
        
        try:
            import json
            with open(file_path, 'r', encoding='utf-8') as f:
                user_prefs = json.load(f)
            
            self.default_mode = user_prefs.get('default_mode', 'optimized')
            self.integration_options.update(user_prefs.get('integration_options', {}))
            return True
        except Exception as e:
            print(f"加载用户偏好失败: {e}")
            return False
    
    def get_best_config_for_data(self, data_size: int, has_errors: bool = False) -> str:
        """
        根据数据特征推荐最佳配置模式
        
        Args:
            data_size: 数据行数
            has_errors: 是否有数据错误
            
        Returns:
            推荐的模式: 'optimized', 'standard', 'both'
        """
        # 数据量很大且有错误时，推荐使用标准版（更稳定）
        if data_size > 50000 and has_errors:
            return "standard"
        
        # 数据量正常且无错误时，推荐优化版
        if data_size < 50000 and not has_errors:
            return "optimized"
        
        # 其他情况推荐两者都生成
        return "both"
    
    def should_auto_generate(self) -> bool:
        """判断是否应该自动生成透视表"""
        return self.integration_options.get('auto_generate', True)
    
    def get_error_fallback_mode(self) -> str:
        """获取错误降级模式"""
        if self.integration_options.get('error_fallback', True):
            return "standard"
        return None

# 全局配置实例
pivot_integration_config = PivotIntegrationConfig()

def get_optimized_config_for_main_program(data_file_path: str = None) -> object:
    """
    为主程序获取优化版透视表配置
    
    Args:
        data_file_path: 数据文件路径（可选）
        
    Returns:
        OptimizedPivotConfig: 优化版配置对象
    """
    from modules.pivot_table_module.static_pivot_generator import OptimizedPivotConfig
    
    config = OptimizedPivotConfig()
    
    # 应用集成配置
    integration_config = pivot_integration_config.get_config("optimized")
    
    # 更新配置
    config.output['auto_open'] = integration_config.get('auto_open', True)
    config.output['overwrite'] = integration_config.get('overwrite', False)
    config.zero_display = integration_config.get('zero_display', "")
    config.null_display = integration_config.get('null_display', "无")
    config.output['timestamp_format'] = integration_config.get('timestamp_format', "%m%d%H%M")
    
    # 更新规格排序（如果指定）
    if 'spec_order' in integration_config:
        config.spec_order = integration_config['spec_order']
    
    # 更新数据结构配置（如果指定）
    if 'required_cols' in integration_config:
        config.required_cols = integration_config['required_cols']
    if 'row_groups' in integration_config:
        config.row_groups = integration_config['row_groups']
    if 'col_group' in integration_config:
        config.col_group = integration_config['col_group']
    if 'agg_field' in integration_config:
        config.agg_field = integration_config['agg_field']
    
    return config

def get_standard_config_for_main_program() -> Dict[str, Any]:
    """为主程序获取标准版透视表配置"""
    return pivot_integration_config.get_config("standard")

def setup_pivot_integration():
    """设置透视表集成"""
    # 加载用户偏好
    pivot_integration_config.load_user_preferences()
    
    # 确保输出目录存在
    os.makedirs("outputs", exist_ok=True)
    
    print("📊 透视表集成设置已加载")
    print(f"   默认模式: {pivot_integration_config.default_mode}")
    print(f"   自动生成: {pivot_integration_config.integration_options.get('auto_generate', True)}")
    print(f"   错误降级: {pivot_integration_config.integration_options.get('error_fallback', True)}")