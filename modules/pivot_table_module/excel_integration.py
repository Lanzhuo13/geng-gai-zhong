"""
Excel集成模块
负责文件操作和集成
"""

import openpyxl
import os
import time
import logging
import shutil
from typing import Optional

from .pivot_config import PivotConfig
from .pivot_generator import PivotTableGenerator

class ExcelPivotIntegrator:
    """Excel集成管理器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.generator = PivotTableGenerator()
    
    def create_pivot_analysis(self, input_file: str, output_file: str = None, 
                            config: PivotConfig = None) -> str:
        """
        创建完整的透视表分析
        
        Args:
            input_file: 输入文件路径
            output_file: 输出文件路径（可选）
            config: 透视表配置（可选）
            
        Returns:
            str: 输出文件路径
        """
        try:
            if config is None:
                config = PivotConfig()
            
            # 验证输入文件
            if not os.path.exists(input_file):
                raise FileNotFoundError(f"输入文件不存在: {input_file}")
            
            # 生成输出文件名
            if output_file is None:
                timestamp = time.strftime('%m%d%H%M')
                output_file = f"outputs/解析结果_{timestamp}.xlsx"
            
            # 确保输出目录存在
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            
            # 加载或创建Excel文件
            if os.path.exists(input_file):
                workbook = openpyxl.load_workbook(input_file)
                self.logger.info(f"已加载输入文件: {input_file}")
            else:
                workbook = openpyxl.Workbook()
                # 添加示例数据工作表
                data_sheet = workbook.active
                data_sheet.title = "解析数据"
                self.logger.info("创建新的Excel工作簿")
            
            # 确保有数据源工作表
            if "解析数据" not in workbook.sheetnames:
                raise ValueError("缺少数据源工作表'解析数据'")
            
            # 验证数据源工作表
            data_sheet = workbook["解析数据"]
            if not self.generator.validate_data_sheet(data_sheet):
                self.logger.warning("数据源工作表验证失败，但将继续创建透视表")
            
            # 创建透视表
            pivot_table = self.generator.create_pivot_table(workbook, "解析数据", config)
            
            if pivot_table is None:
                raise RuntimeError("透视表创建失败")
            
            # 保存文件
            workbook.save(output_file)
            self.logger.info(f"透视表分析已保存: {output_file}")
            
            return output_file
            
        except Exception as e:
            self.logger.error(f"创建透视表分析失败: {str(e)}")
            raise
    
    def add_pivot_table(self, file_path: str, config: PivotConfig = None) -> bool:
        """
        在现有文件中添加透视表
        
        Args:
            file_path: 现有Excel文件路径
            config: 透视表配置（可选）
            
        Returns:
            bool: 操作是否成功
        """
        try:
            if config is None:
                config = PivotConfig()
            
            # 验证文件存在性
            if not os.path.exists(file_path):
                self.logger.error(f"文件不存在: {file_path}")
                return False
            
            # 创建备份
            backup_path = self._create_backup(file_path)
            
            try:
                # 加载工作簿
                workbook = openpyxl.load_workbook(file_path)
                
                # 验证数据源工作表 - 查找包含数据的工作表
                data_sheet_name = None
                for sheet_name in workbook.sheetnames:
                    if sheet_name not in ["商品分析透视表", "Sheet"]:  # 排除透视表和默认工作表
                        data_sheet = workbook[sheet_name]
                        if data_sheet.max_row > 1:  # 有数据行
                            data_sheet_name = sheet_name
                            break
                
                if not data_sheet_name:
                    self.logger.error("找不到包含数据的工作表")
                    return False
                
                data_sheet = workbook["解析数据"]
                if not self.generator.validate_data_sheet(data_sheet):
                    self.logger.warning("数据源工作表验证失败，但将继续创建透视表")
                
                # 删除已存在的透视表工作表（如果存在）
                pivot_sheet_name = "商品分析透视表"
                if pivot_sheet_name in workbook.sheetnames:
                    workbook.remove(workbook[pivot_sheet_name])
                    self.logger.info("已删除现有的透视表工作表")
                
                # 创建透视表
                pivot_table = self.generator.create_pivot_table(workbook, "解析数据", config)
                
                if pivot_table is None:
                    raise RuntimeError("透视表创建失败")
                
                # 保存文件（覆盖原文件）
                workbook.save(file_path)
                
                # 清理备份
                self._cleanup_backup(backup_path)
                
                self.logger.info(f"透视表已成功添加到文件: {file_path}")
                return True
                
            except Exception as e:
                # 恢复备份
                self._restore_backup(backup_path, file_path)
                self.logger.error(f"添加透视表失败: {str(e)}")
                return False
                
        except Exception as e:
            self.logger.error(f"添加透视表流程失败: {str(e)}")
            return False
    
    def _create_backup(self, file_path: str) -> str:
        """创建文件备份"""
        try:
            backup_path = file_path.replace('.xlsx', '_backup.xlsx')
            shutil.copy2(file_path, backup_path)
            self.logger.debug(f"创建备份文件: {backup_path}")
            return backup_path
        except Exception as e:
            self.logger.error(f"创建备份失败: {str(e)}")
            raise
    
    def _restore_backup(self, backup_path: str, original_path: str):
        """恢复备份文件"""
        try:
            if os.path.exists(backup_path):
                shutil.copy2(backup_path, original_path)
                self.logger.info(f"已从备份恢复文件: {backup_path}")
            else:
                self.logger.warning("备份文件不存在，无法恢复")
        except Exception as e:
            self.logger.error(f"恢复备份失败: {str(e)}")
    
    def _cleanup_backup(self, backup_path: str):
        """清理备份文件"""
        try:
            if os.path.exists(backup_path):
                os.remove(backup_path)
                self.logger.debug(f"已清理备份文件: {backup_path}")
        except Exception as e:
            self.logger.warning(f"清理备份文件失败: {str(e)}")
    
    def validate_excel_file(self, file_path: str) -> bool:
        """验证Excel文件是否有效"""
        try:
            if not os.path.exists(file_path):
                return False
            
            # 尝试加载文件
            workbook = openpyxl.load_workbook(file_path)
            
            # 检查是否有数据源工作表
            if "解析数据" not in workbook.sheetnames:
                self.logger.warning(f"文件缺少'解析数据'工作表: {file_path}")
                return False
            
            # 验证数据源工作表
            data_sheet = workbook["解析数据"]
            if data_sheet.max_row <= 1:  # 只有标题行或空表
                self.logger.warning(f"数据源工作表为空: {file_path}")
                return False
            
            workbook.close()
            return True
            
        except Exception as e:
            self.logger.error(f"验证Excel文件失败: {str(e)}")
            return False
    
    def get_file_info(self, file_path: str) -> dict:
        """获取Excel文件信息"""
        try:
            if not os.path.exists(file_path):
                return {"error": "文件不存在"}
            
            workbook = openpyxl.load_workbook(file_path)
            
            info = {
                "file_path": file_path,
                "file_size": os.path.getsize(file_path),
                "sheet_count": len(workbook.sheetnames),
                "sheet_names": workbook.sheetnames,
                "has_pivot_table": "商品分析透视表" in workbook.sheetnames
            }
            
            # 获取数据源工作表信息
            if "解析数据" in workbook.sheetnames:
                data_sheet = workbook["解析数据"]
                info["data_sheet_info"] = {
                    "row_count": data_sheet.max_row,
                    "column_count": data_sheet.max_column,
                    "headers": [cell.value for cell in data_sheet[1] if cell.value]
                }
            
            workbook.close()
            return info
            
        except Exception as e:
            return {"error": str(e)}
    
    def batch_add_pivot_tables(self, file_paths: list, config: PivotConfig = None) -> dict:
        """
        批量添加透视表
        
        Args:
            file_paths: 文件路径列表
            config: 透视表配置（可选）
            
        Returns:
            dict: 处理结果统计
        """
        if config is None:
            config = PivotConfig()
        
        results = {
            "total_files": len(file_paths),
            "success_count": 0,
            "failed_count": 0,
            "success_files": [],
            "failed_files": []
        }
        
        for file_path in file_paths:
            try:
                if self.add_pivot_table(file_path, config):
                    results["success_count"] += 1
                    results["success_files"].append(file_path)
                else:
                    results["failed_count"] += 1
                    results["failed_files"].append(file_path)
            except Exception as e:
                results["failed_count"] += 1
                results["failed_files"].append(file_path)
                self.logger.error(f"处理文件失败 {file_path}: {str(e)}")
        
        self.logger.info(f"批量处理完成: 成功 {results['success_count']}/{results['total_files']}")
        return results