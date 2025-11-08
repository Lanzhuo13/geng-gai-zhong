import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.filters import AutoFilter
import os
from datetime import datetime

class StaticPivotTableGenerator:
    """
    静态数据透视表生成器 - 完整优化版
    """
    
    def __init__(self, style_config=None):
        self.style_config = style_config or self._get_default_style_config()
    
    def _get_default_style_config(self):
        """获取默认样式配置"""
        return {
            # 字体配置 - 所有文字加粗
            'font_12': Font(name='微软雅黑', size=12, bold=True),
            'font_12_bold': Font(name='微软雅黑', size=12, bold=True),
            'font_12_white': Font(name='微软雅黑', size=12, bold=True, color='FFFFFF'),
            'font_14_bold': Font(name='微软雅黑', size=14, bold=True),
            
            # 填充颜色 - 按照要求配置
            'header_fill': PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid'),  # 标题行
            'stripe1_fill': PatternFill(start_color='B8CCE4', end_color='B8CCE4', fill_type='solid'),  # 第一行条纹
            'stripe2_fill': PatternFill(start_color='DCE6F1', end_color='DCE6F1', fill_type='solid'),  # 第二行条纹
            'last_col_fill': PatternFill(start_color='B8CCE4', end_color='B8CCE4', fill_type='solid'),  # 最后一列条纹
            'data_fill': PatternFill(start_color='FFFFFF', end_color='FFFFFF', fill_type='solid'),
            'total_fill': PatternFill(start_color='FCE4D6', end_color='FCE4D6', fill_type='solid'),
            'formula_fill': PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid'),
            
            # 对齐方式
            'center_alignment': Alignment(horizontal='center', vertical='center', wrap_text=True),
            
            # 边框 - 修正语法错误
            'thin_border': Border(
                left=Side(style='thin', color='000000'),
                right=Side(style='thin', color='000000'),
                top=Side(style='thin', color='000000'),  # 修正：top -> top
                bottom=Side(style='thin', color='000000')
            )
        }
    
    def generate_static_pivot_table(self, file_path, output_path=None, insert_to_existing=False):
        """
        生成静态数据透视表 - 完整实现
        
        Args:
            file_path: 输入数据文件路径
            output_path: 输出文件路径
            insert_to_existing: 是否插入到现有文件中（作为第一个工作表）
        """
        try:
            # 读取数据
            df = pd.read_excel(file_path)
            print(f"成功读取数据: {len(df)} 行")
            
            # 验证数据列
            required_cols = ['类型', '图案', '颜色', '规格', '数量', '备注']
            missing_cols = [col for col in required_cols if col not in df.columns]
            if missing_cols:
                raise ValueError(f"缺少必要列: {missing_cols}")
            
            # 设置输出路径
            if output_path is None:
                base_name = os.path.splitext(file_path)[0]
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = f"{base_name}_静态透视表_{timestamp}.xlsx"
            
            # 创建或加载Excel工作簿
            if insert_to_existing and os.path.exists(output_path):
                # 加载现有文件
                wb = openpyxl.load_workbook(output_path)
                
                # 将数据透视表作为第一个工作表插入
                pivot_ws = self._create_enhanced_pivot_sheet(wb, df, "数据透视表", insert_position=0)
                
                # 保留原有的所有工作表
                print(f"数据透视表已插入到现有文件: {output_path}")
            else:
                # 创建新工作簿
                wb = openpyxl.Workbook()
                
                # 删除默认工作表
                if len(wb.sheetnames) > 0:
                    wb.remove(wb.active)
                
                # 1. 创建数据透视表工作表（带公式和筛选）
                pivot_ws = self._create_enhanced_pivot_sheet(wb, df, "数据透视表")
                
                # 2. 创建原始数据工作表
                data_ws = self._create_data_sheet_with_filters(wb, df, "原始数据")
                
                print(f"新文件已生成: {output_path}")
            
            # 保存文件
            wb.save(output_path)
            return output_path
            
        except Exception as e:
            print(f"生成静态透视表时出错: {e}")
            return None
    
    def _create_enhanced_pivot_sheet(self, wb, df, sheet_name, insert_position=None):
        """创建增强的数据透视表工作表（带公式和筛选）"""
        if insert_position is not None:
            ws = wb.create_sheet(sheet_name, insert_position)
        else:
            ws = wb.create_sheet(sheet_name, 0)
        
        # 添加标题
        title_cell = ws.cell(1, 1, "产品数据透视表")
        title_cell.font = self.style_config['font_14_bold']
        title_cell.alignment = self.style_config['center_alignment']
        ws.merge_cells('A1:H1')
        
        # 定义规格排序规则（按照代码中的规则）
        spec_order = ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"]
        
        # 确保规格列按照规则排序
        if '规格' in df.columns:
            # 获取数据中实际存在的规格
            existing_specs = df['规格'].unique()
            
            # 按照规则排序，不在规则中的规格排在最后
            sorted_specs = []
            for spec in spec_order:
                if spec in existing_specs:
                    sorted_specs.append(spec)
            
            # 添加不在规则中的其他规格
            for spec in existing_specs:
                if spec not in sorted_specs:
                    sorted_specs.append(spec)
        
        # 创建数据透视表（不包含总计行）
        try:
            pivot_df = pd.pivot_table(
                df,
                values='数量',
                index=['类型', '图案', '颜色'],
                columns='规格',
                aggfunc='sum',
                fill_value=0,
                margins=False  # 不自动添加总计行
            )
            
            # 重新排列规格列的顺序
            if '规格' in df.columns:
                # 只重新排列实际存在的规格列
                existing_columns = [col for col in sorted_specs if col in pivot_df.columns]
                if existing_columns:
                    pivot_df = pivot_df[existing_columns]
                    
        except Exception as e:
            print(f"创建数据透视表时出错: {e}")
            # 备用方案：使用groupby
            pivot_df = df.groupby(['类型', '图案', '颜色', '规格'])['数量'].sum().unstack(fill_value=0)
            
            # 重新排列规格列的顺序
            if '规格' in df.columns:
                # 只重新排列实际存在的规格列
                existing_columns = [col for col in sorted_specs if col in pivot_df.columns]
                if existing_columns:
                    pivot_df = pivot_df[existing_columns]
        
        # 重置索引
        pivot_reset = pivot_df.reset_index()
        
        # 添加总计列
        headers = ['备注'] + list(pivot_reset.columns) + ['总计']
        
        # 写入表头
        start_row = 2
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(start_row, col_idx, str(header))
            cell.font = self.style_config['font_12_white']
            cell.fill = self.style_config['header_fill']
            cell.alignment = self.style_config['center_alignment']
            cell.border = self.style_config['thin_border']
        
        # 写入数据（添加空备注列）
        data_start_row = start_row + 1
        for row_idx, row_data in enumerate(pivot_reset.values, data_start_row):
            # 第一列为空备注
            ws.cell(row_idx, 1, "")
            
            # 写入数据 - 数值为0时不显示
            for col_idx, value in enumerate(row_data, 2):
                # 数值为0时显示为空字符串
                display_value = "" if isinstance(value, (int, float)) and value == 0 else value
                cell = ws.cell(row_idx, col_idx, display_value)
                cell.font = self.style_config['font_12']
                cell.alignment = self.style_config['center_alignment']
                cell.border = self.style_config['thin_border']
                
                # 应用条纹填充：奇数行使用第一行条纹，偶数行使用第二行条纹
                if (row_idx - data_start_row) % 2 == 0:  # 偶数行（从0开始计数）
                    cell.fill = self.style_config['stripe1_fill']
                else:  # 奇数行
                    cell.fill = self.style_config['stripe2_fill']
                    
                # 最后一列使用特殊条纹
                if col_idx == len(headers):  # 最后一列（总计列）
                    cell.fill = self.style_config['last_col_fill']
        
        # 添加总计行
        total_row = data_start_row + len(pivot_reset)
        
        # 写入总计行标题 - 放在颜色列（第4列）
        # 先设置样式，然后在_add_formulas中设置公式
        for col in range(1, len(headers) + 1):
            cell = ws.cell(total_row, col)
            cell.font = self.style_config['font_12_bold']
            cell.fill = self.style_config['header_fill']  # 总计行使用与标题行相同的颜色
            cell.border = self.style_config['thin_border']
            cell.alignment = self.style_config['center_alignment']
        
        # 添加公式计算
        self._add_formulas(ws, len(pivot_reset), len(headers))
        
        # 添加筛选功能
        self._add_filters(ws, start_row, total_row, len(headers))
        
        # 设置行高和列宽
        self._set_row_height_and_column_width(ws, len(pivot_reset), len(headers))
        
        return ws
    
    def _add_formulas(self, ws, data_rows, total_cols):
        """添加公式计算 - 优化版：列总计使用SUBTOTAL(109)，行总计使用SUM"""
        # 计算实际的数据范围
        header_row = 2  # 表头在第2行
        data_start_row = header_row + 1  # 数据从第3行开始
        data_end_row = data_start_row + data_rows - 1  # 数据结束行
        total_row = data_end_row + 1  # 总计行
        
        # 行总计公式（从第4行开始）- 使用SUM函数
        for row in range(data_start_row, data_end_row + 1):
            # 行总计公式：SUM(从第5列到倒数第2列) - 跳过备注(1)、类型(2)、图案(3)、颜色(4)列
            start_col = 5  # 第5列开始（跳过备注、类型、图案、颜色列）
            end_col = total_cols - 1  # 倒数第2列（跳过总计列）
            formula = f"=SUM({get_column_letter(start_col)}{row}:{get_column_letter(end_col)}{row})"
            ws.cell(row, total_cols, formula)
            
            # 设置样式 - 确保对齐方式一致
            cell = ws.cell(row, total_cols)
            cell.font = self.style_config['font_12_bold']
            cell.fill = self.style_config['formula_fill']
            cell.border = self.style_config['thin_border']
            cell.alignment = self.style_config['center_alignment']
        
        # 设置总计行标题 - 放在颜色列（第4列）
        ws.cell(total_row, 4, "总计")
        
        # 列总计公式 - 使用SUBTOTAL(109)只显示筛选后的结果
        for col in range(2, total_cols):  # 从第2列开始到倒数第2列（跳过备注列和总计列）
            if col != 4:  # 跳过颜色列（已经写了"总计"）
                # 列总计公式：SUBTOTAL(109, 从数据开始行到数据结束行)
                formula = f"=SUBTOTAL(109,{get_column_letter(col)}{data_start_row}:{get_column_letter(col)}{data_end_row})"
                ws.cell(total_row, col, formula)
                
                # 设置样式 - 确保对齐方式一致
                cell = ws.cell(total_row, col)
                cell.font = self.style_config['font_12_bold']
                cell.fill = self.style_config['header_fill']  # 总计行使用与标题行相同的颜色
                cell.border = self.style_config['thin_border']
                cell.alignment = self.style_config['center_alignment']
        
        # 总计行和总计列交叉点（右下角）- 使用SUBTOTAL(109)计算筛选后的总计
        if total_cols > 1:
            # 计算筛选后的总计：SUBTOTAL(109, 所有数据单元格)
            start_col_letter = get_column_letter(3)  # 从第3列开始（跳过备注、类型、图案列）
            end_col_letter = get_column_letter(total_cols - 1)  # 到倒数第2列
            formula = f"=SUBTOTAL(109,{start_col_letter}{data_start_row}:{end_col_letter}{data_end_row})"
            ws.cell(total_row, total_cols, formula)
            
            # 设置样式 - 确保对齐方式一致
            cell = ws.cell(total_row, total_cols)
            cell.font = self.style_config['font_12_bold']
            cell.fill = self.style_config['total_fill']
            cell.border = self.style_config['thin_border']
            cell.alignment = self.style_config['center_alignment']
    
    def _add_filters(self, ws, start_row, end_row, total_cols):
        """添加筛选按钮"""
        # 添加自动筛选（备注、类型、图案列）
        if end_row > start_row:
            # 筛选范围：从表头到数据结束（包括备注、类型、图案列）
            filter_range = f"A{start_row}:{get_column_letter(min(3, total_cols))}{end_row}"
            ws.auto_filter.ref = filter_range
    
    def _create_data_sheet_with_filters(self, wb, df, sheet_name):
        """创建带筛选的原始数据工作表"""
        ws = wb.create_sheet(sheet_name, 1)
        
        # 重新排列列顺序：备注放在首列
        column_order = ['备注', '类型', '图案', '颜色', '规格', '数量']
        
        # 确保所有列都存在
        available_columns = [col for col in column_order if col in df.columns]
        df_ordered = df[available_columns]
        
        # 写入表头
        header_row = 1
        for col_idx, col_name in enumerate(available_columns, 1):
            cell = ws.cell(header_row, col_idx, col_name)
            cell.font = self.style_config['font_12_white']
            cell.fill = self.style_config['header_fill']
            cell.alignment = self.style_config['center_alignment']
            cell.border = self.style_config['thin_border']
        
        # 写入数据
        data_start_row = header_row + 1
        for row_idx, row_data in enumerate(df_ordered.values, data_start_row):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row_idx, col_idx, value)
                cell.font = self.style_config['font_12']
                cell.alignment = self.style_config['center_alignment']
                cell.border = self.style_config['thin_border']
        
        # 添加自动筛选
        max_row = data_start_row + len(df_ordered) - 1
        max_col = len(available_columns)
        if max_row > header_row:
            ws.auto_filter.ref = f"A{header_row}:{get_column_letter(max_col)}{max_row}"
        
        # 自动调整列宽
        self._auto_adjust_columns(ws)
        
        return ws
    
    def _set_row_height_and_column_width(self, worksheet, data_rows, total_cols):
        """设置行高和列宽 - 行高固定24，规格和总计列宽7，备注/类型/图案/颜色自动调整"""
        try:
            # 设置行高：所有行固定为24磅
            for row in range(1, worksheet.max_row + 1):
                worksheet.row_dimensions[row].height = 24
            
            # 设置列宽
            header_row = 2  # 表头在第2行
            
            for col in range(1, total_cols + 1):
                col_letter = get_column_letter(col)
                header_value = worksheet.cell(row=header_row, column=col).value
                
                # 规格列和总计列宽度固定为7字符
                if header_value and (header_value == "总计" or 
                                   (header_value != "备注" and header_value != "类型" and 
                                    header_value != "图案" and header_value != "颜色")):
                    worksheet.column_dimensions[col_letter].width = 7
                else:
                    # 备注、类型、图案、颜色列自动调整宽度，确保显示全部文字
                    max_length = 0
                    for cell in worksheet[col_letter]:
                        try:
                            if cell.value is not None:
                                # 计算文本长度，考虑中文字符
                                text_length = len(str(cell.value))
                                # 中文字符通常需要更多空间，乘以系数
                                adjusted_length = text_length * 1.5 if any('\u4e00' <= char <= '\u9fff' for char in str(cell.value)) else text_length
                                max_length = max(max_length, adjusted_length)
                        except:
                            pass
                    
                    # 确保最小宽度，避免文字被截断，同时限制最大宽度
                    min_width = 8  # 最小宽度
                    max_width = 20  # 最大宽度限制（避免过宽）
                    adjusted_width = max((max_length + 2) * 1.2, min_width)
                    worksheet.column_dimensions[col_letter].width = min(adjusted_width, max_width)  # 应用宽度限制
                    
        except Exception as e:
            print(f"设置行高列宽时出错: {e}")
    
    def _auto_adjust_columns(self, worksheet):
        """自动调整列宽"""
        try:
            for column in worksheet.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)
                
                for cell in column:
                    try:
                        if cell.value is not None:
                            max_length = max(max_length, len(str(cell.value)))
                    except:
                        pass
                
                adjusted_width = min((max_length + 2) * 1.2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        except Exception as e:
            print(f"调整列宽时出错: {e}")
    
    def update_style_config(self, new_config):
        """更新样式配置"""
        self.style_config.update(new_config)

# 简化使用版本
def create_simple_pivot_table(input_file, output_file=None):
    """
    简化的静态数据透视表生成函数
    """
    try:
        generator = StaticPivotTableGenerator()
        return generator.generate_static_pivot_table(input_file, output_file)
    except Exception as e:
        print(f"处理文件时出错: {e}")
        return None

# 数据修改功能
def modify_pivot_data(excel_file, sheet_name, modifications):
    """
    修改透视表数据
    modifications: [(row, col, new_value), ...]
    """
    try:
        wb = openpyxl.load_workbook(excel_file)
        
        if sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            
            for row, col, new_value in modifications:
                ws.cell(row=row, column=col, value=new_value)
            
            wb.save(excel_file)
            print(f"数据修改完成: {excel_file}")
            return True
        else:
            print(f"工作表不存在: {sheet_name}")
            return False
            
    except Exception as e:
        print(f"修改数据时出错: {e}")
        return False

# 使用示例
if __name__ == "__main__":
    # 方法1: 使用完整类
    generator = StaticPivotTableGenerator()
    result = generator.generate_static_pivot_table("产品数据.xlsx")
    
    # 方法2: 使用简化函数
    # result = create_simple_pivot_table("产品数据.xlsx")
    
    if result:
        print("处理完成!")
        
        # 示例：修改数据
        # modifications = [
        #     (5, 2, "新类型"),  # 修改第5行第2列的数据
        #     (6, 3, "新图案")   # 修改第6行第3列的数据
        # ]
        # modify_pivot_data(result, "数据透视表", modifications)