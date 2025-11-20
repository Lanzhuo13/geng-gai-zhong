#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
静态数据透视表模块 - 系统集成版
提供自动化数据透视表生成和文件打开功能
"""

import os
import sys
import logging
import subprocess
import platform
from datetime import datetime
from typing import Optional, Tuple, Dict, Any
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.filters import AutoFilter

# 添加模块路径
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

class StaticPivotModule:
    """
    静态数据透视表系统模块
    
    功能特点：
    1. 模块化设计，高可复用性
    2. 自动化文件生成和打开
    3. 完善的错误处理机制
    4. 与现有系统无缝集成
    5. 支持批量和单个文件处理
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化静态透视表模块
        
        Args:
            config: 配置参数字典
        """
        self.config = config or self._get_default_config()
        self.logger = self._setup_logger()
        self.style_config = self._get_style_config()
        
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            'auto_open': True,                    # 自动打开生成的文件
            'output_timestamp': True,             # 输出文件名包含时间戳
            'backup_original': True,              # 备份原始文件
            'spec_order': ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"],
            'required_columns': ['类型', '图案', '颜色', '规格', '数量', '备注'],
            'output_folder': 'outputs',
            'sheet_name_pivot': '数据透视表',
            'sheet_name_data': '原始数据'
        }
    
    def _setup_logger(self) -> logging.Logger:
        """设置日志记录器"""
        logger = logging.getLogger('StaticPivotModule')
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger
    
    def _get_style_config(self) -> Dict[str, Any]:
        """获取样式配置"""
        return {
            # 字体配置
            'font_12': Font(name='微软雅黑', size=12, bold=True),
            'font_12_white': Font(name='微软雅黑', size=12, bold=True, color='FFFFFF'),
            'font_14_bold': Font(name='微软雅黑', size=14, bold=True),
            
            # 填充颜色
            'header_fill': PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid'),
            'stripe1_fill': PatternFill(start_color='B8CCE4', end_color='B8CCE4', fill_type='solid'),
            'stripe2_fill': PatternFill(start_color='DCE6F1', end_color='DCE6F1', fill_type='solid'),
            'data_fill': PatternFill(start_color='FFFFFF', end_color='FFFFFF', fill_type='solid'),
            
            # 对齐方式
            'center_alignment': Alignment(horizontal='center', vertical='center', wrap_text=True),
            
            # 边框
            'thin_border': Border(
                left=Side(style='thin', color='000000'),
                right=Side(style='thin', color='000000'),
                top=Side(style='thin', color='000000'),
                bottom=Side(style='thin', color='000000')
            )
        }
    
    def validate_input_data(self, df: pd.DataFrame) -> Tuple[bool, str]:
        """
        验证输入数据格式
        
        Args:
            df: 输入数据DataFrame
            
        Returns:
            Tuple[bool, str]: (是否有效, 错误信息)
        """
        try:
            # 获取必需列配置
            required_columns = self.config.get('required_columns', ['类型', '图案', '颜色', '规格', '数量', '备注'])
            
            # 检查必需列是否存在
            missing_cols = [col for col in required_columns if col not in df.columns]
            if missing_cols:
                return False, f"缺少必要列: {', '.join(missing_cols)}"
            
            # 检查数据是否为空
            if df.empty:
                return False, "数据为空"
            
            # 检查数量列是否为数字
            try:
                pd.to_numeric(df['数量'], errors='coerce')
            except Exception as e:
                return False, f"数量列包含非数字数据: {str(e)}"
            
            return True, ""
            
        except Exception as e:
            return False, f"数据验证失败: {str(e)}"
    
    def generate_output_path(self, input_path: str) -> str:
        """
        生成输出文件路径
        
        Args:
            input_path: 输入文件路径
            
        Returns:
            str: 输出文件路径
        """
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        
        if self.config.get('output_timestamp', True):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{base_name}_静态透视表_{timestamp}.xlsx"
        else:
            filename = f"{base_name}_静态透视表.xlsx"
        
        output_folder = self.config.get('output_folder', 'outputs')
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
        
        return os.path.join(output_folder, filename)
    
    def create_pivot_table(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        创建数据透视表
        
        Args:
            df: 输入数据DataFrame
            
        Returns:
            pd.DataFrame: 透视表数据
        """
        try:
            # 按照配置的规格排序规则
            spec_order = self.config.get('spec_order', ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"])
            existing_specs = df['规格'].unique()
            
            # 按规则排序，不在规则中的规格排在最后
            sorted_specs = []
            for spec in spec_order:
                if spec in existing_specs:
                    sorted_specs.append(spec)
            
            # 添加不在规则中的其他规格
            for spec in existing_specs:
                if spec not in sorted_specs:
                    sorted_specs.append(spec)
            
            # 创建数据透视表
            pivot_df = pd.pivot_table(
                df,
                values='数量',
                index=['类型', '图案', '颜色'],
                columns='规格',
                aggfunc='sum',
                fill_value=0,
                margins=False
            )
            
            # 重新排列规格列
            existing_columns = [col for col in sorted_specs if col in pivot_df.columns]
            if existing_columns:
                pivot_df = pivot_df[existing_columns]
            
            return pivot_df.reset_index()
            
        except Exception as e:
            self.logger.warning(f"创建透视表失败，使用备用方案: {str(e)}")
            # 备用方案：使用groupby
            pivot_df = df.groupby(['类型', '图案', '颜色', '规格'])['数量'].sum().unstack(fill_value=0)
            return pivot_df.reset_index()
    
    def create_pivot_worksheet(self, wb: 'openpyxl.workbook.workbook.Workbook', df: pd.DataFrame) -> 'openpyxl.worksheet.worksheet.Worksheet':
        """
        创建数据透视表工作表
        
        Args:
            wb: Excel工作簿
            df: 透视表数据
            
        Returns:
            openpyxl.Worksheet: 创建的工作表
        """
        sheet_name = self.config.get('sheet_name_pivot', '数据透视表')
        ws = wb.create_sheet(sheet_name, 0)
        
        # 添加标题
        title_cell = ws.cell(1, 1, "产品数据透视表")
        title_cell.font = self.style_config['font_14_bold']
        title_cell.alignment = self.style_config['center_alignment']
        ws.merge_cells('A1:H1')
        
        # 准备表头
        headers = ['备注'] + list(df.columns) + ['总计']
        start_row = 2
        
        # 写入表头
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(start_row, col_idx, str(header))
            cell.font = self.style_config['font_12_white']
            cell.fill = self.style_config['header_fill']
            cell.alignment = self.style_config['center_alignment']
            cell.border = self.style_config['thin_border']
        
        # 写入数据
        data_start_row = start_row + 1
        for row_idx, row_data in enumerate(df.values, data_start_row):
            # 第一列为空备注
            ws.cell(row_idx, 1, "")
            
            # 写入数据，数值为0时显示为空
            for col_idx, value in enumerate(row_data, 2):
                display_value = "" if isinstance(value, (int, float)) and value == 0 else value
                cell = ws.cell(row_idx, col_idx, display_value)
                cell.font = self.style_config['font_12']
                cell.alignment = self.style_config['center_alignment']
                cell.border = self.style_config['thin_border']
                
                # 条纹填充
                cell.fill = self.style_config['stripe1_fill'] if row_idx % 2 == 1 else self.style_config['stripe2_fill']
        
        # 设置列宽
        column_widths = [8] + [15] * len(df.columns) + [12]
        for idx, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(idx)].width = width
        
        return ws
    
    def create_data_worksheet(self, wb: 'openpyxl.workbook.workbook.Workbook', df: pd.DataFrame) -> 'openpyxl.worksheet.worksheet.Worksheet':
        """
        创建原始数据工作表
        
        Args:
            wb: Excel工作簿
            df: 原始数据
            
        Returns:
            openpyxl.Worksheet: 创建的工作表
        """
        sheet_name = self.config.get('sheet_name_data', '原始数据')
        ws = wb.create_sheet(sheet_name, 1)
        
        # 添加标题
        title_cell = ws.cell(1, 1, "原始数据")
        title_cell.font = self.style_config['font_14_bold']
        title_cell.alignment = self.style_config['center_alignment']
        ws.merge_cells(f'A1:{get_column_letter(len(df.columns))}1')
        
        # 写入表头
        for col_idx, col_name in enumerate(df.columns, 1):
            cell = ws.cell(2, col_idx, col_name)
            cell.font = self.style_config['font_12_white']
            cell.fill = self.style_config['header_fill']
            cell.alignment = self.style_config['center_alignment']
            cell.border = self.style_config['thin_border']
        
        # 写入数据
        for r_idx, row in enumerate(df.values, 3):
            for c_idx, value in enumerate(row, 1):
                cell = ws.cell(r_idx, c_idx, value)
                cell.font = self.style_config['font_12']
                cell.alignment = self.style_config['center_alignment']
                cell.border = self.style_config['thin_border']
        
        # 设置列宽
        for idx in range(1, len(df.columns) + 1):
            ws.column_dimensions[get_column_letter(idx)].width = 15
        
        # 添加自动筛选
        if len(df) > 0:
            ws.auto_filter.ref = f"A2:{get_column_letter(len(df.columns))}{len(df) + 2}"
        
        return ws
    
    def open_file_with_default_program(self, file_path: str) -> bool:
        """
        使用系统默认程序打开文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 是否成功打开
        """
        try:
            abs_path = os.path.abspath(file_path)
            
            if not os.path.exists(abs_path):
                self.logger.error(f"文件不存在: {abs_path}")
                return False
            
            system = platform.system()
            
            if system == 'Windows':
                os.startfile(abs_path)
            elif system == 'Darwin':  # macOS
                subprocess.run(['open', abs_path], check=True)
            elif system == 'Linux':
                subprocess.run(['xdg-open', abs_path], check=True)
            else:
                self.logger.warning(f"不支持的操作系统: {system}")
                return False
            
            self.logger.info(f"已使用默认程序打开文件: {abs_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"打开文件失败: {str(e)}")
            return False
    
    def generate_static_pivot_table(self, input_file: str, output_file: Optional[str] = None) -> Optional[str]:
        """
        生成静态数据透视表的主方法
        
        Args:
            input_file: 输入文件路径
            output_file: 输出文件路径（可选）
            
        Returns:
            Optional[str]: 输出文件路径，失败返回None
        """
        try:
            self.logger.info(f"开始处理文件: {input_file}")
            
            # 读取数据
            if not os.path.exists(input_file):
                self.logger.error(f"输入文件不存在: {input_file}")
                return None
            
            df = pd.read_excel(input_file)
            self.logger.info(f"成功读取数据: {len(df)} 行")
            
            # 验证数据
            is_valid, error_msg = self.validate_input_data(df)
            if not is_valid:
                self.logger.error(f"数据验证失败: {error_msg}")
                return None
            
            # 生成输出路径
            if output_file is None:
                output_file = self.generate_output_path(input_file)
            
            # 创建Excel工作簿
            wb = openpyxl.Workbook()
            wb.remove(wb.active)  # 删除默认工作表
            
            # 创建透视表
            pivot_df = self.create_pivot_table(df)
            self.create_pivot_worksheet(wb, pivot_df)
            
            # 创建原始数据表
            self.create_data_worksheet(wb, df)
            
            # 保存文件
            wb.save(output_file)
            self.logger.info(f"透视表生成成功: {output_file}")
            
            # 自动打开文件
            if self.config.get('auto_open', True):
                self.open_file_with_default_program(output_file)
            
            return output_file
            
        except Exception as e:
            self.logger.error(f"生成透视表时发生错误: {str(e)}")
            return None
    
    def batch_process(self, input_folder: str, file_pattern: str = "*.xlsx") -> Dict[str, str]:
        """
        批量处理文件夹中的Excel文件
        
        Args:
            input_folder: 输入文件夹路径
            file_pattern: 文件匹配模式
            
        Returns:
            Dict[str, str]: {输入文件: 输出文件} 映射字典
        """
        import glob
        
        if not os.path.exists(input_folder):
            self.logger.error(f"输入文件夹不存在: {input_folder}")
            return {}
        
        # 查找匹配的文件
        search_pattern = os.path.join(input_folder, file_pattern)
        files = glob.glob(search_pattern)
        
        if not files:
            self.logger.warning(f"在文件夹 {input_folder} 中未找到匹配的文件")
            return {}
        
        results = {}
        success_count = 0
        
        self.logger.info(f"开始批量处理 {len(files)} 个文件")
        
        for file_path in files:
            try:
                output_path = self.generate_static_pivot_table(file_path)
                if output_path:
                    results[file_path] = output_path
                    success_count += 1
                    self.logger.info(f"成功处理: {os.path.basename(file_path)}")
                else:
                    self.logger.warning(f"处理失败: {os.path.basename(file_path)}")
                    
            except Exception as e:
                self.logger.error(f"处理文件 {file_path} 时出错: {str(e)}")
        
        self.logger.info(f"批量处理完成: {success_count}/{len(files)} 成功")
        return results

# 导出主类
__all__ = ['StaticPivotModule']