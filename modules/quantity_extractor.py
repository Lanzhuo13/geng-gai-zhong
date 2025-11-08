"""
数量提取模块 (quantity_extractor.py)
==================================

功能说明：
- 商品信息智能解析系统的数量提取核心模块
- 支持从独立列和规格文本中智能提取商品数量
- 采用优先级策略：独立列优先，规格文本备用

主要功能：
1. 智能数量列查找：自动识别包含数量信息的列
2. 规格文本解析：从宝贝规格中提取数量信息
3. 冲突检测与处理：处理独立列与规格文本的数量冲突
4. 灵活配置：支持自定义分隔符和提取策略

维护说明：
- 修改提取策略时，更新QuantityConfig类的配置
- 添加新的分隔符时，使用register_quantity_separators函数
- 错误处理通过ErrorAggregator统一管理
"""

import pandas as pd
import numpy as np
import re
import logging
from typing import List, Tuple, Optional
from modules.error_handler import ErrorAggregator

class QuantityExtractionError(Exception):
    """
    自定义数量提取异常类
    
    功能：
    - 专门用于数量提取过程中的异常处理
    - 提供更精确的错误信息定位
    
    使用场景：
    - 数量提取失败时抛出
    - 数据格式不符合预期时抛出
    """
    pass

# 全局配置中心
class QuantityConfig:
    """
    数量提取配置类
    
    配置项说明：
    - PRIORITY: 提取优先级策略，可选"independent"（独立列优先）或"spec"（规格文本优先）
    - ALLOW_CONFLICT: 是否允许数量冲突，True表示允许冲突并记录
    - LOG_CONFLICTS: 是否记录冲突日志，True表示记录冲突详情
    - SKIP_IF_NO_QUANTITY_COL: 是否在没有数量列时跳过检查，True表示跳过
    """
    PRIORITY = "independent"  # 可选值: "independent"（独立列优先）或 "spec"（规格文本优先）
    ALLOW_CONFLICT = True     # 是否允许数量冲突
    LOG_CONFLICTS = True      # 是否记录冲突日志
    SKIP_IF_NO_QUANTITY_COL = True  # 是否在没有数量列时跳过检查

# 全局分隔符配置
BASE_SEPARATORS: List[str] = [':', '*']  # 基础分隔符列表
EXTENDED_SEPARATORS: List[str] = []      # 扩展分隔符列表

def register_quantity_separators(new_separators: List[str]) -> None:
    """
    注册新的数量分隔符
    
    参数：
    - new_separators: List[str]，新的分隔符列表
    
    功能：
    - 将新的分隔符添加到全局扩展分隔符列表中
    - 自动去重，保留唯一值
    """
    global EXTENDED_SEPARATORS
    # 去重并保留唯一值
    EXTENDED_SEPARATORS = list(set(EXTENDED_SEPARATORS + new_separators))

def extract_qty_from_spec(spec_text: str) -> Tuple[Optional[float], str, Optional[str]]:
    """
    从规格文本中提取数量（增强版）
    
    功能：
    - 从规格文本末尾提取数量信息
    - 支持多种分隔符和空格变体
    - 返回提取的数量、清理后的文本和使用的分隔符
    
    参数：
    - spec_text: str，规格文本
    
    返回值：
    - Tuple[Optional[float], str, Optional[str]]: (提取的数量, 清理后的规格文本, 使用的分隔符)
    """
    if pd.isna(spec_text) or not isinstance(spec_text, str):
        return None, spec_text, None
    
    # 合并所有分隔符
    all_seps = BASE_SEPARATORS + EXTENDED_SEPARATORS
    
    # 从后向前查找第一个分隔符（包括空格变体）
    found_index = -1
    found_sep = None
    
    # 统一处理所有分隔符
    for sep in all_seps:
        # 生成所有可能的变体：无空格、前空格、后空格、前后空格
        variants = [
            sep,                 # 无空格
            f" {sep}",           # 前空格
            f"{sep} ",           # 后空格
            f" {sep} "           # 前后空格
        ]
        
        # 检查所有变体
        for variant in variants:
            index = spec_text.rfind(variant)
            if index > found_index:
                found_index = index
                found_sep = variant
    
    # 未找到分隔符
    if found_index == -1:
        return None, spec_text, None
    
    # 计算数字部分起始位置
    num_start = found_index + len(found_sep)
    
    # 提取数字部分
    num_part = spec_text[num_start:].strip()
    num_match = re.search(r'^\d+(\.\d+)?', num_part)  # 支持整数和小数
    
    if num_match:
        quantity = float(num_match.group(0))
        # 移除分隔符和数量值
        clean_text = spec_text[:found_index].strip()
        return quantity, clean_text, found_sep.strip() if found_sep else None
    
    return None, spec_text, found_sep.strip() if found_sep else None

def find_quantity_column(df: pd.DataFrame, error_handler: ErrorAggregator) -> str:
    """
    智能查找数量列
    
    功能：
    - 自动识别包含数量信息的列
    - 支持主列和次级候选列的查找
    - 处理多个候选列的情况
    
    参数：
    - df: pd.DataFrame，输入数据
    - error_handler: ErrorAggregator，错误处理器
    
    返回值：
    - str: 找到的数量列名，如果未找到则返回空字符串
    """
    # 主列检查 - 优先查找标准"数量"列
    primary_col = "数量"
    if primary_col in df.columns:
        return primary_col
    
    # 次级候选列名 - 常见的数量相关列名
    secondary_columns = ["件数", "宝贝数量", "商品数量", "库存", "销量", "订单数量", "单品数量", "合计数量"]
    
    # 查找匹配的次级列
    matched_cols = [col for col in secondary_columns if col in df.columns]
    
    if len(matched_cols) > 1:
        # 发现多个候选列，记录警告并选择第一个
        error_handler.log("QuantityExtractor", 0, f"发现多个候选数量列: {matched_cols}")
        # 选择第一个匹配的列
        return matched_cols[0]
    elif len(matched_cols) == 1:
        # 找到一个匹配的列
        return matched_cols[0]
    else:
        # 未找到任何数量列
        error_handler.log("QuantityExtractor", 0, "未找到有效数量列")
        return ""  # 返回空字符串表示未找到

def extract_quantities(df: pd.DataFrame, error_handler: ErrorAggregator) -> pd.DataFrame:
    """
    智能数量提取核心函数
    
    功能：
    - 实现智能数量提取策略，支持独立列和规格文本双重提取
    - 采用优先级策略：独立列优先，规格文本备用
    - 自动处理数量冲突和空值情况
    
    实现策略：
    a. 若数量从独立列提取，则保留原始宝贝规格内容
    b. 若独立列不存在或独立列为空值时，则从宝贝规格列的末尾通过分隔符号提取数量，
       同时把代码中数量提取时的分割符号和数量从宝贝规格中移除
    
    参数：
    - df: pd.DataFrame，输入数据（应包含宝贝规格列）
    - error_handler: ErrorAggregator，错误处理器
    
    返回值：
    - pd.DataFrame: 包含提取数量和相关信息的DataFrame
    """
    # 1. 注册自定义分隔符
    # 添加额外的分隔符支持，增强数量提取能力
    register_quantity_separators(["/", "#"])
    
    # 2. 备份原始规格文本
    # 保留原始数据用于错误追踪和调试
    df['原始宝贝规格'] = df['宝贝规格'].copy()
    
    # 3. 查找数量列
    # 智能识别包含数量信息的列
    quantity_col = find_quantity_column(df, error_handler)
    
    # 检查是否需要跳过数量提取（当没有数量列且配置为跳过时）
    if not quantity_col and QuantityConfig.SKIP_IF_NO_QUANTITY_COL:
        # 跳过数量提取，直接返回原始数据
        df['数量'] = None
        df['提取方式'] = "跳过检查"
        error_handler.log("QuantityExtractor", 0, "未找到数量列，跳过数量提取检查")
        return df
    
    # === 核心处理逻辑 ===
    # 4. 从独立列提取数量（优先策略）
    # 优先使用独立列中的数量信息
    if quantity_col and quantity_col in df.columns:
        # 将独立列转换为数值类型，非数值转为NaN
        df['独立列数量'] = pd.to_numeric(df[quantity_col], errors='coerce')
    else:
        # 未找到独立列，设为None
        df['独立列数量'] = None
    
    # 5. 初始化最终数量为独立列数量
    # 默认使用独立列的数量值
    df['数量'] = df['独立列数量']
    
    # 6. 从规格文本提取数量（条件性备用策略）
    # 当独立列数量为空时，从规格文本中提取
    if '宝贝规格' in df.columns:
        # 应用提取函数到每个规格文本
        extraction_results = df['宝贝规格'].apply(extract_qty_from_spec)
        # 将提取结果拆分为三个独立的列
        df[['规格提取数量', '清理后规格', '使用分隔符']] = pd.DataFrame(
            extraction_results.tolist(), index=df.index
        )
        
        # 7. 条件性使用规格提取数量
        # 只有当独立列数量为空时才使用规格提取数量
        mask = df['独立列数量'].isna()
        df.loc[mask, '数量'] = df.loc[mask, '规格提取数量']
        
        # 8. 更新规格文本
        # 当从规格提取数量时，移除分隔符和数量部分
        df.loc[mask, '宝贝规格'] = df.loc[mask, '清理后规格']
        
        # 9. 记录提取方式
        # 标记每条记录的数量来源，便于调试和分析
        df['提取方式'] = "独立列"
        df.loc[mask, '提取方式'] = "规格文本"
    
    # 10. 冲突检测（如果配置允许）
    # 检测独立列和规格文本提取的数量是否一致
    if QuantityConfig.ALLOW_CONFLICT and '宝贝规格' in df.columns:
        # 创建冲突掩码：两个数量都存在且不相等
        conflict_mask = (
            df['规格提取数量'].notna() & 
            df['独立列数量'].notna() &
            (df['规格提取数量'] != df['独立列数量'])
        )
        df['数量冲突'] = conflict_mask
        
        # 记录冲突详情（如果配置允许）
        if QuantityConfig.LOG_CONFLICTS:
            # 创建冲突详情列，记录具体的冲突数值
            df['冲突详情'] = np.where(
                conflict_mask,
                f"规格提取值:{df['规格提取数量']} vs 独立列值:{df['独立列数量']}",
                ""
            )
            
            # 记录冲突到错误处理器
            for idx, row in df[conflict_mask].iterrows():
                orig_row = int(row['原始行号'])  # 确保orig_row是整数类型
                error_handler.log("QuantityExtractor", orig_row, 
                               f"数量冲突: 规格提取值:{row['规格提取数量']} vs 独立列值:{row['独立列数量']}")
    
    # 11. 统一设置数字格式
    # 确保所有数量值都是数值类型，统一格式便于后续处理
    df['数量'] = pd.to_numeric(df['数量'], errors='coerce')
    
    # 12. 空值处理：保留NaN，不强制填充0
    # 只在确实无法提取数量时保留空值，避免错误汇总
    # df['数量'] = df['数量'].fillna(0)  # 注释掉强制填充0的逻辑
    
    # 12. 记录提取结果统计
    # 统计各种提取方式的数量，便于调试和监控
    extracted_count = df['数量'].notna().sum()
    independent_count = (df['提取方式'] == "独立列").sum()
    spec_count = (df['提取方式'] == "规格文本").sum()
    
    logging.info(f"数量提取完成: 共提取{extracted_count}条记录")
    logging.info(f"独立列提取: {independent_count}条, 规格文本提取: {spec_count}条")
    
    # 13. 冲突统计（如果配置允许）
    if QuantityConfig.ALLOW_CONFLICT and '数量冲突' in df.columns:
        conflict_count = df['数量冲突'].sum()
        if conflict_count > 0:
            logging.warning(f"发现{conflict_count}条数量冲突记录")
    
    return df

def extract_quantities_inplace(df: pd.DataFrame, error_handler: ErrorAggregator) -> None:
    """
    智能数量提取原地操作函数（内存优化版本）
    
    功能：
    - 在原始DataFrame上直接进行数量提取操作
    - 减少内存占用，避免创建新的DataFrame副本
    - 优化处理性能，支持原地列操作
    
    参数：
    - df: pd.DataFrame，输入数据（将被原地修改）
    - error_handler: ErrorAggregator，错误处理器
    
    返回值：
    - None: 原地修改输入DataFrame
    """
    try:
        # 1. 查找数量列
        qty_col = find_quantity_column(df, error_handler)
        
        # 2. 初始化数量相关列（原地操作）
        df['数量'] = None
        df['提取方式'] = None
        df['数量冲突'] = False
        
        # 3. 从独立列提取数量（如果存在）
        if qty_col and qty_col in df.columns:
            # 原地赋值，避免创建新Series
            df['数量'] = df[qty_col].copy()
            df['提取方式'] = "独立列"
        
        # 4. 从规格文本提取数量（补充提取）
        if '宝贝规格' in df.columns:
            for idx, row in df.iterrows():
                orig_row = int(row['原始行号'])
                spec_text = str(row['宝贝规格']) if pd.notna(row['宝贝规格']) else ""
                
                # 如果独立列数量为空，尝试从规格文本提取
                if pd.isna(df.at[idx, '数量']) or df.at[idx, '数量'] == "":
                    qty_from_spec = extract_qty_from_spec(spec_text)
                    if qty_from_spec is not None:
                        df.at[idx, '数量'] = qty_from_spec
                        df.at[idx, '提取方式'] = "规格文本"
        
        # 5. 统计处理结果
        extracted_count = df['数量'].notna().sum()
        independent_count = (df['提取方式'] == "独立列").sum()
        spec_count = (df['提取方式'] == "规格文本").sum()
        
        logging.info(f"原地数量提取完成: 共提取{extracted_count}条记录")
        logging.info(f"独立列提取: {independent_count}条, 规格文本提取: {spec_count}条")
        
    except Exception as e:
        error_handler.log("QuantityExtractor", 0, f"原地数量提取失败: {str(e)}")
        raise