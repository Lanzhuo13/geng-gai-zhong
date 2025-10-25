"""
配置模块初始化文件
==================

功能说明：
- 提供配置管理器的全局访问接口
- 确保配置中心在模块导入时正确初始化
- 避免循环导入问题

使用方式：
from config import config_manager
type_rules = config_manager.get('type_rules')
"""

from .config_manager import config_manager

__all__ = ['config_manager']