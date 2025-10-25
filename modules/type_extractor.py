"""
类型提取模块 (type_extractor.py)
==================================

功能说明：
- 商品信息智能解析系统的类型提取核心模块
- 基于关键词组合规则从宝贝名称中识别商品类型
- 支持配置文件加载和默认规则两种模式

主要功能：
1. 关键词组合匹配：使用"+"分隔的关键词组合进行类型识别
2. 优先级排序：长关键词组合优先，字符数多的优先
3. 配置管理：支持JSON配置文件动态加载规则
4. 错误处理：完善的异常捕获和错误记录

维护说明：
- 添加新的类型规则时，更新DEFAULT_TYPE_RULES字典
- 修改匹配策略时，调整match_product_type函数的排序逻辑
- 配置文件路径：config/type_config.json
"""

import pandas as pd
import json
import logging
from typing import Dict

# 从配置中心获取类型规则
from config.config_manager import config_manager

def get_type_rules():
    """获取类型规则，优先使用配置中心，失败时使用默认规则"""
    type_rules_from_config = config_manager.get('type_rules')
    if isinstance(type_rules_from_config, dict):
        # 转换新的配置格式：{"目标类型": ["关键词+类型"]} 到旧的格式：{"关键词+类型": "目标类型"}
        converted_rules = {}
        for target_type, keyword_lists in type_rules_from_config.items():
            if isinstance(keyword_lists, list):
                for keyword_str in keyword_lists:
                    converted_rules[keyword_str] = target_type
            else:
                # 如果配置格式不正确，使用默认规则
                return get_default_type_rules()
        return converted_rules
    else:
        return get_default_type_rules()

def get_default_type_rules():
    """获取默认类型规则（旧格式）"""
    return {
        "无袖+T恤": "无袖T恤",
        "短袖+T恤": "短袖T恤",
        "牛仔+短裤": "牛仔短裤",
        "运动+长裤": "运动长裤",
        "连衣裙+长袖": "长袖连衣裙",
        "连衣裙+短袖": "短袖连衣裙",
        "连衣裙+无袖": "无袖连衣裙",
        "卫衣+连帽": "连帽卫衣",
        "卫衣+圆领": "圆领卫衣",
        "衬衫+长袖": "长袖衬衫",
        "衬衫+短袖": "短袖衬衫",
        "T恤+长袖": "长袖T恤",
        "T恤+短袖": "短袖T恤",
        "T恤+无袖": "无袖T恤",
        "裤子+休闲": "休闲裤",
        "裤子+运动": "运动裤",
        "裤子+牛仔": "牛仔裤",
        "外套+风衣": "风衣外套",
        "外套+夹克": "夹克外套",
        "外套+羽绒": "羽绒外套",
    }

def load_config_from_json(config_file_path: str) -> Dict[str, str]:
    """
    从JSON配置文件加载类型规则
    
    功能：
    - 从指定的JSON文件加载类型匹配规则
    - 支持动态配置更新，无需修改代码
    - 提供错误处理，加载失败时使用默认规则
    
    参数：
    - config_file_path: str，配置文件路径
    
    返回值：
    - Dict[str, str]: 类型规则字典，格式为{"关键词组合": "目标类型"}
    """
    try:
        with open(config_file_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        return config_data.get('type_rules', {})
    except Exception as e:
        logging.warning(f"加载配置失败：{str(e)}，使用默认规则")
        return {}

def match_product_type(product_name: str, type_rules: Dict[str, str]) -> str:
    """
    根据宝贝名称匹配产品类型
    
    功能：
    - 使用关键词组合规则匹配宝贝名称中的类型信息
    - 采用优先级策略：长组合优先，字符数多的优先
    - 支持多关键词组合匹配，要求所有关键词都出现在名称中
    
    匹配策略：
    1. 规则优先级：关键词组合长度（长优先）→ 关键词总字符数（多优先）
    2. 匹配条件：要求所有关键词都出现在宝贝名称中
    3. 返回规则：匹配成功返回目标类型，否则返回"未知类型"
    
    参数：
    - product_name: str，宝贝名称文本
    - type_rules: Dict[str, str]，类型规则字典
    
    返回值：
    - str: 匹配的产品类型，如"短袖T恤"、"未知类型"等
    """
    # 输入验证：检查宝贝名称和规则是否有效
    if not product_name or not isinstance(product_name, str) or not type_rules:
        return "未知类型"

    # 规则优先级排序
    # 第一优先级：关键词组合长度（组合中的关键词数量）
    # 第二优先级：关键词总字符数（字符数多的优先）
    sorted_rules = sorted(
        type_rules.items(),
        key=lambda x: (len(x[0].split('+')), sum(len(kw) for kw in x[0].split('+'))),
        reverse=True
    )

    # 遍历规则进行匹配
    for keywords_str, target_type in sorted_rules:
        keywords = keywords_str.split('+')
        # 检查所有关键词是否都出现在宝贝名称中
        if all(keyword in product_name for keyword in keywords):
            return target_type

    return "未知类型"

def extract_product_types(df: pd.DataFrame, error_handler) -> pd.DataFrame:
    """
    产品类型提取主函数
    
    功能：
    - 从宝贝名称列提取产品类型信息
    - 支持配置文件动态加载类型规则
    - 提供完整的错误处理和统计功能
    
    处理流程：
    1. 确保类型列存在 → 2. 加载类型规则 → 3. 逐行匹配类型 → 4. 统计结果
    
    参数：
    - df: pd.DataFrame，输入数据（应包含宝贝名称列）
    - error_handler: ErrorAggregator，错误处理器
    
    返回值：
    - pd.DataFrame: 包含类型提取结果的DataFrame
    """
    # 1. 确保有类型列，若无则创建
    if '类型' not in df.columns:
        df['类型'] = ''
    
    # 2. 使用配置中心获取类型规则
    type_rules = get_type_rules()
    logging.info(f"使用配置中心类型规则，共 {len(type_rules)} 条规则")
    
    # 3. 逐行处理数据，提取类型信息
    for idx, row in df.iterrows():
        orig_row = int(row['原始行号'])  # 确保orig_row是整数类型
        product_name = str(row['宝贝名称']).strip() if pd.notna(row['宝贝名称']) else ""
        
        try:
            # 调用类型识别函数进行类型匹配
            product_type = match_product_type(product_name, type_rules)
            
            # 保存提取结果到类型列
            df.at[idx, '类型'] = product_type
            
        except Exception as e:
            # 记录提取失败的错误信息
            error_handler.log("TypeExtractor", orig_row, f"类型提取失败: {str(e)}")
            df.at[idx, '类型'] = '解析错误'
    
    # 4. 统计类型分布，便于调试和监控
    type_counts = df['类型'].value_counts()
    if hasattr(type_counts, 'head'):
        logging.info(f"类型提取完成 - 类型分布: {dict(type_counts.head(10))}")
    else:
        logging.info(f"类型提取完成 - 共处理 {len(df)} 行数据")
    
    return df