"""
商品信息智能解析系统 - 配置管理中心
==================================

功能说明：
- 统一管理系统所有配置项
- 支持JSON和Python配置文件格式
- 提供配置验证和默认值机制
- 支持动态配置修改和保存

使用示例：
1. 获取配置：config_manager.get('output', 'file_naming')
2. 设置配置：config_manager.set('logging', 'level', 'INFO')
3. 保存配置：config_manager.save_config('output')

配置文件说明：
- type_config.json: 商品类型提取规则配置
- quantity_config.py: 数量提取策略配置
- 其他配置由ConfigManager统一管理

维护说明：
- 添加新配置项时，在setup_default_configs()中添加默认值
- 修改配置格式时，确保向后兼容
- 定期验证配置完整性
"""

import json
import os
from typing import Dict, Any, Optional
import logging

class ConfigManager:
    """
    统一配置管理中心
    
    主要功能：
    - 自动加载所有配置文件
    - 提供统一的配置访问接口
    - 支持配置验证和错误处理
    - 支持配置持久化保存
    """
    
    def __init__(self, config_dir: str = "config"):
        """
        初始化配置管理器
        
        Args:
            config_dir (str): 配置文件目录路径，默认为"config"
        """
        self.config_dir = config_dir
        self.configs = {}  # 存储所有配置项的字典
        self.load_all_configs()  # 启动时自动加载所有配置
    
    def load_all_configs(self):
        """
        加载所有配置文件
        
        加载顺序：
        1. 统一配置文件 (unified_config.json)
        2. 类型规则配置 (type_config.json) - 兼容旧版本
        3. 数量提取配置 (quantity_config.py) - 兼容旧版本
        4. 默认配置 (确保系统完整性)
        
        异常处理：如果配置文件加载失败，使用默认配置
        """
        try:
            # 1. 优先加载统一配置文件
            unified_config_path = os.path.join(self.config_dir, "unified_config.json")
            if os.path.exists(unified_config_path):
                with open(unified_config_path, 'r', encoding='utf-8') as f:
                    unified_config = json.load(f)
                    self.configs.update(unified_config)
                logging.info("✓ 统一配置文件加载成功")
            
            # 2. 兼容旧版本：加载类型配置
            type_config_path = os.path.join(self.config_dir, "type_config.json")
            if os.path.exists(type_config_path):
                with open(type_config_path, 'r', encoding='utf-8') as f:
                    type_config = json.load(f)
                    # 合并到统一配置中
                    if 'type_rules' not in self.configs:
                        self.configs['type_rules'] = type_config.get('type_rules', {})
                logging.info("✓ 类型规则配置加载成功")
            
            # 3. 兼容旧版本：加载数量配置
            quantity_config_path = os.path.join(self.config_dir, "quantity_config.py")
            if os.path.exists(quantity_config_path):
                import sys
                original_path = sys.path.copy()
                sys.path.insert(0, self.config_dir)
                try:
                    from quantity_config import QuantityConfig
                    if 'quantity_extraction' not in self.configs:
                        self.configs['quantity_extraction'] = {
                            'mode': QuantityConfig.MODE,
                            'allow_conflict': QuantityConfig.ALLOW_CONFLICT,
                            'log_conflicts': QuantityConfig.LOG_CONFLICTS
                        }
                    logging.info("✓ 数量提取配置加载成功")
                except ImportError as e:
                    logging.warning(f"数量配置导入失败: {e}")
                finally:
                    sys.path = original_path
            
            # 4. 确保必要配置项存在
            self._ensure_required_configs()
            
            logging.info(f"配置中心初始化完成，已加载 {len(self.configs)} 个配置项")
            
        except Exception as e:
            logging.error(f"配置加载失败: {e}")
            logging.info("使用默认配置继续运行...")
            self.setup_default_configs()
    
    def _ensure_required_configs(self):
        """确保必要配置项存在"""
        # 文件路径配置
        if 'file_paths' not in self.configs:
            self.configs['file_paths'] = {
                'default_input': 'inputs/复合样本.xlsx',
                'type_config': 'config/type_config.json',
                'color_dict': 'resources/color_dict.txt',
                'output_directory': 'outputs',
                'logs_directory': 'logs'
            }
        
        # 列映射配置
        if 'column_mappings' not in self.configs:
            self.configs['column_mappings'] = {
                'data_cleaner': {
                    "宝贝名称": ["商品名称", "商品信息", "产品名称", "宝贝名称"],
                    "宝贝规格": ["规格", "型号", "规格名称", "商品规格", "宝贝规格"],
                    "数量": ["数量", "件数", "单品数量", "销量", "订单数量"]
                },
                'output_columns': ["类型", "颜色", "图案", "规格", "数量", "备注"]
            }
        
        # 处理设置
        if 'processing_settings' not in self.configs:
            self.configs['processing_settings'] = {
                'chunk_size': 5000,
                'max_workers': 4,
                'batch_size': 10000
            }
        
        # Excel格式配置
        if 'excel_format' not in self.configs:
            self.configs['excel_format'] = {
                'horizontal_align': 'center',
                'auto_column_width': True,
                'max_column_width': 50,
                'header_font_bold': True,
                'freeze_panes': 'A2'
            }
    
    def setup_default_configs(self):
        """
        设置默认配置（备用方案）
        
        当配置文件加载失败时，使用此方法设置基本可用的默认配置
        确保系统在配置异常时仍能正常运行
        """
        self.configs = {
            'type_rules': {
                "type_rules": {
                    "速干+T恤": "速干T恤",
                    "无袖+T恤": "无袖T恤",
                    "短袖+T恤": "短袖T恤",
                    "卫衣": "卫衣",
                    # 可以在此添加更多默认类型规则
                }
            },
            'quantity': {
                'mode': 'composite',       # 复合模式：同时使用独立列和规格文本
                'allow_conflict': True,    # 允许数量冲突
                'log_conflicts': True     # 记录冲突日志
            },
            'output': {
                'file_naming': '解析数据{timestamp}.xlsx',
                'timestamp_format': '%m%d%H%M',
                'columns': ['类型', '颜色', '图案', '规格', '数量', '备注'],
                'excel_format': {
                    'horizontal_align': 'center',
                    'auto_column_width': True,
                    'max_column_width': 50
                }
            },
            'logging': {
                'level': 'ERROR',
                'format': '%(asctime)s - %(levelname)s - %(message)s'
            }
        }
    
    def get(self, section: str, key: str = None, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            section (str): 配置节名称，如'output', 'logging'
            key (str, optional): 配置项键名，如'file_naming'
            default (Any, optional): 默认值，当配置不存在时返回
        
        Returns:
            Any: 配置值或默认值
            
        Example:
            >>> config_manager.get('output', 'file_naming')
            '解析数据{timestamp}.xlsx'
        """
        try:
            if key is None:
                return self.configs.get(section, default)
            section_config = self.configs.get(section, {})
            if isinstance(section_config, dict):
                return section_config.get(key, default)
            return default
        except:
            return default
    
    def set(self, section: str, key: str, value: Any):
        """
        设置配置值（运行时修改）
        
        Args:
            section (str): 配置节名称
            key (str): 配置项键名
            value (Any): 配置值
            
        Note:
            运行时修改的配置不会自动保存到文件，需要调用save_config()保存
        """
        if section not in self.configs:
            self.configs[section] = {}
        self.configs[section][key] = value
    
    def save_config(self, section: str, filename: str = None):
        """
        保存配置到文件
        
        Args:
            section (str): 要保存的配置节名称
            filename (str, optional): 文件名，默认为{section}_config.json
            
        Note:
            目前只支持保存为JSON格式，Python格式配置需要手动修改源文件
        """
        try:
            if filename is None:
                filename = f"{section}_config.json"
            
            config_path = os.path.join(self.config_dir, filename)
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(self.configs.get(section, {}), f, ensure_ascii=False, indent=2)
            
            print(f"配置已保存到: {config_path}")
            
        except Exception as e:
            print(f"配置保存失败: {e}")
    
    def validate_config(self) -> bool:
        """
        验证配置完整性
        
        Returns:
            bool: 配置是否完整有效
            
        Note:
            定期调用此方法确保系统配置的正确性
        """
        required_sections = ['output', 'logging']
        for section in required_sections:
            if section not in self.configs:
                print(f"缺少必要配置项: {section}")
                return False
        return True

# 全局配置实例 - 单例模式，整个系统共享同一个配置管理器
config_manager = ConfigManager()