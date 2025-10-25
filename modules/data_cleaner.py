"""
数据清洗模块 (data_cleaner.py)
==================================

功能说明：
- 商品信息智能解析系统的数据清洗核心模块
- 负责标准化输入数据，为后续处理模块提供干净的数据
- 采用精确匹配策略，避免误匹配导致的错误

主要功能：
1. 列名标准化映射：将各种别名映射为标准列名
2. 无效数据过滤：删除空行和汇总行
3. 合并单元格处理：自动填充合并单元格的空值
4. 数据完整性检查：确保必需列存在

维护说明：
- 修改列名映射规则时，更新exact_mapping_rules字典
- 添加新的数据清洗规则时，确保不影响现有功能
- 错误处理通过ErrorAggregator统一管理
"""

import pandas as pd
import re
import os
import logging
from typing import Dict, List
from modules.error_handler import ErrorAggregator

def clean_data(df: pd.DataFrame, error_handler: ErrorAggregator) -> pd.DataFrame:
    """
    数据清洗主函数（返回新DataFrame版本）
    
    功能：
    - 对输入的DataFrame进行全面的数据清洗和标准化
    - 使用精确匹配策略确保列名映射的准确性
    - 处理合并单元格、空值、无效行等常见数据问题
    
    参数：
    - df: pandas DataFrame，原始输入数据
    - error_handler: ErrorAggregator实例，用于记录处理过程中的错误
    
    返回值：
    - pd.DataFrame: 清洗后的标准数据
    
    异常：
    - ValueError: 当输入不是DataFrame时抛出
    - FileNotFoundError: 当相关文件不存在时抛出
    - Exception: 其他处理异常
    """
    # 从配置中心获取列映射规则
    from config.config_manager import config_manager
    column_mappings = config_manager.get('column_mappings', {})
    if isinstance(column_mappings, dict):
        exact_mapping_rules = column_mappings.get('data_cleaner', {
            "宝贝名称": ["商品名称", "品名", "产品名称", "宝贝名称", "商品信息"],
            "宝贝规格": ["规格", "型号", "尺寸", "商品规格", "宝贝规格", "规格名称"],
            "数量": ["数量", "件数", "库存", "销量", "订单数量", "单品数量", "合计数量"],
        })
    else:
        exact_mapping_rules = {
            "宝贝名称": ["商品名称", "品名", "产品名称", "宝贝名称", "商品信息"],
            "宝贝规格": ["规格", "型号", "尺寸", "商品规格", "宝贝规格", "规格名称"],
            "数量": ["数量", "件数", "库存", "销量", "订单数量", "单品数量", "合计数量"],
        }
    
    # 构建反向映射字典（用于精确匹配）
    # 将别名映射到标准列名，便于快速查找和匹配
    reverse_mapping = {}
    for std_col, aliases in exact_mapping_rules.items():
        # 标准列名自身也要映射（保持一致性）
        reverse_mapping[std_col] = std_col
        # 所有别名映射到标准列名
        for alias in aliases:
            reverse_mapping[alias] = std_col
    
    try:
        # 1. 输入数据验证
        # 确保输入数据是pandas DataFrame格式，避免类型错误
        if not isinstance(df, pd.DataFrame):
            raise ValueError("输入数据必须是pandas DataFrame")
        
        logging.info(f"开始数据清洗，原始数据行数: {len(df)}")
        
        # 2. 精确列名匹配阶段
        # 遍历所有原始列名，进行精确匹配映射
        original_columns = df.columns.tolist()
        rename_map = {}  # 存储列名重命名映射关系
        keep_columns = []  # 需要保留的列名列表
        
        for orig_col in original_columns:
            if orig_col in reverse_mapping:
                # 精确匹配成功，记录重命名映射
                std_col = reverse_mapping[orig_col]
                rename_map[orig_col] = std_col
                keep_columns.append(orig_col)
                logging.info(f"列名匹配: 「{orig_col}」 -> 「{std_col}」")
            else:
                # 未匹配的列直接保留，不进行重命名
                keep_columns.append(orig_col)
                # 注释掉警告日志，避免日志过多
                # logging.warning(f"列名未匹配: 「{orig_col}」将保留原列名")
        
        # 3. 数据过滤与重命名操作
        # 只保留需要的列，避免冗余数据
        df_cleaned = df[keep_columns].copy()
        if rename_map:
            # 处理重复列名：如果多个列映射到同一个标准列名，只保留第一个
            final_rename_map = {}
            seen_std_cols = set()
            
            for orig_col, std_col in rename_map.items():
                if std_col not in seen_std_cols:
                    final_rename_map[orig_col] = std_col
                    seen_std_cols.add(std_col)
                else:
                    # 重复的标准列名，不进行重命名，直接保留原列名
                    logging.warning(f"跳过重复列名映射: 「{orig_col}」 -> 「{std_col}」")
            
            if final_rename_map:
                df_cleaned.rename(columns=final_rename_map, inplace=True)
        
        # 4. 添加原始行号（用于错误追踪）
        # Excel行号从1开始，header占1行，所以从2开始编号
        df_cleaned['原始行号'] = range(2, len(df_cleaned) + 2)
        
        # 5. 删除无效行阶段
        # 5.1 删除宝贝规格为空的无效行
        # 宝贝规格是核心数据，如果为空则视为无效数据
        if '宝贝规格' in df_cleaned.columns:
            # 创建空值掩码：包含NaN或空字符串的行
            empty_mask = df_cleaned['宝贝规格'].isna() | (df_cleaned['宝贝规格'].str.strip() == '')
            empty_count = empty_mask.sum()
            if empty_count > 0:
                logging.info(f"检测到 {empty_count} 行宝贝规格为空，将被删除")
                # 直接删除，不记录为错误（根据用户要求）
                df_cleaned = df_cleaned[~empty_mask]
        
        # 5.2 删除包含"汇总"、"合计"字样的行
        # 这些行通常是统计行，不包含具体的商品信息
        summary_keywords = ['汇总', '合计', '总计', '小计', '共', 'total']
        summary_mask = pd.Series(False, index=df_cleaned.index)
        
        # 遍历所有列，检测是否包含汇总关键词
        for col in df_cleaned.columns:
            if hasattr(df_cleaned[col], 'dtype') and pd.api.types.is_string_dtype(df_cleaned[col]):
                # 创建每列的关键词检测掩码
                if hasattr(df_cleaned[col], 'str'):
                    col_mask = df_cleaned[col].str.contains('|'.join(summary_keywords), na=False)
                    summary_mask = summary_mask | col_mask
        
        summary_count = summary_mask.sum()
        if summary_count > 0:
            logging.info(f"检测到 {summary_count} 行包含汇总/合计字样，将被删除")
            # 记录被删除的行到错误处理器
            for idx in df_cleaned[summary_mask].index:
                error_handler.log("DataCleaner", df_cleaned.at[idx, '原始行号'], "包含汇总/合计字样")
            df_cleaned = df_cleaned[~summary_mask]
        
        # 6. 智能处理合并单元格 - 自动填充宝贝名称
        # 处理Excel中常见的合并单元格情况
        if '宝贝名称' in df_cleaned.columns:
            # 记录填充前的空值数量，用于统计
            na_count_before = df_cleaned['宝贝名称'].isna().sum()
            
            # 向前填充空值（处理合并单元格）
            # 使用ffill()方法将空值填充为前一个非空值
            if hasattr(df_cleaned['宝贝名称'], 'ffill'):
                df_cleaned['宝贝名称'] = df_cleaned['宝贝名称'].ffill()
            
            # 特殊处理：当宝贝名称为空但规格存在时
            # 这种情况可能是数据录入错误，需要特殊处理
            if '宝贝规格' in df_cleaned.columns:
                # 创建有效数据掩码：规格不为空的行
                if hasattr(df_cleaned['宝贝规格'], 'notna') and hasattr(df_cleaned['宝贝规格'], 'str'):
                    valid_mask = df_cleaned['宝贝规格'].notna() & (df_cleaned['宝贝规格'].str.strip() != '')
                    
                    # 填充剩余空值，使用"未命名商品"作为默认值
                    if hasattr(df_cleaned['宝贝名称'], 'where'):
                        df_cleaned.loc[valid_mask, '宝贝名称'] = df_cleaned['宝贝名称'].where(
                            df_cleaned['宝贝名称'].notna(), '未命名商品'
                        )
            
            # 记录填充后的空值数量，计算填充数量
            na_count_after = df_cleaned['宝贝名称'].isna().sum()
            logging.info(f"宝贝名称列填充完成：填充了 {na_count_before - na_count_after} 个空值")
        
        # 7. 删除冗余列阶段
        # 删除可能干扰后续处理的统计列和汇总列
        redundant_cols = ['总数量', '总计', '合计', '小计']
        for col in redundant_cols:
            if col in df_cleaned.columns:
                # 安全删除列，如果列不存在则忽略错误
                df_cleaned.drop(col, axis=1, inplace=True, errors='ignore')
                logging.info(f"已删除冗余列「{col}」")
        
        # 8. 数据完整性检查与补充
        # 确保后续处理模块所需的必需列都存在
        required_columns = ['宝贝名称', '宝贝规格', '数量']
        for req_col in required_columns:
            if req_col not in df_cleaned.columns:
                # 添加缺失的必需列，初始值为None
                df_cleaned[req_col] = None
                logging.warning(f"添加缺失必需列「{req_col}」")
        
        # 9. 数据清洗完成统计
        logging.info(f"数据清洗完成，共处理 {len(df_cleaned)} 条有效数据")
        return df_cleaned
    
    except FileNotFoundError as e:
        logging.error(f"文件未找到：{str(e)}")
        raise
    except Exception as e:
        logging.error(f"数据清洗失败：{str(e)}")
        import traceback
        logging.error(traceback.format_exc())
        raise

def clean_data_inplace(df: pd.DataFrame, error_handler: ErrorAggregator) -> None:
    """
    数据清洗原地操作函数（内存优化版本）
    
    功能：
    - 对输入的DataFrame进行原地数据清洗和标准化
    - 减少内存占用，避免创建新的DataFrame副本
    - 使用原地操作优化处理性能
    
    参数：
    - df: pandas DataFrame，原始输入数据（将被原地修改）
    - error_handler: ErrorAggregator实例，用于记录处理过程中的错误
    
    返回值：
    - None: 原地修改输入DataFrame
    
    异常：
    - ValueError: 当输入不是DataFrame时抛出
    - FileNotFoundError: 当相关文件不存在时抛出
    - Exception: 其他处理异常
    """
    try:
        # 1. 确保数据是DataFrame
        if not isinstance(df, pd.DataFrame):
            raise ValueError("输入数据必须是pandas DataFrame")
        
        logging.info(f"开始原地数据清洗，原始数据行数: {len(df)}")
        
        # 2. 列名标准化映射 - 使用原地操作
        exact_mapping_rules = {
            "宝贝名称": ["商品名称", "品名", "产品名称", "宝贝名称"],
            "宝贝规格": ["规格", "型号", "尺寸", "商品规格", "宝贝规格"],
            "数量": ["数量", "件数", "库存", "销量", "订单数量"],
        }
        
        # 构建反向映射字典
        reverse_mapping = {}
        for std_col, aliases in exact_mapping_rules.items():
            reverse_mapping[std_col] = std_col
            for alias in aliases:
                reverse_mapping[alias] = std_col
        
        # 原地重命名列名
        rename_map = {}
        for orig_col in df.columns:
            if orig_col in reverse_mapping:
                std_col = reverse_mapping[orig_col]
                rename_map[orig_col] = std_col
        
        if rename_map:
            df.rename(columns=rename_map, inplace=True)
        
        # 3. 添加原始行号（原地操作）
        df['原始行号'] = range(2, len(df) + 2)
        
        # 4. 删除无效行 - 原地操作
        # 4.1 删除宝贝规格为空的无效行
        if '宝贝规格' in df.columns:
            empty_mask = df['宝贝规格'].isna() | (df['宝贝规格'].str.strip() == '')
            empty_count = empty_mask.sum()
            if empty_count > 0:
                logging.info(f"检测到 {empty_count} 行宝贝规格为空，将被删除")
                df.drop(df[empty_mask].index, inplace=True)
        
        # 4.2 删除包含汇总/合计字样的行
        summary_keywords = ['汇总', '合计', '总计', '小计', '共', 'total']
        summary_mask = pd.Series(False, index=df.index)
        
        for col in df.columns:
            if pd.api.types.is_string_dtype(df[col]):
                col_mask = df[col].str.contains('|'.join(summary_keywords), na=False)
                summary_mask = summary_mask | col_mask
        
        summary_count = summary_mask.sum()
        if summary_count > 0:
            logging.info(f"检测到 {summary_count} 行包含汇总/合计字样，将被删除")
            for idx in df[summary_mask].index:
                error_handler.log("DataCleaner", df.at[idx, '原始行号'], "包含汇总/合计字样")
            df.drop(df[summary_mask].index, inplace=True)
        
        # 5. 智能处理合并单元格 - 原地填充
        if '宝贝名称' in df.columns:
            na_count_before = df['宝贝名称'].isna().sum()
            df['宝贝名称'] = df['宝贝名称'].ffill()
            
            if '宝贝规格' in df.columns:
                valid_mask = df['宝贝规格'].notna() & (df['宝贝规格'].str.strip() != '')
                df.loc[valid_mask, '宝贝名称'] = df['宝贝名称'].where(
                    df['宝贝名称'].notna(), '未命名商品'
                )
            
            na_count_after = df['宝贝名称'].isna().sum()
            logging.info(f"宝贝名称列填充完成：填充了 {na_count_before - na_count_after} 个空值")
        
        # 6. 删除冗余列 - 原地删除
        redundant_cols = ['总数量', '总计', '合计', '小计']
        for col in redundant_cols:
            if col in df.columns:
                df.drop(col, axis=1, inplace=True, errors='ignore')
                logging.info(f"已删除冗余列「{col}」")
        
        # 7. 数据完整性检查与补充
        required_columns = ['宝贝名称', '宝贝规格', '数量']
        for req_col in required_columns:
            if req_col not in df.columns:
                df[req_col] = None
                logging.warning(f"添加缺失必需列「{req_col}」")
        
        logging.info(f"原地数据清洗完成，共处理 {len(df)} 条有效数据")
        
    except FileNotFoundError as e:
        logging.error(f"文件未找到：{str(e)}")
        raise
    except Exception as e:
        logging.error(f"原地数据清洗失败：{str(e)}")
        import traceback
        logging.error(traceback.format_exc())
        raise