"""
错误处理器模块 (error_handler.py)
==================================

功能说明：
- 商品信息智能解析系统的错误信息聚合和报告生成模块
- 提供统一的错误记录和管理机制
- 支持新颜色发现的特殊处理

主要功能：
1. 错误聚合：按原始行号聚合来自不同模块的错误信息
2. 新颜色发现：自动识别和记录新发现的颜色
3. 报告生成：生成格式化的错误报告
4. 数据导出：提供错误数据和新颜色数据的导出功能

维护说明：
- 扩展错误类型时，更新log方法的处理逻辑
- 修改报告格式时，确保与主程序兼容
- 添加新的数据收集功能时，保持接口简洁
"""

from collections import defaultdict
import logging
from typing import Dict, List

class ErrorAggregator:
    """
    错误聚合器类
    
    功能：
    - 统一管理系统中各模块产生的错误信息
    - 支持按原始行号聚合错误，便于问题定位
    - 提供新颜色发现的特殊处理机制
    
    使用场景：
    - 各处理模块记录处理过程中的错误
    - 主程序生成错误报告供用户查看
    - 系统维护时分析错误模式
    """
    
    def __init__(self):
        """
        初始化错误聚合器
        
        功能：
        - 创建错误字典和新颜色集合
        - 准备后续的错误记录和报告生成
        """
        # 使用defaultdict自动创建列表，便于按行号聚合错误
        self.errors = defaultdict(list)
        
        # 存储新发现的颜色，用于后续分析和扩展
        self.new_colors = set()
    
    def log(self, module: str, orig_row: int, msg: str):
        """
        记录错误或信息
        
        功能：
        - 记录来自不同模块的错误信息
        - 自动识别新颜色发现并单独存储
        - 按原始行号聚合错误，便于问题定位
        
        参数：
        - module: str，产生错误的模块名称
        - orig_row: int，原始行号（用于定位问题行）
        - msg: str，错误信息或提示信息
        
        特殊处理：
        - 如果消息包含"发现新颜色"，自动提取颜色并存储
        """
        # 1. 记录错误信息，格式为"模块名:错误信息"
        self.errors[orig_row].append(f"{module}:{msg}")
        
        # 2. 特殊处理：如果是新颜色发现，记录下来
        if "发现新颜色" in msg:
            # 从消息中提取颜色名称（假设格式为"发现新颜色:颜色名"）
            color = msg.split(":")[1].strip()
            self.new_colors.add(color)
    
    def generate_report(self) -> Dict[str, str]:
        """
        生成错误报告
        
        功能：
        - 将聚合的错误信息转换为报告格式
        - 按原始行号组织错误信息
        - 提供简洁的错误摘要
        
        返回值：
        - Dict[str, str]: 错误报告字典
          - 键：原始行号（字符串格式）
          - 值：该行的所有错误信息（用分号分隔）
        """
        # 将每个行号的错误列表合并为分号分隔的字符串，键转换为字符串
        return {str(row): ";".join(errs) for row, errs in self.errors.items()}
    
    def get_new_colors(self) -> List[str]:
        """
        获取新发现的颜色
        
        功能：
        - 返回系统中新发现的颜色列表
        - 用于后续的颜色库扩展和系统优化
        
        返回值：
        - List[str]: 新发现的颜色名称列表
        """
        return list(self.new_colors)