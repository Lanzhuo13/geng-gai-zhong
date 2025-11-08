import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
import os

def process_excel_with_summary(file_path, output_path=None, style_config=None):
    """
    处理Excel文件，添加样式和行列求和
    
    参数:
    file_path: 输入Excel文件路径
    output_path: 输出Excel文件路径（可选，默认为原文件名加"_处理"）
    style_config: 样式配置字典（可选）
    """
    
    # 设置默认输出路径
    if output_path is None:
        base_name = os.path.splitext(file_path)[0]
        output_path = f"{base_name}_处理.xlsx"
    
    # 默认样式配置
    default_style = {
        'header_font': Font(name='微软雅黑', size=12, bold=True, color='FFFFFF'),
        'header_fill': PatternFill(start_color='366092', end_color='366092', fill_type='solid'),
        'header_alignment': Alignment(horizontal='center', vertical='center'),
        'data_font': Font(name='宋体', size=10),
        'data_alignment': Alignment(horizontal='center', vertical='center'),
        'summary_font': Font(name='宋体', size=10, bold=True),
        'summary_fill': PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid'),
        'border': Border(left=Side(style='thin'), 
                        right=Side(style='thin'), 
                        top=Side(style='thin'), 
                        bottom=Side(style='thin'))
    }
    
    # 合并用户自定义样式
    if style_config:
        default_style.update(style_config)
    
    style = default_style
    
    # 读取Excel文件
    df = pd.read_excel(file_path)
    
    # 创建新的工作簿
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "数据汇总"
    
    # 写入数据
    for r, row in enumerate(df.itertuples(index=False), 1):
        for c, value in enumerate(row, 1):
            cell = ws.cell(row=r+1, column=c, value=value)  # 从第2行开始写入数据，留出表头行
    
    # 写入表头
    for c, col_name in enumerate(df.columns, 1):
        cell = ws.cell(row=1, column=c, value=col_name)
        cell.font = style['header_font']
        cell.fill = style['header_fill']
        cell.alignment = style['header_alignment']
        cell.border = style['border']
    
    # 设置数据区域样式
    for row in ws.iter_rows(min_row=2, max_row=len(df)+1, min_col=1, max_col=len(df.columns)):
        for cell in row:
            cell.font = style['data_font']
            cell.alignment = style['data_alignment']
            cell.border = style['border']
    
    # 添加行求和（如果数据中有数值列）
    numeric_columns = df.select_dtypes(include=['number']).columns
    if len(numeric_columns) > 0:
        # 添加行求和列
        sum_col = len(df.columns) + 1
        ws.cell(row=1, column=sum_col, value="行合计")
        ws.cell(row=1, column=sum_col).font = style['header_font']
        ws.cell(row=1, column=sum_col).fill = style['header_fill']
        ws.cell(row=1, column=sum_col).alignment = style['header_alignment']
        ws.cell(row=1, column=sum_col).border = style['border']
        
        # 计算每行的和
        for r in range(2, len(df)+2):  # 从第2行开始（数据行）
            # 构建求和公式，例如：=SUM(B2:D2)
            formula = f"=SUM({get_column_letter(2)}{r}:{get_column_letter(len(df.columns))}{r})"
            cell = ws.cell(row=r, column=sum_col, value=formula)
            cell.font = style['summary_font']
            cell.fill = style['summary_fill']
            cell.alignment = style['data_alignment']
            cell.border = style['border']
    
    # 添加列求和
    for c, col_name in enumerate(df.columns, 1):
        # 检查列是否为数值类型
        if col_name in numeric_columns:
            # 在数据下方添加一行用于列求和
            sum_row = len(df) + 2
            ws.cell(row=sum_row, column=c, value=f"{col_name}合计")
            ws.cell(row=sum_row, column=c).font = style['summary_font']
            ws.cell(row=sum_row, column=c).fill = style['summary_fill']
            ws.cell(row=sum_row, column=c).alignment = style['data_alignment']
            ws.cell(row=sum_row, column=c).border = style['border']
            
            # 添加求和公式
            formula = f"=SUM({get_column_letter(c)}2:{get_column_letter(c)}{len(df)+1})"
            cell = ws.cell(row=sum_row, column=c, value=formula)
            cell.font = style['summary_font']
            cell.fill = style['summary_fill']
            cell.alignment = style['data_alignment']
            cell.border = style['border']
    
    # 如果有行求和列，也计算行求和列的总计
    if len(numeric_columns) > 0:
        sum_col = len(df.columns) + 1
        sum_row = len(df) + 2
        ws.cell(row=sum_row, column=sum_col, value="总计")
        ws.cell(row=sum_row, column=sum_col).font = style['summary_font']
        ws.cell(row=sum_row, column=sum_col).fill = style['summary_fill']
        ws.cell(row=sum_row, column=sum_col).alignment = style['data_alignment']
        ws.cell(row=sum_row, column=sum_col).border = style['border']
        
        # 计算行求和列的总计
        formula = f"=SUM({get_column_letter(sum_col)}2:{get_column_letter(sum_col)}{len(df)+1})"
        cell = ws.cell(row=sum_row, column=sum_col, value=formula)
        cell.font = style['summary_font']
        cell.fill = style['summary_fill']
        cell.alignment = style['data_alignment']
        cell.border = style['border']
    
    # 自动调整列宽
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = (max_length + 2) * 1.2
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # 保存文件
    wb.save(output_path)
    print(f"文件处理完成，已保存为: {output_path}")
    return output_path

# 高级样式配置示例
def create_custom_style():
    """创建自定义样式配置"""
    custom_style = {
        'header_font': Font(name='黑体', size=14, bold=True, color='FFFFFF'),
        'header_fill': PatternFill(start_color='FF6B6B', end_color='FF6B6B', fill_type='solid'),  # 红色
        'data_font': Font(name='楷体', size=11),
        'summary_font': Font(name='楷体', size=11, bold=True, color='FF0000'),  # 红色粗体
        'summary_fill': PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid'),  # 浅黄色
    }
    return custom_style

# 处理您提供的文本数据
def process_text_data_with_summary(text_data, output_file="文本数据汇总.xlsx"):
    """处理文本数据并添加汇总"""
    # 将文本数据转换为DataFrame
    lines = text_data.strip().split('\n')
    data = []
    
    for line in lines:
        # 跳过空行和标签行
        if not line.strip() or '解析数据' in line:
            continue
        
        # 分割行数据
        items = line.split()
        if len(items) >= 5:  # 至少需要5列数据
            # 处理可能缺少备注的情况
            if len(items) == 5:
                items.append('')  # 添加空备注
            data.append(items)
    
    # 创建DataFrame
    if data:
        # 检查第一行是否是列名
        if data[0][0] == '类型':
            columns = data[0]
            data = data[1:]
        else:
            columns = ['类型', '颜色', '图案', '规格', '数量', '备注']
        
        df = pd.DataFrame(data, columns=columns)
        
        # 确保数量列是数值类型
        df['数量'] = pd.to_numeric(df['数量'], errors='coerce').fillna(0)
        
        # 保存为临时Excel文件
        temp_file = "temp_data.xlsx"
        df.to_excel(temp_file, index=False)
        
        # 使用主函数处理
        result_file = process_excel_with_summary(temp_file, output_file)
        
        # 删除临时文件
        if os.path.exists(temp_file):
            os.remove(temp_file)
        
        return result_file
    else:
        print("未找到有效数据")
        return None

# 使用示例
if __name__ == "__main__":
    # 示例1: 处理现有Excel文件
    # 请将"your_file.xlsx"替换为实际文件路径
    # process_excel_with_summary("your_file.xlsx")
    
    # 示例2: 使用自定义样式处理文件
    custom_style = create_custom_style()
    # process_excel_with_summary("your_file.xlsx", "custom_styled.xlsx", custom_style)
    
    # 示例3: 处理文本数据
    text_data = """
类型 颜色 图案 规格 数量 备注
卫衣 白色 ALO S 4 
卫衣 白色 ALO M 4 
卫衣 白色 ALO L 8 
卫衣 白色 ALO XL 17 
卫衣 白色 ALO 2XL 21 
卫衣 白色 ALO 3XL 6 
卫衣 白色 ALO 4XL 2 
卫衣 黑色 ALO M 2 
卫衣 黑色 ALO L 3 
卫衣 黑色 ALO XL 16 
卫衣 黑色 ALO 2XL 7 
卫衣 黑色 ALO 3XL 3 
卫衣 黑色 ALO 4XL 1 
卫衣 雾锡灰 ALO M 1 
卫衣 雾锡灰 ALO L 2 
卫衣 雾锡灰 ALO XL 5 
卫衣 雾锡灰 ALO 2XL 10 
卫衣 卡其 ALO M 1 
卫衣 卡其 ALO L 1 
卫衣 卡其 ALO XL 5 
卫衣 卡其 ALO 2XL 2 
卫衣 卡其 ALO 3XL 1 
卫衣 雪花灰 ALO L 3 
卫衣 雪花灰 ALO XL 1 
卫衣 雪花灰 ALO 3XL 1 
卫衣 雪花灰 ALO 4XL 1 
加绒卫衣 白色 加绒刺绣ALO 2XL 2 
加绒卫衣 白色 加绒刺绣ALO 4XL 2 
加绒卫衣 雪花灰 加绒刺绣ALO M 1 
加绒卫衣 雪花灰 加绒刺绣ALO XL 1 
加绒卫衣 雾锡灰 加绒刺绣ALO M 1 
加绒卫衣 雾锡灰 加绒刺绣ALO XL 1 
加绒卫衣 黑色 加绒刺绣ALO M 1 
加绒卫衣 黑色 加绒刺绣ALO XL 1 
加绒卫衣 黑色 加绒刺绣ALO 3XL 1 
加绒卫衣 黑色 加绒刺绣ALO 4XL 1 
卫衣 白色 刺绣ALO XL 1
"""
    
    process_text_data_with_summary(text_data, "服装库存汇总.xlsx")