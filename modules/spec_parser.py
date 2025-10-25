"""
规格备注解析模块 (spec_parser.py)
==================================

功能说明：
- 商品信息智能解析系统的规格和备注提取模块
- 从后段字段中智能分离规格和备注信息
- 支持多种规格模式和智能分割策略

主要功能：
1. 括号内容处理：优先处理括号内的内容
2. 正则模式匹配：使用预定义的规格模式进行匹配
3. 智能分界识别：基于字符类型和常见模式识别分界点
4. 多级处理策略：从精确到模糊的多级处理逻辑

维护说明：
- 添加新的规格模式时，更新SPEC_PATTERNS列表
- 修改分割逻辑时，确保不影响现有功能
- 测试用例应覆盖各种规格和备注组合
"""

import pandas as pd
import re
import logging
from typing import Tuple

def extract_spec_remark(back_text: str) -> Tuple[str, str]:
    """
    从后段字段提取规格和备注
    
    功能：
    - 智能分离后段字段中的规格和备注信息
    - 采用多级处理策略，从精确到模糊逐步匹配
    - 支持多种规格模式和字符类型识别
    
    处理策略优先级：
    1. 括号内容处理 → 2. 正则模式匹配 → 3. 智能分界识别 → 
    4. 紧密连接处理 → 5. 空格分割
    
    参数：
    - back_text: str，后段字段文本
    
    返回值：
    - Tuple[str, str]: (规格文本, 备注文本)
    """
    if pd.isna(back_text) or not isinstance(back_text, str) or not back_text.strip():
        return "", ""
    
    back_text = back_text.strip()
    
    # 预定义规格正则模式（增强版 - 支持多种规格类型）
    SPEC_PATTERNS = [
        # 中国规格系列
        r'中国码[A-CY]?', r'中国号型[A-CY]', r'中国码',
        # 国际规格系列
        r'欧码\d+', r'美码\d+', r'日码\d+',
        # 通用规格
        r'均码', r'腰围\d+', r'身形[A-Z]?', r'通用码',
        # 标准尺码
        r'[X]{1,3}L', r'\d{2,3}[A-Z]?', 
        r'XL', r'L', r'M', r'S', r'XXL', r'XXXL',
        # 重量规格
        r'\d{2,3}\s?斤', r'\d{2,3}-\d{2,3}\s?斤'
    ]
    
    # 1. 处理括号内容（含空格情况）- 更精确的括号处理
    bracket_pattern = r'^\s*([^\s\(\)]+?)\s*(?:\([^)]*\))\s*(.*)$'
    if match := re.match(bracket_pattern, back_text):
        spec = match.group(1).strip()
        remark = match.group(2).strip() if match.group(2) else ""
        if spec:
            return spec, remark
    
    # 2. 正则优先模式匹配 - 改进模式匹配逻辑
    for pattern in SPEC_PATTERNS:
        regex_pattern = r'^\s*(' + pattern + r')(?:\s+(.*))?$'
        if match := re.match(regex_pattern, back_text, re.IGNORECASE):
            spec = match.group(1).strip()
            remark = match.group(2).strip() if match.group(2) else ""
            if spec:
                return spec, remark
    
    # 3. 智能识别规格和备注的分界点 - 基于字符类型和常见模式
    # 常见规格前缀（增强版）
    common_specs = [
        # 中国规格
        '中国码A', '中国码B', '中国码C', '中国码',
        '中国号型A', '中国号型B', '中国号型C',
        # 国际规格
        '欧码', '美码', '日码',
        # 通用规格
        '均码', '腰围', '身形', '通用码',
        # 标准尺码
        'XL', 'L', 'M', 'S', 'XXL', 'XXXL'
    ]
    
    # 检查文本是否以常见规格开头
    for spec_prefix in common_specs:
        if back_text.startswith(spec_prefix):
            # 如果文本长度等于规格前缀长度，则整个作为规格
            if len(back_text) == len(spec_prefix):
                return spec_prefix, ""
            
            # 检查规格后的字符
            next_char = back_text[len(spec_prefix)]
            
            # 如果规格后是中文或特殊字符，则分割
            if '\u4e00' <= next_char <= '\u9fff' or next_char in ['爪', '韶', '华']:
                spec = spec_prefix
                remark = back_text[len(spec_prefix):].strip()
                return spec, remark
            # 如果规格后是空格，则分割
            elif next_char.isspace():
                parts = back_text.split(maxsplit=1)
                return parts[0], parts[1] if len(parts) > 1 else ""
            # 否则整个作为规格
            else:
                return back_text, ""
    
    # 4. 基于字符类型的分割逻辑
    # 查找从规格到备注的转换点（数字/字母 → 中文）
    for i in range(1, len(back_text)):
        prev_char = back_text[i-1]
        curr_char = back_text[i]
        
        # 如果前一个字符是字母/数字，当前字符是中文，则在此分割
        # 但排除"中国码"这种情况
        if ((prev_char.isalpha() or prev_char.isdigit()) and 
            '\u4e00' <= curr_char <= '\u9fff' and
            not back_text.startswith('中国码')):
            spec = back_text[:i].strip()
            remark = back_text[i:].strip()
            return spec, remark
    
    # 5. 处理紧密连接的规格和备注（如"中国码A修身"）
    # 检查是否包含已知规格但后面紧跟着中文
    for spec_pattern in common_specs:
        if back_text.startswith(spec_pattern) and len(back_text) > len(spec_pattern):
            # 检查规格后的字符是否是中文
            next_char = back_text[len(spec_pattern)]
            if '\u4e00' <= next_char <= '\u9fff':
                spec = spec_pattern
                remark = back_text[len(spec_pattern):].strip()
                return spec, remark
    
    # 6. 最后尝试空格分割
    parts = back_text.strip().split(maxsplit=1)
    if len(parts) == 1:
        return parts[0], ""
    else:
        return parts[0], parts[1]

def parse_specs(df, error_handler):
    """
    规格备注解析主函数
    
    功能：
    - 从DataFrame中提取规格和备注信息
    - 逐行处理后段字段文本
    - 提供完整的错误处理和统计功能
    
    处理流程：
    1. 初始化规格和备注列 → 2. 逐行提取 → 3. 保存结果 → 4. 统计处理结果
    
    参数：
    - df: pd.DataFrame，输入数据（应包含后段字段列）
    - error_handler: ErrorAggregator，错误处理器
    
    返回值：
    - pd.DataFrame: 包含规格和备注提取结果的DataFrame
    """
    # 1. 初始化规格和备注列
    df['规格'] = ''
    df['备注'] = ''
    
    # 2. 逐行处理数据
    for idx, row in df.iterrows():
        orig_row = int(row['原始行号'])  # 确保orig_row是整数类型
        text = row['后段字段'] if '后段字段' in df.columns else ''
        
        try:
            # 3. 使用增强的提取逻辑
            spec, remark = extract_spec_remark(text)
            
            # 4. 保存结果 - 备注为空时返回空字符串
            df.at[idx, '规格'] = spec if spec else ""
            df.at[idx, '备注'] = remark if remark else ""
            
        except Exception as e:
            # 5. 错误处理：记录解析失败信息
            error_handler.log("SpecParser", orig_row, f"解析失败: {str(e)}")
            df.at[idx, '规格'] = '解析错误'
            df.at[idx, '备注'] = '解析错误'
    
    # 6. 统计处理结果
    valid_spec_count = (df['规格'] != '无').sum()
    valid_remark_count = (df['备注'] != '无').sum()
    
    logging.info(f"规格备注解析完成 - 有效规格: {valid_spec_count}, 有效备注: {valid_remark_count}")
    return df