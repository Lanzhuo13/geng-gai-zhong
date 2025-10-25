"""
透视表配置管理模块
"""

from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class ValueFieldConfig:
    """值字段配置"""
    field_name: str
    aggregate_func: str = 'sum'  # sum, count, average, max, min

class PivotConfig:
    """透视表配置主类"""
    
    def __init__(self):
        # 基础字段配置 - 使用通用名称，支持自动匹配
        self.row_fields = ['类型', '图案', '颜色']  # 三级行标签
        self.column_fields = ['规格']               # 列标签
        self.value_fields = [ValueFieldConfig('数量', 'sum')]  # 值字段
        self.filter_fields = ['备注']               # 筛选器
        
        # 列名映射配置，支持多种可能的列名
        self.column_mappings = {
            '类型': ['类型', '品类', '类别', '商品类型', '产品类型'],
            '图案': ['图案', '花纹', '样式', '设计', '花型'],
            '颜色': ['颜色', '色彩', '色系', '色调'],
            '规格': ['规格', '尺码', '尺寸', '大小', '型号'],
            '数量': ['数量', '件数', '数量', '总计', '合计'],
            '备注': ['备注', '说明', '注释', '描述', '信息']
        }
        
        # 布局样式配置
        self.layout_options = {
            'report_layout': 'tabular',        # 表格形式
            'repeat_item_labels': True,       # 重复项目标签
            'vertical_align': 'center',       # 垂直居中
            'show_expand_collapse': False,    # 取消加减按钮
            'compact_layout': True,          # 紧凑布局
            'show_totals': True,             # 显示总计
            'show_grand_totals': True        # 显示大总计
        }
        
        # 规格排序配置
        self.spec_order = ["S", "M", "L", "XL", "2XL", "3XL", "4XL", 
                          "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"]
    
    def update(self, **kwargs):
        """动态更新配置"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def validate(self) -> bool:
        """验证配置有效性"""
        # 检查必填字段
        if not self.row_fields:
            raise ValueError("行标签配置不能为空")
        if not self.value_fields:
            raise ValueError("值字段配置不能为空")
        
        # 检查值字段配置
        for value_field in self.value_fields:
            if not value_field.field_name:
                raise ValueError("值字段名称不能为空")
            if value_field.aggregate_func not in ['sum', 'count', 'average', 'max', 'min']:
                raise ValueError(f"不支持的聚合函数: {value_field.aggregate_func}")
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'row_fields': self.row_fields,
            'column_fields': self.column_fields,
            'value_fields': [
                {'field_name': vf.field_name, 'aggregate_func': vf.aggregate_func}
                for vf in self.value_fields
            ],
            'filter_fields': self.filter_fields,
            'layout_options': self.layout_options,
            'spec_order': self.spec_order
        }
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'PivotConfig':
        """从字典创建配置"""
        config = cls()
        
        if 'row_fields' in config_dict:
            config.row_fields = config_dict['row_fields']
        if 'column_fields' in config_dict:
            config.column_fields = config_dict['column_fields']
        if 'value_fields' in config_dict:
            config.value_fields = [
                ValueFieldConfig(**vf_dict) for vf_dict in config_dict['value_fields']
            ]
        if 'filter_fields' in config_dict:
            config.filter_fields = config_dict['filter_fields']
        if 'layout_options' in config_dict:
            config.layout_options.update(config_dict['layout_options'])
        if 'spec_order' in config_dict:
            config.spec_order = config_dict['spec_order']
        
        return config
    
    def map_columns(self, available_columns: list) -> dict:
        """
        将可用列名映射到透视表配置中的标准列名
        
        Args:
            available_columns: 数据中实际存在的列名列表
            
        Returns:
            dict: 映射结果，键为标准列名，值为实际列名
        """
        mapping_result = {}
        
        for standard_name, possible_names in self.column_mappings.items():
            # 查找匹配的列名
            matched_column = None
            for possible_name in possible_names:
                if possible_name in available_columns:
                    matched_column = possible_name
                    break
            
            if matched_column:
                mapping_result[standard_name] = matched_column
        
        return mapping_result
    
    def get_mapped_config(self, available_columns: list) -> dict:
        """
        根据可用列名获取映射后的透视表配置
        
        Args:
            available_columns: 数据中实际存在的列名列表
            
        Returns:
            dict: 映射后的配置
        """
        column_mapping = self.map_columns(available_columns)
        
        # 创建映射后的配置
        mapped_config = {
            'row_fields': [],
            'column_fields': [],
            'value_fields': [],
            'filter_fields': []
        }
        
        # 映射行字段
        for field in self.row_fields:
            if field in column_mapping:
                mapped_config['row_fields'].append(column_mapping[field])
        
        # 映射列字段
        for field in self.column_fields:
            if field in column_mapping:
                mapped_config['column_fields'].append(column_mapping[field])
        
        # 映射值字段
        for value_field in self.value_fields:
            if value_field.field_name in column_mapping:
                mapped_config['value_fields'].append({
                    'field_name': column_mapping[value_field.field_name],
                    'aggregate_func': value_field.aggregate_func
                })
        
        # 映射筛选字段
        for field in self.filter_fields:
            if field in column_mapping:
                mapped_config['filter_fields'].append(column_mapping[field])
        
        return mapped_config
    
    def map_columns(self, available_columns: list) -> dict:
        """
        将可用列名映射到透视表配置中的标准列名
        
        Args:
            available_columns: 数据中实际存在的列名列表
            
        Returns:
            dict: 映射结果，键为标准列名，值为实际列名
        """
        mapping_result = {}
        
        for standard_name, possible_names in self.column_mappings.items():
            # 查找匹配的列名
            matched_column = None
            for possible_name in possible_names:
                if possible_name in available_columns:
                    matched_column = possible_name
                    break
            
            if matched_column:
                mapping_result[standard_name] = matched_column
        
        return mapping_result
    
    def get_mapped_config(self, available_columns: list) -> dict:
        """
        根据可用列名获取映射后的透视表配置
        
        Args:
            available_columns: 数据中实际存在的列名列表
            
        Returns:
            dict: 映射后的配置
        """
        column_mapping = self.map_columns(available_columns)
        
        # 创建映射后的配置
        mapped_config = {
            'row_fields': [],
            'column_fields': [],
            'value_fields': [],
            'filter_fields': []
        }
        
        # 映射行字段
        for field in self.row_fields:
            if field in column_mapping:
                mapped_config['row_fields'].append(column_mapping[field])
        
        # 映射列字段
        for field in self.column_fields:
            if field in column_mapping:
                mapped_config['column_fields'].append(column_mapping[field])
        
        # 映射值字段
        for value_field in self.value_fields:
            if value_field.field_name in column_mapping:
                mapped_config['value_fields'].append({
                    'field_name': column_mapping[value_field.field_name],
                    'aggregate_func': value_field.aggregate_func
                })
        
        # 映射筛选字段
        for field in self.filter_fields:
            if field in column_mapping:
                mapped_config['filter_fields'].append(column_mapping[field])
        
        return mapped_config