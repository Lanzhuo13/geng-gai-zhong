"""
字段分割模块 (field_splitter.py)
==================================

功能说明：
- 商品信息智能解析系统的字段分割核心模块
- 智能分割宝贝规格字段，避免在括号内错误分割
- 支持多种分隔符和备用分割策略

主要功能：
1. 括号智能识别：避免在括号内进行分割
2. 多种分隔符支持：逗号、空格、分号等
3. 备用分割策略：当智能分割失败时使用备用方法
4. 错误处理：完善的异常捕获和分割统计

维护说明：
- 修改分隔符列表时，更新separators变量
- 添加新的分割策略时，确保不影响现有功能
- 测试用例在文件末尾，便于验证分割逻辑
"""

import pandas as pd
import re
import logging
from typing import List, Tuple

def split_outside_parentheses(
    text: str,
    separators: List[str] = [',', ' ']  # 默认分隔符：逗号、空格
) -> Tuple[str, str]:
    """
    智能分割函数：在括号外寻找分隔符进行分割
    
    功能：
    - 智能识别括号内容，避免在括号内进行分割
    - 支持多种分隔符，优先使用括号外的分隔符
    - 返回分割后的前段和后段字段
    
    核心逻辑：
    1. 追踪括号嵌套深度，确保只在括号外分割
    2. 找到首个括号外的有效分隔符进行分割
    3. 清理分割结果，去除多余分隔符
    
    参数：
    - text: str，输入文本
    - separators: List[str]，分隔符列表
    
    返回值：
    - Tuple[str, str]: (前段字段, 后段字段)
    """
    if not text or not isinstance(text, str):
        return "", ""
    
    bracket_depth = 0  # 括号嵌套深度（0表示不在括号内）
    first_valid_sep_pos = -1  # 记录首个有效分隔符位置
    
    # 遍历每个字符，追踪括号状态
    for idx, char in enumerate(text):
        if char == '(':
            bracket_depth += 1  # 进入括号，深度+1
        elif char == ')':
            bracket_depth = max(0, bracket_depth - 1)  # 退出括号，深度-1（防止负数）
        elif bracket_depth == 0 and char in separators:
            first_valid_sep_pos = idx  # 找到括号外的首个分隔符，记录位置并终止遍历
            break
    
    # 未找到有效分隔符，返回原文本和空字符串
    if first_valid_sep_pos == -1:
        return text, ""
    
    # 分割文本并清理首尾多余分隔符
    front_part = text[:first_valid_sep_pos].rstrip(''.join(separators))
    back_part = text[first_valid_sep_pos:].lstrip(''.join(separators))
    
    # 处理分割后为空的极端情况
    if not front_part or not back_part:
        return text, ""
    
    return front_part, back_part

def split_fields(df, error_handler):
    """
    字段分割主函数
    
    功能：
    - 从宝贝规格字段中智能分割前段和后段内容
    - 采用多级分割策略：智能分割 → 常规分割 → 备用分割
    - 提供完整的分割统计和错误处理
    
    分割策略优先级：
    1. 智能分割：优先使用括号外分隔符
    2. 常规分割：按多种分隔符依次尝试
    3. 备用分割：使用空格作为最后手段
    
    参数：
    - df: pd.DataFrame，输入数据（应包含宝贝规格列）
    - error_handler: ErrorAggregator，错误处理器
    
    返回值：
    - pd.DataFrame: 包含前段字段和后段字段的DataFrame
    """
    # 1. 初始化分割结果列
    df['前段字段'] = ''
    df['后段字段'] = ''
    
    # 2. 分隔符配置（可扩展）
    separators = [',', ' ', ';', '、']
    
    # 3. 逐行处理数据
    for idx, row in df.iterrows():
        orig_row = int(row['原始行号'])  # 确保orig_row是整数类型
        spec_text = str(row['宝贝规格']).strip() if pd.notna(row['宝贝规格']) else ""
        
        try:
            # 4. 使用智能分割函数（优先处理括号外分隔符）
            front_part, back_part = split_outside_parentheses(spec_text, separators)
            
            # 5. 如果智能分割未成功（返回原文本），尝试常规分割
            if not back_part:
                # 尝试按多种分隔符分割
                for sep in separators:
                    if sep in spec_text:
                        parts = spec_text.split(sep, 1)  # 只分割第一个分隔符
                        if len(parts) > 1:
                            front_part = parts[0].strip()
                            back_part = parts[1].strip()
                            break
                
                # 6. 如果仍未分割成功，使用空格分割作为最后手段
                if not back_part and ' ' in spec_text:
                    parts = spec_text.split(' ', 1)
                    front_part = parts[0].strip()
                    if len(parts) > 1:
                        back_part = parts[1].strip()
            
            # 7. 保存分割结果
            df.at[idx, '前段字段'] = front_part
            df.at[idx, '后段字段'] = back_part
            
            # 8. 记录分割详情（用于调试）
            if back_part:
                logging.debug(f"行{orig_row}: 成功分割 - 前段: '{front_part}', 后段: '{back_part}'")
            else:
                logging.debug(f"行{orig_row}: 未分割 - 内容: '{front_part}'")
                
        except Exception as e:
            # 9. 错误处理：记录分割失败信息
            error_handler.log("FieldSplitter", orig_row, f"分割失败: {str(e)}")
            # 出错时保留原始文本
            df.at[idx, '前段字段'] = spec_text
            df.at[idx, '后段字段'] = ""
    
    # 10. 统计分割结果
    successful_splits = (df['后段字段'] != "").sum()
    total_records = len(df)
    
    logging.info(f"字段分割完成: 成功分割 {successful_splits}/{total_records} 条记录")
    logging.info(f"分割成功率: {successful_splits/total_records*100:.1f}%")
    
    return df

# 备用分割策略（用于特殊场景）
def alternative_split_strategy(text: str, separators: List[str]) -> Tuple[str, str]:
    """
    备用分割策略：当智能分割失败时使用
    """
    if not text:
        return "", ""
    
    # 尝试从后向前查找分隔符
    for sep in separators:
        if sep in text:
            # 查找最后一个分隔符
            last_sep_pos = text.rfind(sep)
            if last_sep_pos > 0:
                front_part = text[:last_sep_pos].strip()
                back_part = text[last_sep_pos+len(sep):].strip()
                if front_part and back_part:
                    return front_part, back_part
    
    # 如果所有策略都失败，返回原文本
    return text, ""

if __name__ == "__main__":
    # 测试函数
    test_cases = [
        "黑色(卫衣彩虹马) XL(140-160斤) 4",
        "红色, L, 120-140斤",
        "蓝色 M 110-130斤",
        "单一字段",
        "括号内,逗号 (测试,案例) 正常分割"
    ]
    
    for test in test_cases:
        front, back = split_outside_parentheses(test)
        print(f"输入: '{test}'")
        print(f"输出: 前段='{front}', 后段='{back}'")
        print("-" * 50)