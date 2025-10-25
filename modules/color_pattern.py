"""
颜色图案提取模块 (color_pattern.py)
==================================

功能说明：
- 商品信息智能解析系统的颜色和图案提取模块
- 从文本中智能分离颜色和图案信息
- 支持括号识别和规则合并功能

主要功能：
1. 括号识别：识别文本中的括号内容作为图案
2. 颜色提取：提取括号前的文本作为颜色
3. 规则合并：应用颜色和图案的合并规则
4. 错误处理：完善的异常捕获和错误记录

维护说明：
- 添加新的颜色规则时，更新COLOR_RULES字典
- 添加新的图案规则时，更新PATTERN_RULES字典
- 修改提取逻辑时，确保不影响现有功能
"""

import pandas as pd
import re
import logging
from typing import Tuple

# 颜色合并规则字典
# 格式：{"原始颜色文本": "合并后颜色文本"}
# 用于标准化颜色名称，统一同义词
COLOR_RULES = {
    "粉东西红": "粉23色",
    "俄罗斯色": "额色",
    # 可以继续添加更多颜色合并规则
}

# 图案合并规则字典
# 格式：{"原始图案文本": "合并后图案文本"}
# 用于标准化图案名称，统一同义词
PATTERN_RULES = {
    "大大大kl": "5132大幅度",
    # 可以继续添加更多图案合并规则
}

def extract_pattern(text: str) -> str:
    """
    提取图案内容
    
    功能：
    - 从文本中提取括号内的图案内容
    - 支持中文和英文括号识别
    - 返回清理后的图案文本
    
    参数：
    - text: str，输入文本
    
    返回值：
    - str: 提取的图案内容，如果没有括号则返回空字符串
    """
    # 提取括号内的图案：支持中文括号()和英文括号（）
    pattern_match = re.search(r'[\(（]([^\)）]+)[\)）]', text)
    if pattern_match:
        return pattern_match.group(1).strip()
    
    # 如果没有括号，返回空字符串
    return ""

def extract_color_and_pattern(text: str) -> Tuple[str, str]:
    """
    按照规则提取颜色和图案
    
    功能：
    - 从文本中智能分离颜色和图案信息
    - 支持有括号和无括号两种情况
    - 提供默认值处理空文本和无效输入
    
    处理逻辑：
    1. 有括号情况：括号前为颜色，括号内为图案
    2. 无括号情况：整个文本为颜色，图案为"无图案"
    
    参数：
    - text: str，输入文本
    
    返回值：
    - Tuple[str, str]: (颜色, 图案)
    """
    # 输入验证：检查文本是否有效
    if not text or not isinstance(text, str) or not text.strip():
        return "无颜色", "无图案"
    
    text = text.strip()
    
    # 检查文本中是否有括号
    bracket_match = re.search(r'[\(（]', text)
    if bracket_match:
        # 有括号情况：提取括号内容为图案，剩余文本为颜色
        color = text[:bracket_match.start()].strip()
        pattern_text = text[bracket_match.start():]
        pattern = extract_pattern(pattern_text)
        
        # 无颜色时返回"无颜色"
        if not color:
            color = "无颜色"
        # 无图案时返回"无图案"
        if not pattern:
            pattern = "无图案"
            
        return color, pattern

    # 无括号情况：直接提取整个文本为颜色
    color = text
    pattern = "无图案"  # 无括号时图案为"无图案"
    
    # 无颜色时返回"无颜色"
    if not color:
        color = "无颜色"
    
    return color, pattern

def apply_rules(color: str, pattern: str) -> Tuple[str, str]:
    """
    应用颜色/图案合并规则
    
    功能：
    - 根据预定义的规则合并颜色和图案名称
    - 排除"无颜色"和"无图案"标识，避免误合并
    - 返回标准化后的颜色和图案文本
    
    参数：
    - color: str，原始颜色文本
    - pattern: str，原始图案文本
    
    返回值：
    - Tuple[str, str]: (合并后的颜色, 合并后的图案)
    """
    # 颜色合并（排除"无颜色"标识）
    if color and color != "无颜色" and color in COLOR_RULES:
        color = COLOR_RULES[color]
    # 图案合并（排除"无图案"标识）
    if pattern and pattern != "无图案" and pattern in PATTERN_RULES:
        pattern = PATTERN_RULES[pattern]
    return color, pattern

def extract_color_pattern(df, error_handler):
    """
    颜色图案提取主函数
    
    功能：
    - 从DataFrame中提取颜色和图案信息
    - 逐行处理前段字段文本
    - 提供完整的错误处理和日志记录
    
    处理流程：
    1. 初始化颜色和图案列 → 2. 逐行提取 → 3. 应用合并规则 → 4. 保存结果
    
    参数：
    - df: pd.DataFrame，输入数据（应包含前段字段列）
    - error_handler: ErrorAggregator，错误处理器
    
    返回值：
    - pd.DataFrame: 包含颜色和图案提取结果的DataFrame
    """
    # 1. 初始化颜色和图案列
    df['颜色'] = ''
    df['图案'] = ''
    
    # 2. 逐行处理数据
    for idx, row in df.iterrows():
        orig_row = int(row['原始行号'])  # 确保orig_row是整数类型
        text = row['前段字段'] if '前段字段' in df.columns else ''
        
        try:
            # 提取颜色和图案
            color, pattern = extract_color_and_pattern(text)
            
            # 应用合并规则
            color, pattern = apply_rules(color, pattern)
            
            # 保存结果
            df.at[idx, '颜色'] = color if color else ""
            df.at[idx, '图案'] = pattern if pattern else ""
                    
        except Exception as e:
            # 记录提取失败的错误信息
            error_handler.log("ColorPattern", orig_row, f"提取失败: {str(e)}")
            df.at[idx, '颜色'] = '解析错误'
            df.at[idx, '图案'] = '解析错误'
    
    # 3. 记录处理完成信息
    logging.info(f"颜色图案提取完成")
    return df