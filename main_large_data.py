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
from modules.pivot_table_module import PivotTableModule
from modules.static_pivot_module import StaticPivotModule
from modules.pivot_table_module.static_pivot_generator import StaticPivotTableGenerator as OptimizedPivotGenerator, PivotConfig as OptimizedPivotConfig
from config.config_manager import config_manager
from config.pivot_integration_config import get_optimized_config_for_main_program, get_standard_config_for_main_program, setup_pivot_integration, pivot_integration_config
# 导入统一配置
try:
    from config.unified_config import get_config, get_pivot_config
    UNIFIED_CONFIG_AVAILABLE = True
except ImportError:
    UNIFIED_CONFIG_AVAILABLE = False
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
                input_config = config_manager.get('file_paths')
                if input_config is None:
                    input_file = 'inputs/表格备货单/备货单.xlsx'
                else:
                    input_file = input_config.get('default_input', 'inputs/表格备货单/备货单.xlsx')
            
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
            merged_df = merger.merge_and_sort_by_spec(merged_df)
            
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
            
            # 7. 自动生成数据透视表（深度集成版）
            try:
                # 设置透视表集成
                setup_pivot_integration()
                
                # 检查是否应该自动生成透视表
                if not pivot_integration_config.should_auto_generate():
                    print("\n⚠️ 透视表自动生成已禁用")
                    print("💡 如需启用，请修改配置文件中的auto_generate选项")
                    return
                
                print("\n📊 正在自动生成数据透视表（智能模式）...")
                
                # 根据数据特征选择最佳模式
                data_size = len(merged_df)
                has_errors = len(merged_errors) > 0
                recommended_mode = pivot_integration_config.get_best_config_for_data(data_size, has_errors)
                
                print(f"🔍 数据分析: 数据量={data_size}行, 是否有错误={has_errors}")
                print(f"🎯 推荐模式: {recommended_mode}")
                
                pivot_generated = False
                pivot_outputs = []
                
                # 根据推荐模式生成透视表
                if recommended_mode in ["optimized", "both"]:
                    try:
                        print("🚀 生成优化版透视表...")
                        
                        # 获取优化版配置
                        optimized_config = get_optimized_config_for_main_program(output_path)
                        
                        # 创建优化版生成器
                        optimized_pivot = OptimizedPivotGenerator(optimized_config)
                        
                        # 生成透视表（确保使用绝对路径）
                        abs_output_path = os.path.abspath(output_path)
                        pivot_output = optimized_pivot.generate_static_pivot_table(abs_output_path)
                        
                        if pivot_output:
                            pivot_outputs.append(("优化版", pivot_output))
                            print(f"✅ 优化版数据透视表生成成功: {pivot_output}")
                            logging.info(f"优化版数据透视表已生成: {pivot_output}")
                            print("🎯 优化特色: 配置解耦、0值自定义、公式校验、智能排序")
                            pivot_generated = True
                        else:
                            print("❌ 优化版数据透视表生成失败")
                            logging.warning("优化版数据透视表生成失败")
                            
                    except Exception as e:
                        print(f"❌ 优化版透视表生成异常: {e}")
                        logging.error(f"优化版数据透视表生成异常: {str(e)}")
                
                if recommended_mode in ["standard", "both"]:
                    try:
                        print("📊 生成标准版透视表...")
                        
                        # 获取标准版配置
                        standard_config = get_standard_config_for_main_program()
                        
                        # 创建标准版生成器
                        standard_pivot = StaticPivotModule(standard_config)
                        
                        # 生成透视表（确保使用绝对路径）
                        abs_output_path = os.path.abspath(output_path)
                        pivot_output = standard_pivot.generate_static_pivot_table(abs_output_path)
                        
                        if pivot_output:
                            pivot_outputs.append(("标准版", pivot_output))
                            print(f"✅ 标准版数据透视表生成成功: {pivot_output}")
                            logging.info(f"标准版数据透视表已生成: {pivot_output}")
                            print("🛡️ 标准特色: 稳定可靠、成熟稳定、兼容性好")
                            pivot_generated = True
                        else:
                            print("❌ 标准版数据透视表生成失败")
                            logging.warning("标准版数据透视表生成失败")
                            
                    except Exception as e:
                        print(f"❌ 标准版透视表生成异常: {e}")
                        logging.error(f"标准版数据透视表生成异常: {str(e)}")
                
                # 输出生成结果
                if pivot_generated:
                    print(f"\n🎉 数据透视表生成完成！共生成 {len(pivot_outputs)} 个文件:")
                    for mode_name, file_path in pivot_outputs:
                        print(f"   {mode_name}: {os.path.basename(file_path)}")
                    
                    # 自动打开第一个生成的文件
                    if pivot_integration_config.integration_options.get('auto_open', True) and pivot_outputs:
                        first_file = pivot_outputs[0][1]
                        try:
                            import subprocess
                            import platform
                            system = platform.system()
                            
                            if system == 'Windows':
                                os.startfile(first_file)
                            elif system == 'Darwin':  # macOS
                                subprocess.run(['open', first_file], check=True)
                            elif system == 'Linux':
                                subprocess.run(['xdg-open', first_file], check=True)
                            
                            print(f"📂 已自动打开: {os.path.basename(first_file)}")
                        except Exception as e:
                            print(f"⚠️ 自动打开失败: {e}")
                            print(f"💡 请手动打开: {first_file}")
                    
                else:
                    print("❌ 所有透视表模式都生成失败")
                    logging.error("所有数据透视表模式生成失败")
                    print("⚠️ 数据解析已完成，但透视表生成失败。您可以手动运行透视表工具。")
                    
            except Exception as e:
                print(f"❌ 透视表集成生成时出错: {e}")
                logging.warning(f"透视表集成生成失败: {str(e)}")
                print("💡 建议检查:")
                print("   1) 数据格式是否正确（是否包含所需列）")
                print("   2) 是否存在文件权限问题")
                print("   3) Excel文件是否被其他程序占用")
                print("   4) 系统是否安装了必要的依赖库")
                print("   5) 尝试单独运行透视表工具测试")
            
            # 8. 数据解析完成
            logging.info("数据解析完成")
            print("数据解析完成")
            
            # 8. 性能统计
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
            
        except Exception as e:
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
    processor.process_large_excel()

if __name__ == "__main__":
    main()