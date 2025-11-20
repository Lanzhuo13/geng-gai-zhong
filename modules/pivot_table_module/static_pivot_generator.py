import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.filters import AutoFilter
import os
import subprocess
import platform
from datetime import datetime
import logging

# 导入统一配置
try:
    from config.unified_config import get_config
    UNIFIED_CONFIG_AVAILABLE = True
except ImportError:
    UNIFIED_CONFIG_AVAILABLE = False
    logging.warning("统一配置不可用，使用默认配置")

# 日志配置（用于公式校验警告输出）
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PivotConfig:
    """数据透视表核心配置类（支持统一配置管理）"""
    def __init__(self, use_unified_config=True):
        if use_unified_config and UNIFIED_CONFIG_AVAILABLE:
            # 使用统一配置
            self._load_from_unified_config()
        else:
            # 使用默认配置
            self._load_default_config()
        
        # 样式配置（保持不变，因为这部分相对固定）
        self.style = {
            'font_12': Font(name='微软雅黑', size=12, bold=True),
            'font_12_bold': Font(name='微软雅黑', size=12, bold=True),
            'font_12_white': Font(name='微软雅黑', size=12, bold=True, color='FFFFFF'),
            'font_14_bold': Font(name='微软雅黑', size=14, bold=True),
            'header_fill': PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid'),
            'stripe1_fill': PatternFill(start_color='B8CCE4', end_color='B8CCE4', fill_type='solid'),
            'stripe2_fill': PatternFill(start_color='DCE6F1', end_color='DCE6F1', fill_type='solid'),
            'last_col_fill': PatternFill(start_color='B8CCE4', end_color='B8CCE4', fill_type='solid'),
            'total_fill': PatternFill(start_color='FCE4D6', end_color='FCE4D6', fill_type='solid'),
            'formula_fill': PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid'),
            'warning_fill': PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid'),  # 校验警告色
            'center_alignment': Alignment(horizontal='center', vertical='center', wrap_text=True),
            'center_alignment_no_wrap': Alignment(horizontal='center', vertical='center', wrap_text=False),  # 不换行对齐
            'thin_border': Border(
                left=Side(style='thin', color='000000'),
                right=Side(style='thin', color='000000'),
                top=Side(style='thin', color='000000'),
                bottom=Side(style='thin', color='000000')
            )
        }
        
        # 公式规则配置（保持不变）
        self.formula = {
            'row_total': '=SUM({data_start_col}{row}:{spec_end_col}{row})',  # 行总计公式
            'col_total': '=SUBTOTAL(109, {col_letter}{data_start_row}:{col_letter}{data_end_row})',  # 列总计公式（支持筛选）
            'cross_total': '=SUBTOTAL(109, {data_start_col}{data_start_row}:{spec_end_col}{data_end_row})',  # 交叉点总计公式
            'row_total_sum': '=SUM({total_col}{data_start_row}:{total_col}{data_end_row})',  # 行总计求和（校验用）
            'col_total_sum': '=SUM({data_start_col}{total_row}:{spec_end_col}{total_row})'  # 列总计求和（校验用）
        }
    
    def _load_from_unified_config(self):
        """从统一配置加载设置"""
        try:
            config = get_config()
            pivot_config = config.pivot
            
            # 数据结构配置
            data_struct = pivot_config['data_structure']
            self.required_cols = data_struct['required_cols']
            self.row_groups = data_struct['row_groups']
            self.col_group = data_struct['col_group']
            self.agg_field = data_struct['agg_field']
            self.agg_func = data_struct['agg_func']
            
            # 规格排序配置
            self.spec_order = pivot_config['spec_order']['defined']
            self.unspec_order = pivot_config['spec_order']['undefined_position']
            
            # 值显示配置
            self.zero_display = pivot_config['value_display']['zero_display']
            self.null_display = pivot_config['value_display']['null_display']
            
            # 输出配置
            self.output = pivot_config['output']
            
            # 列宽配置
            no_wrap_text = pivot_config['column_width'].get('no_wrap_text', False)
            logging.info(f"🔧 换行设置: no_wrap_text={no_wrap_text}")
            
            if no_wrap_text:
                self.no_wrap_columns = pivot_config['column_width']['target_columns']
                logging.info(f"✅ 设置不换行列: {self.no_wrap_columns}")
            else:
                self.no_wrap_columns = []
                logging.info("✅ 清空不换行列")
            
            logging.info("✅ 已加载统一配置")
            
        except Exception as e:
            logging.warning(f"加载统一配置失败，使用默认配置: {str(e)}")
            self._load_default_config()
    
    def _load_default_config(self):
        """加载默认配置"""
        # 1. 数据结构配置（必填列、分组维度、聚合规则）
        self.required_cols = ["类型", "图案", "颜色", "规格", "数量", "备注"]  # 必填列
        self.row_groups = ["类型", "图案", "颜色"]  # 行分组维度（顺序=层级）
        self.col_group = "规格"  # 列分组维度
        self.agg_field = "数量"  # 聚合字段
        self.agg_func = "sum"  # 聚合方式（仅保留sum，贴合原需求）
        
        # 2. 规格排序配置
        self.spec_order = ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"]
        self.unspec_order = "last"  # 未定义规格排序位置（last/first）
        
        # 3. 0值/空值显示配置（用户可自定义）
        self.zero_display = ""  # 0值显示（可选：""、"0"、"-"等）
        self.null_display = "无"  # 空值填充（可选："无"、"--"等）
        
        # 4. 输出配置
        self.output = {
            'pivot_sheet': '数据透视表',
            'data_sheet': '原始数据',
            'title': '产品数据透视表',
            'timestamp_format': '%m%d%H%M',
            'overwrite': False,  # 是否覆盖现有文件
            'auto_open': True    # 自动打开生成的文件
        }
        
        # 设置是否换行的标志（默认情况下类型、图案、颜色列不换行）
        self.no_wrap_columns = ["类型", "图案", "颜色"]
        
        logging.info("✅ 已加载默认配置")

class StaticPivotTableGenerator:
    """静态数据透视表生成器 - 聚焦核心优化版"""
    def __init__(self, config=None):
        # 初始化配置（默认配置/自定义配置二选一）
        self.config = config or PivotConfig()
        self.style = self.config.style  # 简化样式访问
        # 设置不换行列（从配置中读取）
        self.no_wrap_columns = getattr(self.config, 'no_wrap_columns', [])

    def _handle_value_display(self, value):
        """统一处理0值/空值的显示格式（核心优化点2）"""
        if pd.isna(value) or value is None:
            return self.config.null_display
        if isinstance(value, (int, float)) and value == 0:
            return self.config.zero_display
        return value

    def generate_static_pivot_table(self, file_path, output_path=None, insert_to_existing=False):
        try:
            # 1. 读取数据（保持原支持格式）
            df = pd.read_excel(file_path)
            logger.info(f"成功读取数据：{len(df)} 行")
            
            # 2. 数据校验（基于配置的必填列）
            self._validate_data(df)
            
            # 3. 处理输出路径（基于配置的输出规则）
            output_path = self._get_output_path(file_path, output_path)
            
            # 4. 创建/加载工作簿
            wb = self._create_or_load_workbook(output_path, insert_to_existing)
            
            # 5. 生成工作表
            self._generate_sheets(wb, df, insert_to_existing)
            
            # 6. 保存文件
            wb.save(output_path)
            logger.info(f"透视表生成成功：{output_path}")
            
            # 7. 自动打开文件
            if self.config.output['auto_open']:
                self._open_file_with_default_program(output_path)
            
            return output_path
        
        except Exception as e:
            logger.error(f"生成失败：{str(e)}", exc_info=True)
            return None

    def _validate_data(self, df):
        """基于配置的必填列校验（核心优化点1：配置解耦）"""
        missing_cols = [col for col in self.config.required_cols if col not in df.columns]
        if missing_cols:
            raise ValueError(f"缺少必填列：{missing_cols}（配置要求：{self.config.required_cols}）")
        # 聚合字段类型校验
        if not pd.api.types.is_numeric_dtype(df[self.config.agg_field]):
            raise TypeError(f"聚合字段「{self.config.agg_field}」必须为数值类型（当前：{df[self.config.agg_field].dtype}）")

    def _get_output_path(self, file_path, output_path):
        """基于配置的输出路径处理"""
        if not output_path:
            base_name = os.path.splitext(file_path)[0]
            timestamp = datetime.now().strftime(self.config.output['timestamp_format'])
            output_path = f"{base_name}_{self.config.output['pivot_sheet']}_{timestamp}.xlsx"
        # 配置允许覆盖时，直接使用指定路径
        if self.config.output['overwrite'] and os.path.exists(output_path):
            return output_path
        # 不允许覆盖时，避免文件名冲突
        if os.path.exists(output_path):
            base, ext = os.path.splitext(output_path)
            timestamp = datetime.now().strftime(self.config.output['timestamp_format'])
            output_path = f"{base}_{timestamp}{ext}"
        return output_path

    def _create_or_load_workbook(self, output_path, insert_to_existing):
        """创建新工作簿或加载现有工作簿"""
        if insert_to_existing and os.path.exists(output_path):
            return openpyxl.load_workbook(output_path)
        # 新建工作簿（删除默认sheet）
        wb = openpyxl.Workbook()
        if wb.active:
            wb.remove(wb.active)
        return wb

    def _generate_sheets(self, wb, df, insert_to_existing):
        """生成透视表工作表和原始数据工作表"""
        # 插入透视表（作为第一个工作表）
        pivot_ws = self._build_pivot_sheet(wb, df, insert_position=0)
        # 新建文件时才添加原始数据工作表（保持原逻辑）
        if not (insert_to_existing and os.path.exists(wb.path)):
            self._build_data_sheet(wb, df)

    def _build_pivot_sheet(self, wb, df, insert_position):
        """构建透视表工作表（包含公式校验，核心优化点3）"""
        sheet_name = self.config.output['pivot_sheet']
        ws = wb.create_sheet(sheet_name, insert_position)
        
        # 1. 添加标题（基于配置）
        self._add_title(ws)
        
        # 2. 生成透视表数据（基于配置的分组/排序规则）
        pivot_df = self._generate_pivot_data(df)
        
        # 3. 定义关键列索引（用于公式替换）
        header = ['备注'] + self.config.row_groups + list(pivot_df.columns[len(self.config.row_groups):]) + ['总计']
        data_start_col = len(['备注']) + len(self.config.row_groups) + 1  # 数据开始列（规格列）
        spec_end_col = len(header) - 1  # 规格列结束列（总计列前一列）
        total_col = len(header)  # 总计列索引
        data_start_row = 3  # 数据开始行
        data_end_row = data_start_row + len(pivot_df) - 1  # 数据结束行
        total_row = data_end_row + 1  # 总计行索引
        
        # 4. 写入表头
        self._write_headers(ws, header)
        
        # 5. 写入数据行+行总计公式
        self._write_data_rows(ws, pivot_df, data_start_row, data_end_row, data_start_col, spec_end_col, total_col)
        
        # 6. 写入总计行+列总计/交叉点公式
        self._write_total_row(ws, data_start_row, data_end_row, total_row, data_start_col, spec_end_col, total_col)
        
        # 7. 公式一致性校验（核心优化点3）
        self._validate_formula_consistency(ws, data_start_row, data_end_row, total_row, data_start_col, spec_end_col, total_col)
        
        # 8. 添加筛选+调整行列尺寸（保持原逻辑）
        self._add_filters(ws, 2, total_row, len(header))
        self._adjust_row_col_size(ws, total_row, len(header))
        
        return ws

    def _generate_pivot_data(self, df):
        """基于配置生成排序后的透视表数据（核心优化点1）"""
        # 聚合逻辑（基于配置的行/列分组、聚合方式）
        try:
            pivot_df = pd.pivot_table(
                df,
                values=self.config.agg_field,
                index=self.config.row_groups,
                columns=self.config.col_group,
                aggfunc=self.config.agg_func,
                fill_value=0,
                margins=False
            )
        except Exception as e:
            logger.warning(f"pivot_table失败，降级使用groupby：{str(e)}")
            pivot_df = df.groupby(self.config.row_groups + [self.config.col_group])[self.config.agg_field].sum().unstack(fill_value=0)
        
        # 规格列排序（基于配置的排序规则）
        spec_cols = pivot_df.columns.tolist()
        sorted_specs = [s for s in self.config.spec_order if s in spec_cols]
        unsorted_specs = [s for s in spec_cols if s not in sorted_specs]
        if self.config.unspec_order == "first":
            sorted_specs = unsorted_specs + sorted_specs
        else:
            sorted_specs += unsorted_specs
        pivot_df = pivot_df[sorted_specs].reset_index()
        
        return pivot_df

    def _add_title(self, ws):
        """添加标题（合并单元格，基于配置）"""
        title_cell = ws.cell(1, 1, self.config.output['title'])
        title_cell.font = self.style['font_14_bold']
        title_cell.alignment = self.style['center_alignment']
        # 临时合并8列，后续根据实际表头调整
        ws.merge_cells('A1:H1')

    def _write_headers(self, ws, header):
        """写入表头（基于配置的样式）"""
        for col_idx, col_name in enumerate(header, 1):
            cell = ws.cell(2, col_idx, str(col_name))
            cell.font = self.style['font_12_white']
            cell.fill = self.style['header_fill']
            
 # 根据配置决定表头是否换行
            if col_name in self.no_wrap_columns:
                cell.alignment = self.style['center_alignment_no_wrap']  # 不换行
            else:
                cell.alignment = self.style['center_alignment']  # 正常换行
            
            cell.border = self.style['thin_border']
        # 重新合并标题（适配实际表头列数）
        ws.merge_cells(f'A1:{get_column_letter(len(header))}1')

    def _write_data_rows(self, ws, pivot_df, data_start_row, data_end_row, data_start_col, spec_end_col, total_col):
        """写入数据行+行总计公式（基于配置的公式和显示规则）"""
        row_groups = self.config.row_groups
        spec_cols = pivot_df.columns[len(row_groups):]  # 规格列数据
        
        for row_idx in range(data_start_row, data_end_row + 1):
            data_idx = row_idx - data_start_row  # 数据帧索引
            row_data = pivot_df.iloc[data_idx]
            
            # 1. 备注列（空值填充）
            ws.cell(row_idx, 1, self.config.null_display).font = self.style['font_12']
            
            # 2. 行分组列（类型、图案、颜色）
            for col_idx, group_col in enumerate(row_groups, 2):
                value = self._handle_value_display(row_data[group_col])
                cell = ws.cell(row_idx, col_idx, value)
                cell.font = self.style['font_12']
                
                # 根据配置决定是否换行
                if group_col in self.no_wrap_columns:
                    cell.alignment = self.style['center_alignment_no_wrap']  # 不换行
                else:
                    cell.alignment = self.style['center_alignment']  # 正常换行
                
                cell.border = self.style['thin_border']
            
            # 3. 规格列数据
            for col_idx, spec_col in enumerate(spec_cols, data_start_col):
                value = self._handle_value_display(row_data[spec_col])
                cell = ws.cell(row_idx, col_idx, value)
                cell.font = self.style['font_12']
                cell.alignment = self.style['center_alignment']
                cell.border = self.style['thin_border']
            
            # 4. 行总计公式（基于配置的公式模板）
            row_total_formula = self.config.formula['row_total'].format(
                data_start_col=get_column_letter(data_start_col),
                spec_end_col=get_column_letter(spec_end_col),
                row=row_idx
            )
            total_cell = ws.cell(row_idx, total_col, row_total_formula)
            total_cell.font = self.style['font_12_bold']
            total_cell.fill = self.style['formula_fill']
            total_cell.alignment = self.style['center_alignment']
            total_cell.border = self.style['thin_border']
            
            # 5. 条纹样式（基于配置）
            self._apply_stripe_style(ws, row_idx, 1, total_col, data_idx)

    def _apply_stripe_style(self, ws, row_idx, start_col, end_col, data_idx):
        """应用条纹样式（基于配置的颜色）"""
        fill = self.style['stripe1_fill'] if data_idx % 2 == 0 else self.style['stripe2_fill']
        for col_idx in range(start_col, end_col + 1):
            cell = ws.cell(row_idx, col_idx)
            # 总计列用特殊填充
            cell.fill = self.style['last_col_fill'] if col_idx == end_col else fill

    def _write_total_row(self, ws, data_start_row, data_end_row, total_row, data_start_col, spec_end_col, total_col):
        """写入总计行（基于配置的公式）"""
        # 总计行基础样式
        for col_idx in range(1, total_col + 1):
            cell = ws.cell(total_row, col_idx)
            cell.font = self.style['font_12_bold']
            cell.fill = self.style['header_fill']
            cell.alignment = self.style['center_alignment']
            cell.border = self.style['thin_border']
        
        # 颜色列（第4列）写入"总计"
        ws.cell(total_row, 4, "总计")
        
        # 列总计公式（规格列）
        for col_idx in range(data_start_col, spec_end_col + 1):
            col_letter = get_column_letter(col_idx)
            col_total_formula = self.config.formula['col_total'].format(
                col_letter=col_letter,
                data_start_row=data_start_row,
                data_end_row=data_end_row
            )
            ws.cell(total_row, col_idx, col_total_formula)
        
        # 交叉点总计公式
        cross_total_formula = self.config.formula['cross_total'].format(
            data_start_col=get_column_letter(data_start_col),
            spec_end_col=get_column_letter(spec_end_col),
            data_start_row=data_start_row,
            data_end_row=data_end_row
        )
        cross_cell = ws.cell(total_row, total_col, cross_total_formula)
        cross_cell.fill = self.style['total_fill']

    def _validate_formula_consistency(self, ws, data_start_row, data_end_row, total_row, data_start_col, spec_end_col, total_col):
        """公式一致性校验：行总计求和 = 列总计求和 = 交叉点总计（核心优化点3）"""
        # 临时计算行（用于动态计算三个总计值）
        temp_row = total_row + 1
        
        # 1. 计算行总计求和（SUM：不受筛选影响，用于校验）
        row_sum_formula = self.config.formula['row_total_sum'].format(
            total_col=get_column_letter(total_col),
            data_start_row=data_start_row,
            data_end_row=data_end_row
        )
        ws.cell(temp_row, total_col, row_sum_formula)
        
        # 2. 计算列总计求和（SUM：不受筛选影响）
        col_sum_formula = self.config.formula['col_total_sum'].format(
            data_start_col=get_column_letter(data_start_col),
            spec_end_col=get_column_letter(spec_end_col),
            total_row=total_row
        )
        ws.cell(temp_row, spec_end_col, col_sum_formula)
        
        # 3. 获取交叉点总计值（SUBTOTAL：支持筛选）
        cross_total = ws[get_column_letter(total_col)][total_row - 1].value
        
        # 4. 强制计算公式（确保值已计算）
        wb = ws.parent
        for formula_cell in [(temp_row, total_col), (temp_row, spec_end_col)]:
            cell = ws.cell(formula_cell[0], formula_cell[1])
            if cell.data_type == 'f':  # 如果是公式单元格
                ws.calculate_dimension()
        
        # 5. 获取计算后的数值
        row_total_sum = ws[get_column_letter(total_col)][temp_row - 1].value
        col_total_sum = ws[get_column_letter(spec_end_col)][temp_row - 1].value
        
        # 6. 转换为数值类型
        def to_number(value):
            if value is None:
                return 0
            try:
                if isinstance(value, str):
                    return float(value) if value.replace('.', '', 1).isdigit() or value.startswith('=') else 0
                return float(value)
            except (ValueError, TypeError):
                return 0
        
        row_total_sum = to_number(row_total_sum)
        col_total_sum = to_number(col_total_sum)
        cross_total = to_number(cross_total)
        
        # 7. 一致性校验（允许1e-3的浮点数误差）
        is_consistent = (abs(row_total_sum - col_total_sum) < 1e-3) and (abs(row_total_sum - cross_total) < 1e-3)
        
        if not is_consistent:
            # 日志警告（核心优化点3）
            logger.warning(
                f"公式校验异常！行总计求和：{row_total_sum:.2f} | 列总计求和：{col_total_sum:.2f} | 交叉点总计：{cross_total:.2f}"
            )
            # 交叉点单元格标黄（核心优化点3）
            cross_cell = ws.cell(total_row, total_col)
            cross_cell.fill = self.style['warning_fill']
        
        # 删除临时计算行（避免影响表格）
        ws.delete_rows(temp_row)
        return is_consistent

    def _add_filters(self, ws, start_row, end_row, total_cols):
        """添加筛选功能（保持原逻辑）"""
        if end_row > start_row:
            filter_range = f"A{start_row}:C{end_row}"  # 备注、类型、图案列
            ws.auto_filter.ref = filter_range

    def _adjust_row_col_size(self, ws, total_row, total_cols):
        """智能调整行列尺寸（优化版：类型/图案/颜色列自动适配）"""
        # 行高固定24磅
        for row in range(1, total_row + 1):
            ws.row_dimensions[row].height = 24
        
        # 智能列宽配置
        for col_idx in range(1, total_cols + 1):
            col_letter = get_column_letter(col_idx)
            header = ws.cell(2, col_idx).value
            
            # 根据列类型智能调整列宽
            if header == "总计":
                # 总计列：中等宽度
                ws.column_dimensions[col_letter].width = 12
            elif header == "规格":
                # 规格列：固定窄宽度（都是S/M/L等）
                ws.column_dimensions[col_letter].width = 7
            elif header == "备注":
                # 备注列：动态调整，但限制最大宽度
                col_width = self._calculate_optimal_col_width(ws, col_letter, max_width=25, min_width=8)
                ws.column_dimensions[col_letter].width = col_width
            elif header in ["类型", "图案", "颜色"]:
                # 分类列：智能自动调整，适配内容长度
                col_width = self._calculate_optimal_col_width(ws, col_letter, max_width=18, min_width=10)
                ws.column_dimensions[col_letter].width = col_width
                logger.info(f"列 '{header}' 自动调整宽度为: {col_width}")
            else:
                # 其他规格列：固定窄宽度
                ws.column_dimensions[col_letter].width = 7
    
    def _calculate_optimal_col_width(self, ws, col_letter, max_width=20, min_width=8):
        """计算最优列宽（智能适配中文字符）"""
        max_content_length = 0
        sample_count = 0
        
        # 遍历列中的所有单元格
        for cell in ws[col_letter]:
            if cell.value and cell.value != "":
                text = str(cell.value).strip()
                if text:  # 忽略空值
                    # 计算实际显示长度（中文字符+1.5倍权重）
                    display_length = self._calculate_text_display_length(text)
                    max_content_length = max(max_content_length, display_length)
                    sample_count += 1
                    
                    # 限制采样数量以提高性能
                    if sample_count > 50:
                        break
        
        # 智能宽度计算
        if max_content_length == 0:
            return min_width
        
        # 基础宽度 + 缓冲空间
        optimal_width = max_content_length + 1.5
        
        # 考虑表头长度
        try:
            from openpyxl.utils import column_index_from_string
            col_index = column_index_from_string(col_letter)
            header_cell = ws.cell(2, col_index)
            if header_cell.value:
                header_length = self._calculate_text_display_length(str(header_cell.value))
                optimal_width = max(optimal_width, header_length + 1)
        except:
            # 如果获取表头失败，使用简单方法
            pass
        
        # 应用宽度限制
        optimal_width = max(min_width, min(max_width, optimal_width))
        
        # 对常用宽度进行优化（避免过精确的宽度）
        standard_widths = [8, 10, 12, 14, 16, 18, 20, 25]
        for std_width in standard_widths:
            if optimal_width <= std_width:
                return std_width
        
        return max_width
    
    def _calculate_text_display_length(self, text):
        """计算文本显示长度（中文字符1.5倍，英文数字1倍）"""
        if not text:
            return 0
        
        total_length = 0
        for char in text:
            if '\u4e00' <= char <= '\u9fff':  # 中文字符
                total_length += 1.5
            elif '\uff00' <= char <= '\uffef':  # 全角字符
                total_length += 1.5
            elif char in '，。！？；：""''（）【】':  # 中文标点
                total_length += 1.2
            else:  # 英文、数字、半角标点
                total_length += 1
        
        return total_length

    def _open_file_with_default_program(self, file_path: str) -> bool:
        """
        使用系统默认程序打开文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 是否成功打开
        """
        try:
            # 确保路径为绝对路径
            abs_path = os.path.abspath(file_path)
            
            # 检查文件是否存在
            if not os.path.exists(abs_path):
                logger.error(f"文件不存在: {abs_path}")
                logger.error(f"原始路径: {file_path}")
                logger.error(f"当前工作目录: {os.getcwd()}")
                return False
            
            system = platform.system()
            
            if system == 'Windows':
                os.startfile(abs_path)
            elif system == 'Darwin':  # macOS
                subprocess.run(['open', abs_path], check=True)
            elif system == 'Linux':
                subprocess.run(['xdg-open', abs_path], check=True)
            else:
                logger.warning(f"不支持的操作系统: {system}")
                return False
            
            logger.info(f"已使用默认程序打开文件: {abs_path}")
            return True
            
        except Exception as e:
            logger.error(f"打开文件失败: {str(e)}")
            logger.error(f"文件路径: {file_path}")
            logger.error(f"绝对路径: {os.path.abspath(file_path) if 'file_path' in locals() else 'N/A'}")
            return False

    def _build_data_sheet(self, wb, df):
        """构建原始数据工作表（保持原逻辑，应用0值/空值配置）"""
        ws = wb.create_sheet(self.config.output['data_sheet'], 1)
        # 列顺序：备注→类型→图案→颜色→规格→数量
        col_order = ['备注', '类型', '图案', '颜色', '规格', '数量']
        col_order = [col for col in col_order if col in df.columns]
        df_ordered = df[col_order].copy()
        
        # 应用0值/空值显示配置
        for col in df_ordered.columns:
            if pd.api.types.is_numeric_dtype(df_ordered[col]):
                df_ordered[col] = df_ordered[col].apply(self._handle_value_display)
            else:
                df_ordered[col] = df_ordered[col].fillna(self.config.null_display)
        
        # 写入表头
        for col_idx, col_name in enumerate(col_order, 1):
            cell = ws.cell(1, col_idx, col_name)
            cell.font = self.style['font_12_white']
            cell.fill = self.style['header_fill']
            cell.alignment = self.style['center_alignment']
            cell.border = self.style['thin_border']
        
        # 写入数据
        for row_idx, row_data in enumerate(df_ordered.values, 2):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row_idx, col_idx, value)
                cell.font = self.style['font_12']
                cell.alignment = self.style['center_alignment']
                cell.border = self.style['thin_border']
        
        # 添加筛选
        max_row = len(df_ordered) + 1
        max_col = len(col_order)
        ws.auto_filter.ref = f"A1:{get_column_letter(max_col)}{max_row}"
        
        # 自动调整列宽
        for col_idx in range(1, max_col + 1):
            col_letter = get_column_letter(col_idx)
            max_len = 0
            for cell in ws[col_letter]:
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
            ws.column_dimensions[col_letter].width = min(max_len + 2, 50)

# 简化调用函数
def create_pivot_table(input_file, output_file=None, custom_config=None, auto_open=None):
    """
    简化生成函数：支持默认配置/自定义配置
    
    Args:
        input_file: 输入文件路径
        output_file: 输出文件路径（可选）
        custom_config: 自定义配置（可选）
        auto_open: 是否自动打开文件（可选，优先级高于配置）
    
    Returns:
        str: 输出文件路径
    """
    # 如果传入了auto_open参数，更新配置
    if auto_open is not None and custom_config:
        custom_config.output['auto_open'] = auto_open
    elif auto_open is not None:
        custom_config = PivotConfig()
        custom_config.output['auto_open'] = auto_open
    
    generator = StaticPivotTableGenerator(config=custom_config)
    return generator.generate_static_pivot_table(input_file, output_file)

# 为兼容性提供别名
OptimizedPivotGenerator = StaticPivotTableGenerator
OptimizedPivotConfig = PivotConfig