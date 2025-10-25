"""
透视表生成器模块
负责构建Excel动态透视表
"""

import openpyxl
import logging
from typing import List, Dict, Any, Optional
import pandas as pd

from .pivot_config import PivotConfig

class PivotTableGenerator:
    """透视表生成器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def create_pivot_table(self, workbook, data_sheet_name: str, config: PivotConfig) -> bool:
        """
        创建透视表对象
        
        Args:
            workbook: Excel工作簿
            data_sheet_name: 数据源工作表名称
            config: 透视表配置
            
        Returns:
            bool: 创建是否成功
        """
        try:
            # 验证配置
            config.validate()
            
            # 验证数据源工作表
            if data_sheet_name not in workbook.sheetnames:
                raise ValueError(f"数据源工作表不存在: {data_sheet_name}")
            
            data_sheet = workbook[data_sheet_name]
            
            # 检查数据表是否为空
            if data_sheet.max_row <= 1:  # 只有标题行
                raise ValueError("数据源工作表为空或只有标题行")
            
            # 创建透视表工作表
            pivot_sheet_name = "商品分析透视表"
            if pivot_sheet_name in workbook.sheetnames:
                workbook.remove(workbook[pivot_sheet_name])
            
            pivot_sheet = workbook.create_sheet(pivot_sheet_name)
            
            # 使用pandas创建透视表数据
            df = self._sheet_to_dataframe(data_sheet)
            
            # 创建透视表
            pivot_df = self._create_pivot_dataframe(df, config)
            
            # 将透视表数据写入工作表
            self._write_pivot_to_sheet(pivot_df, pivot_sheet, config)
            
            # 设置工作表格式
            self._format_pivot_sheet(pivot_sheet)
            
            self.logger.info("透视表创建成功")
            return True
            
        except Exception as e:
            self.logger.error(f"创建透视表失败: {str(e)}")
            return False
    
    def _sheet_to_dataframe(self, sheet) -> pd.DataFrame:
        """将工作表转换为DataFrame"""
        data = []
        headers = []
        
        # 读取标题行
        for col_idx, cell in enumerate(sheet[1]):
            if cell.value:
                headers.append(cell.value)
        
        # 读取数据行
        for row_idx in range(2, sheet.max_row + 1):
            row_data = {}
            for col_idx, header in enumerate(headers):
                if col_idx < sheet.max_column:
                    cell_value = sheet.cell(row=row_idx, column=col_idx+1).value
                    row_data[header] = cell_value
            
            if any(row_data.values()):  # 跳过空行
                data.append(row_data)
        
        return pd.DataFrame(data)
    
    def _create_pivot_dataframe(self, df: pd.DataFrame, config: PivotConfig) -> pd.DataFrame:
        """使用pandas创建透视表数据"""
        # 获取可用列名
        available_columns = list(df.columns)
        
        # 获取映射后的配置
        mapped_config = config.get_mapped_config(available_columns)
        
        # 检查是否有足够的字段用于透视表
        if not mapped_config['row_fields']:
            # 如果没有匹配的行字段，使用前3个文本列作为行字段
            text_columns = [col for col in df.columns if df[col].dtype == 'object']
            if len(text_columns) >= 3:
                mapped_config['row_fields'] = text_columns[:3]
            elif len(text_columns) > 0:
                mapped_config['row_fields'] = text_columns
            else:
                # 如果没有文本列，使用前3列
                mapped_config['row_fields'] = available_columns[:min(3, len(available_columns))]
        
        if not mapped_config['value_fields']:
            # 如果没有匹配的值字段，查找数值列
            numeric_columns = [col for col in df.columns if df[col].dtype in ['int64', 'float64']]
            if numeric_columns:
                mapped_config['value_fields'] = [{'field_name': numeric_columns[0], 'aggregate_func': 'sum'}]
            else:
                # 如果没有数值列，使用最后一列作为值字段（计数）
                last_column = available_columns[-1]
                mapped_config['value_fields'] = [{'field_name': last_column, 'aggregate_func': 'count'}]
        
        # 提取配置参数
        row_fields = mapped_config['row_fields']
        column_fields = mapped_config['column_fields']
        value_fields = mapped_config['value_fields']
        
        # 创建聚合函数字典
        aggfunc_dict = {}
        for vf in value_fields:
            aggfunc_dict[vf['field_name']] = vf['aggregate_func']
        
        # 创建透视表
        pivot_df = df.pivot_table(
            index=row_fields,
            columns=column_fields if column_fields else None,
            values=[vf['field_name'] for vf in value_fields],
            aggfunc=aggfunc_dict,
            fill_value=0,
            margins=True
        )
        
        return pivot_df
    
    def _write_pivot_to_sheet(self, pivot_df: pd.DataFrame, sheet, config: PivotConfig):
        """将透视表数据写入工作表"""
        # 重置索引，将行标签转换为列
        pivot_df = pivot_df.reset_index()
        
        # 写入标题行
        headers = []
        
        # 添加行标签标题
        headers.extend(config.row_fields)
        
        # 添加列标签标题
        if hasattr(pivot_df.columns, 'levels'):
            # 多级列索引
            for level in range(pivot_df.columns.nlevels):
                if level == 0:
                    # 第一级是值字段名称
                    continue
                col_headers = [str(col[level]) if not pd.isna(col[level]) else '' 
                             for col in pivot_df.columns]
                headers.extend(col_headers)
        else:
            # 单级列索引
            headers.extend([str(col) for col in pivot_df.columns if col not in config.row_fields])
        
        # 写入标题行
        for col_idx, header in enumerate(headers, 1):
            sheet.cell(row=1, column=col_idx, value=header)
        
        # 写入数据行
        for row_idx, (_, row) in enumerate(pivot_df.iterrows(), 2):
            for col_idx, value in enumerate(row, 1):
                sheet.cell(row=row_idx, column=col_idx, value=value)
    
    def _format_pivot_sheet(self, sheet):
        """设置透视表工作表格式"""
        try:
            # 设置列宽自适应
            for col in sheet.columns:
                max_length = 0
                column_letter = openpyxl.utils.get_column_letter(col[0].column)
                
                for cell in col:
                    try:
                        if cell.value:
                            # 计算文本长度，考虑中文字符
                            cell_length = len(str(cell.value)) * 1.5
                            max_length = max(max_length, cell_length)
                    except:
                        pass
                
                # 限制最大宽度
                adjusted_width = min(max_length + 4, 50)
                sheet.column_dimensions[column_letter].width = adjusted_width
            
            # 冻结首行
            sheet.freeze_panes = 'A2'
            
            # 设置标题行样式
            if sheet.max_row > 0:
                for cell in sheet[1]:
                    cell.font = openpyxl.styles.Font(bold=True)
                    cell.fill = openpyxl.styles.PatternFill(
                        start_color="D3D3D3", 
                        end_color="D3D3D3", 
                        fill_type="solid"
                    )
            
            self.logger.debug("透视表工作表格式设置完成")
            
        except Exception as e:
            self.logger.warning(f"设置工作表格式失败: {str(e)}")
    
    def validate_data_sheet(self, data_sheet) -> bool:
        """验证数据源工作表是否包含必要的列"""
        try:
            if data_sheet.max_row < 2:
                self.logger.warning("数据源工作表为空或只有标题行")
                return False
            
            # 检查标题行
            headers = [cell.value for cell in data_sheet[1] if cell.value]
            
            # 检查是否有足够的数据列用于透视表分析
            if len(headers) < 3:
                self.logger.warning(f"数据源列数不足，只有{len(headers)}列")
                return False
            
            # 检查是否有数值列用于汇总
            has_numeric_columns = False
            for row_idx in range(2, min(10, data_sheet.max_row + 1)):  # 检查前几行数据
                for col_idx, header in enumerate(headers):
                    cell_value = data_sheet.cell(row=row_idx, column=col_idx+1).value
                    if isinstance(cell_value, (int, float)) and cell_value != 0:
                        has_numeric_columns = True
                        break
                if has_numeric_columns:
                    break
            
            if not has_numeric_columns:
                self.logger.warning("数据源缺少数值列用于透视表汇总")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"验证数据源失败: {str(e)}")
            return False