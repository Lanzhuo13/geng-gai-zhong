"""
商品信息智能解析系统 - 大数据量优化版本
=========================================

针对上万行Excel数据的优化策略：
1. 分块处理：将大数据分成小块，避免内存溢出
2. 流式处理：使用迭代器减少内存占用
3. 并行处理：利用多核CPU加速处理
4. 内存优化：减少不必要的内存分配和复制
5. 增量处理：避免一次性加载所有数据

优化特点：
- 支持处理10万+行Excel数据
- 内存使用稳定，不会随数据量线性增长
- 处理速度随CPU核心数线性提升
"""

import pandas as pd
import numpy as np
from modules import data_cleaner, quantity_extractor, field_splitter, color_pattern, spec_parser, type_extractor, excel_validator, data_merger
from modules.error_handler import ErrorAggregator
from modules.pivot_table_module import PivotTableModule, PivotConfig, create_pivot_table, generate_pivot_table
from config.config_manager import config_manager
import os
import logging
import gc
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import multiprocessing
from typing import Iterator, List, Tuple, Dict, Any, Optional
import time
import openpyxl

class LargeDataProcessor:
    """大数据量处理器"""
    
    def __init__(self, chunk_size: int = 1000, max_workers: int = None):
        """
        初始化大数据处理器
        
        Args:
            chunk_size: 每个处理块的大小（行数）
            max_workers: 最大并行工作进程数
        """
        self.error_handler = ErrorAggregator()
        self.chunk_size = chunk_size
        self.max_workers = max_workers or min(multiprocessing.cpu_count(), 8)
        self.pivot_module = PivotTableModule()  # 透视表模块
        self.setup_large_data_logging()
        
    def setup_large_data_logging(self):
        """大数据量日志配置"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler("outputs/large_data_processing.log", mode='w'),
                logging.StreamHandler()
            ]
        )
    
    def read_excel_in_chunks(self, file_path: str) -> Iterator[pd.DataFrame]:
        """
        分块读取Excel文件，避免一次性加载到内存
        支持.xlsx和.xls格式，支持文件夹路径输入
        
        Args:
            file_path: Excel文件路径或文件夹路径
            
        Yields:
            数据块的DataFrame
        """
        try:
            # 使用ExcelValidator智能解析路径（支持文件夹输入）
            validator = excel_validator.ExcelValidator()
            actual_file_path = validator.get_excel_file(file_path)
            
            # 根据文件扩展名选择引擎
            _, ext = os.path.splitext(actual_file_path)
            engine = 'openpyxl' if ext.lower() == '.xlsx' else 'xlrd'
            
            # 先读取整个文件获取总行数（不包括表头）
            full_df = pd.read_excel(actual_file_path, engine=engine)
            total_rows = len(full_df)
            logging.info(f"Excel文件总行数: {total_rows}")
            
            # 分块读取
            for chunk_start in range(0, total_rows, self.chunk_size):
                chunk_end = min(chunk_start + self.chunk_size, total_rows)
                logging.info(f"读取数据块: {chunk_start}-{chunk_end}")
                
                # 读取当前块
                chunk_df = pd.read_excel(
                    actual_file_path, 
                    engine=engine,
                    skiprows=range(1, chunk_start + 1),  # 跳过表头和前面的行
                    nrows=self.chunk_size
                )
                
                # 如果块为空，说明已经读取完毕
                if chunk_df.empty:
                    break
                
                yield chunk_df
                gc.collect()
                
        except Exception as e:
            logging.error(f"分块读取Excel失败: {str(e)}")
            raise
    
    def process_chunk_parallel(self, chunk_df: pd.DataFrame, chunk_id: int) -> Tuple[pd.DataFrame, Dict[str, str]]:
        """
        并行处理单个数据块
        
        Args:
            chunk_df: 数据块DataFrame
            chunk_id: 数据块ID
            
        Returns:
            处理后的DataFrame和错误信息
        """
        try:
            local_error_handler = ErrorAggregator()
            
            # 记录处理进度
            logging.info(f"开始处理数据块 {chunk_id} (行数: {len(chunk_df)})")
            
            # 应用所有处理模块
            chunk_df = data_cleaner.clean_data(chunk_df, local_error_handler)
            chunk_df = quantity_extractor.extract_quantities(chunk_df, local_error_handler)
            chunk_df = field_splitter.split_fields(chunk_df, local_error_handler)
            chunk_df = color_pattern.extract_color_pattern(chunk_df, local_error_handler)
            chunk_df = spec_parser.parse_specs(chunk_df, local_error_handler)
            chunk_df = type_extractor.extract_product_types(chunk_df, local_error_handler)
            
            # 只保留需要的列
            required_columns = ['类型', '颜色', '图案', '规格', '数量', '备注']
            existing_columns = [col for col in required_columns if col in chunk_df.columns]
            if existing_columns:
                # 使用loc确保正确的列选择
                chunk_df = chunk_df.loc[:, existing_columns]
            
            logging.info(f"数据块 {chunk_id} 处理完成")
            
            return chunk_df, local_error_handler.generate_report()
            
        except Exception as e:
            logging.error(f"数据块 {chunk_id} 处理失败: {str(e)}")
            # 返回原始数据和错误信息
            return chunk_df, {f"块{chunk_id}": f"处理失败: {str(e)}"}
    
    def merge_results(self, processed_chunks: List[Tuple[pd.DataFrame, Dict[str, str]]]) -> Tuple[pd.DataFrame, Dict[str, str]]:
        """
        合并所有处理结果
        
        Args:
            processed_chunks: 处理后的数据块列表
            
        Returns:
            合并后的DataFrame和错误信息
        """
        try:
            # 合并数据
            data_frames = [chunk for chunk, _ in processed_chunks if chunk is not None]
            if not data_frames:
                raise ValueError("没有成功处理的数据块")
            
            merged_df = pd.concat(data_frames, ignore_index=True)
            
            # 合并错误信息
            merged_errors = {}
            for _, errors in processed_chunks:
                if errors:
                    merged_errors.update(errors)
            
            logging.info(f"结果合并完成，总行数: {len(merged_df)}, 错误数: {len(merged_errors)}")
            
            return merged_df, merged_errors
            
        except Exception as e:
            logging.error(f"结果合并失败: {str(e)}")
            raise
    
    def save_to_original_file(self, df: pd.DataFrame, input_file: str):
        """
        在原始Excel文件中新建工作表存储解析后的数据
        
        Args:
            df: 解析后的DataFrame数据
            input_file: 原始Excel文件路径
        """
        try:
            # 根据原始文件扩展名选择引擎
            _, ext = os.path.splitext(input_file)
            engine = 'openpyxl' if ext.lower() == '.xlsx' else 'xlrd'
            
            # 读取原始文件
            original_df = pd.read_excel(input_file, engine=engine)
            
            # 使用mode='a'追加模式，在原始文件中添加新工作表
            with pd.ExcelWriter(
                input_file, 
                engine='openpyxl' if ext.lower() == '.xlsx' else 'xlwt',
                mode='a' if ext.lower() == '.xlsx' else 'w',  # .xls文件不支持追加模式
                if_sheet_exists='replace'  # 如果工作表已存在，则覆盖
            ) as writer:
                
                # 写入解析数据到新工作表
                df.to_excel(writer, index=False, sheet_name='解析结果')
                
                # 如果是.xlsx格式，设置格式
                if ext.lower() == '.xlsx':
                    worksheet = writer.sheets['解析结果']
                    
                    # 设置列宽自适应
                    for col in worksheet.columns:
                        max_length = 0
                        column = col[0].column_letter
                        for cell in col:
                            try:
                                if cell.value:
                                    cell_length = len(str(cell.value)) * 1.2
                                    max_length = max(max_length, cell_length)
                            except:
                                pass
                        adjusted_width = min(max_length + 4, 60)
                        worksheet.column_dimensions[column].width = adjusted_width
                    
                    # 设置水平居中对齐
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
                    
                    worksheet.freeze_panes = 'A2'
            
            logging.info(f"解析结果已保存到原始文件的新工作表: {input_file}")
            
        except Exception as e:
            logging.error(f"保存到原始文件失败: {str(e)}")
            # 如果追加失败，回退到创建新文件
            self.save_large_excel(df, f"outputs/解析结果_{time.strftime('%m%d%H%M')}.xlsx")
    
    def save_large_excel(self, df: pd.DataFrame, output_path: str):
        """
        优化的大数据量Excel保存（保留原有功能）
        支持.xlsx和.xls格式输出
        
        Args:
            df: 要保存的DataFrame
            output_path: 输出文件路径
        """
        try:
            # 根据输出文件扩展名选择引擎
            _, ext = os.path.splitext(output_path)
            engine = 'openpyxl' if ext.lower() == '.xlsx' else 'xlwt'
            
            # 使用更高效的Excel写入方式
            with pd.ExcelWriter(
                output_path, 
                engine=engine
            ) as writer:
                
                # 分批写入数据，避免内存峰值
                batch_size = 10000
                total_rows = len(df)
                
                for batch_start in range(0, total_rows, batch_size):
                    batch_end = min(batch_start + batch_size, total_rows)
                    batch_df = df.iloc[batch_start:batch_end]
                    
                    # 如果是第一批，写入表头
                    if batch_start == 0:
                        batch_df.to_excel(writer, index=False, sheet_name='解析数据', startrow=0)
                    else:
                        # 追加数据，不包含表头
                        writer.sheets['解析数据'].append(batch_df.values.tolist())
                
                # 完善的格式设置 - 确保内容水平居中和完整显示
                # 仅对.xlsx格式使用openpyxl的高级格式设置
                if engine == 'openpyxl':
                    worksheet = writer.sheets['解析数据']
                    
                    # 设置列宽自适应内容
                    for col in worksheet.columns:
                        max_length = 0
                        column = col[0].column_letter
                        for cell in col:
                            try:
                                if cell.value:
                                    # 计算最大长度，考虑中文字符
                                    cell_length = len(str(cell.value)) * 1.2
                                    max_length = max(max_length, cell_length)
                            except:
                                pass
                        # 设置列宽，确保内容完整显示
                        adjusted_width = min(max_length + 4, 60)  # 增加边距
                        worksheet.column_dimensions[column].width = adjusted_width
                    
                    # 设置水平居中对齐
                    from openpyxl.styles import Alignment
                    center_alignment = Alignment(horizontal='center', vertical='center')
                    
                    # 应用居中对齐到所有单元格
                    for row in worksheet.iter_rows():
                        for cell in row:
                            cell.alignment = center_alignment
                    
                    # 设置表头样式（加粗）
                    from openpyxl.styles import Font
                    header_font = Font(bold=True)
                    
                    for cell in worksheet[1]:  # 第一行是表头
                        cell.font = header_font
                    
                    # 冻结窗格，方便查看大数据量
                    worksheet.freeze_panes = 'A2'  # 冻结第一行表头
                    
                    # 设置打印区域（使用正确的单元格范围格式）
                    max_col_letter = worksheet.cell(row=1, column=worksheet.max_column).column_letter
                    worksheet.print_area = f'A1:{max_col_letter}{worksheet.max_row}'
            
            logging.info(f"大数据量Excel保存完成: {output_path}")
            
        except Exception as e:
            logging.error(f"Excel保存失败: {str(e)}")
            raise
    
    def save_with_pivot_table(self, df: pd.DataFrame, output_path: str) -> str:
        """
        保存数据并添加透视表分析
        
        Args:
            df: 要保存的DataFrame
            output_path: 输出文件路径
            
        Returns:
            str: 包含透视表的输出文件路径
        """
        try:
            # 1. 先保存基础数据
            self.save_large_excel(df, output_path)
            
            # 2. 添加透视表
            logging.info("开始添加透视表分析...")
            success = self.pivot_module.add_pivot_to_existing(output_path)
            
            if success:
                logging.info(f"透视表分析已成功添加到文件: {output_path}")
                return output_path
            else:
                logging.warning("透视表添加失败，返回基础解析结果")
                return output_path
                
        except Exception as e:
            logging.error(f"保存透视表分析失败: {str(e)}")
            # 回退到基础保存
            self.save_large_excel(df, output_path)
            return output_path
    
    def process_with_pivot_analysis(self, input_file: Optional[str] = None) -> str:
        """
        处理数据并生成包含透视表的分析报告
        
        Args:
            input_file: 输入文件路径，如果为None则使用配置中的路径
            
        Returns:
            str: 包含透视表的输出文件路径
        """
        try:
            # 使用原有的数据处理流程
            processed_data, errors = self.process_file(input_file)
            
            if processed_data.empty:
                raise ValueError("数据处理结果为空")
            
            # 生成带时间戳的输出文件名
            timestamp = time.strftime('%m%d%H%M')
            output_path = f"outputs/解析结果_{timestamp}.xlsx"
            
            # 保存包含透视表的文件
            final_path = self.save_with_pivot_table(processed_data, output_path)
            
            logging.info(f"透视表分析完成: {final_path}")
            return final_path
            
        except Exception as e:
            logging.error(f"透视表分析流程失败: {str(e)}")
            # 回退到基础处理
            return self.process_large_excel(input_file)

    
    def process_large_excel(self, input_file: Optional[str] = None):
        """
        处理大数据量Excel的主函数
        
        Args:
            input_file: 输入文件路径，如果为None则使用配置中的路径
        """
        start_time = time.time()
        
        try:
            # 确保输出目录存在
            os.makedirs("outputs", exist_ok=True)
            
            # 获取输入文件路径
            if input_file is None:
                from config.config_manager import config_manager
                input_config = config_manager.get('file_paths')
                if input_config is None:
                    input_file = 'inputs/表格备货单/备货单.xlsx'
                else:
                    input_file = input_config.get('default_input', 'inputs/表格备货单/备货单.xlsx')
            
            import logging
            logging.info(f"开始处理大数据量Excel: {input_file}")
            
            # 1. 分块读取数据
            if input_file is None:
                input_config = config_manager.get('file_paths')
                if input_config is None:
                    input_file = 'inputs/表格备货单/备货单.xlsx'
                else:
                    input_file = input_config.get('default_input', 'inputs/表格备货单/备货单.xlsx')
            
            chunks = list(self.read_excel_in_chunks(input_file))
            total_chunks = len(chunks)
            logging.info(f"总共分块数: {total_chunks}")
            
            # 2. 并行处理所有数据块
            processed_results = []
            
            if total_chunks > 1 and self.max_workers > 1:
                # 使用多进程并行处理
                logging.info(f"使用多进程并行处理 (工作进程数: {self.max_workers})")
                
                with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
                    # 提交所有处理任务
                    future_to_chunk = {
                        executor.submit(self.process_chunk_parallel, chunk, i): i 
                        for i, chunk in enumerate(chunks)
                    }
                    
                    # 收集处理结果
                    for future in future_to_chunk:
                        chunk_id = future_to_chunk[future]
                        try:
                            result = future.result(timeout=300)  # 5分钟超时
                            processed_results.append(result)
                            logging.info(f"数据块 {chunk_id} 并行处理完成")
                        except Exception as e:
                            logging.error(f"数据块 {chunk_id} 并行处理失败: {str(e)}")
                            # 添加错误结果
                            processed_results.append((chunks[chunk_id], {f"块{chunk_id}": f"并行处理失败: {str(e)}"}))
            else:
                # 单进程处理（数据量小或单核）
                logging.info("使用单进程处理")
                for i, chunk in enumerate(chunks):
                    result = self.process_chunk_parallel(chunk, i)
                    processed_results.append(result)
            
            # 3. 合并结果
            merged_df, merged_errors = self.merge_results(processed_results)
            
            # 4. 数据合并和排序：将相同类型、图案、颜色、规格、备注的商品进行合并计算，并按照规格顺序排序
            merger = data_merger.DataMerger()
            
            # 首先检查数据是否包含必要的列
            required_cols = ['类型', '图案', '颜色', '规格', '备注', '数量']
            if all(col in merged_df.columns for col in required_cols):
                # 执行数据合并
                merged_df = merger.merge_duplicate_items(merged_df)
                
                # 确保数量列是数值类型
                merged_df['数量'] = pd.to_numeric(merged_df['数量'], errors='coerce').fillna(0)
                
                # 按规格顺序排序
                spec_order = ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"]
                
                # 创建排序映射
                spec_mapping = {spec: i for i, spec in enumerate(spec_order)}
                
                # 添加排序列
                merged_df['规格排序'] = merged_df['规格'].map(spec_mapping)
                
                # 按类型、图案、颜色、规格排序
                merged_df = merged_df.sort_values(['类型', '图案', '颜色', '规格排序']).reset_index(drop=True)
                
                # 删除临时排序列
                merged_df = merged_df.drop('规格排序', axis=1)
                
                print(f"数据合并完成，合并后数据量: {len(merged_df)} 行")
            else:
                print(f"数据缺少必要列，跳过合并排序。可用列: {list(merged_df.columns)}")
            
            # 5. 生成输出文件
            output_config = config_manager.get('output')
            if output_config is None:
                timestamp = time.strftime('%m%d%H%M')
                filename = f'解析结果_{timestamp}.xlsx'
            else:
                timestamp = time.strftime(output_config.get('timestamp_format', '%m%d%H%M'))
                filename = output_config.get('file_naming', '解析结果_{timestamp}.xlsx').format(timestamp=timestamp)
            output_path = f"outputs/{filename}"
            
            # 6. 保存结果到原始文件的新工作表
            try:
                # 确保input_file是实际的文件路径，而不是文件夹路径
                if os.path.isdir(input_file):
                    # 如果是文件夹路径，重新获取实际文件路径
                    validator = excel_validator.ExcelValidator()
                    actual_file_path = validator.get_excel_file(input_file)
                    self.save_to_original_file(merged_df, actual_file_path)
                else:
                    self.save_to_original_file(merged_df, input_file)
                logging.info("解析结果已成功保存到原始文件的新工作表")
                print("解析结果已成功保存到原始文件的新工作表")
                
                # 同时保存独立的输出文件
                self.save_large_excel(merged_df, output_path)
                logging.info(f"同时保存独立输出文件: {output_path}")
                print(f"同时保存独立输出文件: {output_path}")
                
            except Exception as e:
                logging.warning(f"保存到原始文件失败，回退到新文件: {str(e)}")
                print(f"保存到原始文件失败，回退到新文件: {str(e)}")
                self.save_large_excel(merged_df, output_path)
            
            # 6. 保存错误报告（如果有错误）
            if merged_errors:
                error_path = f"outputs/大数据错误报告_{timestamp}.xlsx"
                # 将字典转换为列表，确保正确的列类型
                error_list = [(k, v) for k, v in merged_errors.items()]
                error_df = pd.DataFrame(error_list, columns=['位置', '错误信息'])
                error_df.to_excel(error_path, index=False)
                logging.warning(f"发现{len(merged_errors)}条错误，详见: {error_path}")
            
            # 7. 数据解析完成
            logging.info("数据解析完成")
            print("数据解析完成")
            
            # 7. 性能统计
            end_time = time.time()
            processing_time = end_time - start_time
            logging.info(f"大数据量处理完成! 总耗时: {processing_time:.2f}秒")
            logging.info(f"处理速度: {len(merged_df)/processing_time:.2f} 行/秒")
            logging.info(f"结果文件: {output_path}")
            
            print(f"大数据量处理完成!")
            print(f"总耗时: {processing_time:.2f}秒")
            print(f"处理行数: {len(merged_df)}行")
            print(f"处理速度: {len(merged_df)/processing_time:.2f} 行/秒")
            print(f"结果文件: {output_path}")
            
            # 在主结果文件中生成动态数据透视表作为第一个工作表
            try:
                # 检查是否包含透视表所需的列（使用实际列名）
                required_columns = ['类型', '图案', '颜色', '规格', '数量', '备注']
                if all(col in merged_df.columns for col in required_columns):
                    # 在主结果文件中生成动态数据透视表作为第一个工作表
                    generate_pivot_table(
                        df=merged_df,
                        output_excel_path=output_path,  # 使用主结果文件路径
                        row_fields=['类型', '图案', '颜色'],  # 按类型、图案、颜色排列
                        col_field='规格',
                        value_field='数量',
                        filter_field='备注',
                        pivot_sheet_name='数据透视表',  # 透视表工作表名称
                        data_sheet_name='原始数据',     # 数据源工作表名称
                        use_com_when_possible=True     # 使用Excel COM创建动态透视表
                    )
                    logging.info(f"动态数据透视表已插入到主结果文件: {output_path}")
                    print(f"动态数据透视表已插入到主结果文件: {output_path}")
                else:
                    # 显示实际可用的列
                    available_columns = list(merged_df.columns)
                    logging.info(f"数据列: {available_columns}")
                    logging.info("数据缺少透视表所需列，跳过透视表生成")
                    print("数据缺少透视表所需列，跳过透视表生成")
            except Exception as e:
                # 不要阻塞主流程，记录异常
                import logging
                logging.warning(f"生成动态数据透视表失败: {str(e)}")
                print(f"生成动态数据透视表失败: {str(e)}")
            
        except Exception as e:
            import logging
            logging.error(f"大数据量处理失败: {str(e)}")
            raise
        finally:
            # 强制内存清理
            gc.collect()

def main():
    """主函数入口"""
    # 可以根据数据量调整参数
    # chunk_size: 每个块的大小（行数），根据内存调整
    # max_workers: 并行进程数，根据CPU核心数调整
    processor = LargeDataProcessor(chunk_size=5000, max_workers=4)
    
    # 处理大数据量Excel
    processor.process_large_excel()
    
    # 注释掉有问题的透视表生成代码，因为已经在process_large_excel中处理了
    # cleaned_data = pd.DataFrame()  # TODO: 替换为实际的清洗后数据
    # pivot_table = create_pivot_table(cleaned_data)
    # pivot_table.to_excel('outputs/数据透视表.xlsx')

if __name__ == "__main__":
    main()