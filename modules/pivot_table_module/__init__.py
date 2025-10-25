"""
独立数据透视表模块
提供完整的Excel动态透视表功能
"""

from .pivot_config import PivotConfig, ValueFieldConfig
from .pivot_generator import PivotTableGenerator
from .excel_integration import ExcelPivotIntegrator

class PivotTableModule:
    """数据透视表模块主类"""
    
    def __init__(self):
        self.config = PivotConfig()
        self.generator = PivotTableGenerator()
        self.integrator = ExcelPivotIntegrator()
    
    def create_product_analysis(self, input_file: str, output_file: str = None) -> str:
        """
        创建商品分析透视表
        
        Args:
            input_file: 输入数据文件路径
            output_file: 输出文件路径（可选，自动生成）
            
        Returns:
            str: 输出文件路径
        """
        return self.integrator.create_pivot_analysis(input_file, output_file, self.config)
    
    def add_pivot_to_existing(self, file_path: str) -> bool:
        """
        在现有文件中添加透视表
        
        Args:
            file_path: 现有Excel文件路径
            
        Returns:
            bool: 操作是否成功
        """
        return self.integrator.add_pivot_table(file_path, self.config)
    
    def get_default_config(self) -> PivotConfig:
        """获取默认配置"""
        return self.config
    
    def update_config(self, **kwargs):
        """更新配置参数"""
        self.config.update(**kwargs)

# 导出主要类
__all__ = ['PivotTableModule', 'PivotConfig', 'ValueFieldConfig', 'PivotTableGenerator', 'ExcelPivotIntegrator']