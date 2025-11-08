"""
商品信息智能解析系统 - 修复版本
=========================================

修复了导致无法输出文件的关键错误
"""

import pandas as pd
import numpy as np
from modules import data_cleaner, quantity_extractor, field_splitter, color_pattern, spec_parser, type_extractor, excel_validator, data_merger
from modules.error_handler import ErrorAggregator
from config.config_manager import config_manager
import os
import logging
import gc
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
from typing import Iterator, List, Tuple, Dict, Any, Optional
import time
import openpyxl

class FixedDataProcessor:
    """修复版大数据处理器"""
    
    def __init__(self, chunk_size: int = 1000, max_workers: int = None):
        """
        初始化大数据处理器
        
        Args:
            chunk_size: 每个处理块的大小（行数）
            max_workers: 最大并行工作进程数
        """
        self.error_handler = ErrorAggregator()
        self.chunk_size = chunk_size
        self.max_workers = max_workers or min(multiprocessing.cpu_count(), 4)
        self.setup_logging()
        
    def setup_logging(self):
        """日志配置"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler("outputs/processing.log", mode='w'),
                logging.StreamHandler()
            ]
        )
    
    def read_excel_safely(self, file_path: str) -> pd.DataFrame:
        """安全读取Excel文件"""
        try:
            # 使用ExcelValidator智能解析路径
            validator = excel_validator.ExcelValidator()
            actual_file_path = validator.get_excel_file(file_path)
            
            # 根据文件扩展名选择引擎
            _, ext = os.path.splitext(actual_file_path)
            engine = 'openpyxl' if ext.lower() == '.xlsx' else 'xlrd'
            
            # 直接读取整个文件（简化版本）
            df = pd.read_excel(actual_file_path, engine=engine)
            logging.info(f"成功读取Excel文件: {actual_file_path}, 行数: {len(df)}")
            return df
            
        except Exception as e:
            logging.error(f"读取Excel文件失败: {str(e)}")
            raise
    
    def process_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """处理数据"""
        try:
            local_error_handler = ErrorAggregator()
            
            # 应用所有处理模块
            df = data_cleaner.clean_data(df, local_error_handler)
            df = quantity_extractor.extract_quantities(df, local_error_handler)
            df = field_splitter.split_fields(df, local_error_handler)
            df = color_pattern.extract_color_pattern(df, local_error_handler)
            df = spec_parser.parse_specs(df, local_error_handler)
            df = type_extractor.extract_product_types(df, local_error_handler)
            
            # 只保留需要的列
            required_columns = ['类型', '颜色', '图案', '规格', '数量', '备注']
            existing_columns = [col for col in required_columns if col in df.columns]
            if existing_columns:
                df = df.loc[:, existing_columns]
            
            logging.info(f"数据处理完成，保留列: {existing_columns}")
            return df
            
        except Exception as e:
            logging.error(f"数据处理失败: {str(e)}")
            raise
    
    def save_to_excel(self, df: pd.DataFrame, output_path: str):
        """保存到Excel文件"""
        try:
            # 确保输出目录存在
            os.makedirs("outputs", exist_ok=True)
            
            # 使用更简单的保存方式
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='解析结果')
                
                # 设置基本格式
                worksheet = writer.sheets['解析结果']
                
                # 设置列宽
                for col in worksheet.columns:
                    max_length = 0
                    column = col[0].column_letter
                    for cell in col:
                        try:
                            if cell.value:
                                cell_length = len(str(cell.value))
                                max_length = max(max_length, cell_length)
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 30)
                    worksheet.column_dimensions[column].width = adjusted_width
                
                # 设置居中对齐
                from openpyxl.styles import Alignment
                center_alignment = Alignment(horizontal='center', vertical='center')
                for row in worksheet.iter_rows():
                    for cell in row:
                        cell.alignment = center_alignment
                
                # 设置表头样式
                from openpyxl.styles import Font
                header_font = Font(bold=True)
                for cell in worksheet[1]:
                    cell.font = header_font
            
            logging.info(f"结果已保存到: {output_path}")
            
        except Exception as e:
            logging.error(f"保存Excel文件失败: {str(e)}")
            raise
    
    def process_file(self, input_file: str = None):
        """处理文件的主函数"""
        start_time = time.time()
        
        try:
            # 获取输入文件路径
            if input_file is None:
                input_config = config_manager.get('file_paths')
                if input_config is None:
                    input_file = 'inputs/测试数据.xlsx'  # 使用测试数据
                else:
                    input_file = input_config.get('default_input', 'inputs/测试数据.xlsx')
            
            logging.info(f"开始处理文件: {input_file}")
            
            # 1. 读取数据
            df = self.read_excel_safely(input_file)
            
            # 2. 处理数据
            processed_df = self.process_data(df)
            
            # 3. 生成输出文件名
            timestamp = time.strftime('%m%d%H%M')
            output_path = f"outputs/解析结果_{timestamp}.xlsx"
            
            # 4. 保存结果
            self.save_to_excel(processed_df, output_path)
            
            # 5. 性能统计
            end_time = time.time()
            processing_time = end_time - start_time
            
            logging.info(f"处理完成!")
            logging.info(f"总耗时: {processing_time:.2f}秒")
            logging.info(f"处理行数: {len(processed_df)}行")
            logging.info(f"处理速度: {len(processed_df)/processing_time:.2f} 行/秒")
            logging.info(f"结果文件: {output_path}")
            
            print(f"\n=== 处理完成 ===")
            print(f"总耗时: {processing_time:.2f}秒")
            print(f"处理行数: {len(processed_df)}行")
            print(f"结果文件: {output_path}")
            
            return True
            
        except Exception as e:
            logging.error(f"处理失败: {str(e)}")
            print(f"处理失败: {str(e)}")
            return False

def main():
    """主函数入口"""
    processor = FixedDataProcessor(chunk_size=5000, max_workers=2)
    
    # 处理文件
    success = processor.process_file()
    
    if success:
        print("\n✅ 处理成功！")
    else:
        print("\n❌ 处理失败！")

if __name__ == "__main__":
    main()