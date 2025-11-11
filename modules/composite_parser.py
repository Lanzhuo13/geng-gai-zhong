"""
复合样本解析模块 (composite_parser.py)
==========================================

专门针对复合样本的特殊数据结构进行优化解析

复合样本特点：
- 多个特征组合在一个字段中
- 复杂的嵌套规格描述
- 非标准化的商品描述格式

主要功能：
1. 智能特征拆分：识别颜色、图案、类型组合
2. 上下文感知解析：考虑中文语义和常见模式
3. 自适应规则匹配：动态调整解析策略

使用说明：
- 优先调用此模块处理复合样本
- 可以与原有模块并行使用
"""

import pandas as pd
import re
import logging
from typing import Dict, List, Tuple, Optional
from modules.error_handler import ErrorAggregator

class CompositeParser:
    """复合样本解析器"""
    
    def __init__(self):
        # 复合特征识别模式
        self.patterns = {
            # 颜色模式：识别单一颜色和复合颜色
            'color': [
                r'(红|蓝|绿|黄|黑|白|灰|紫|粉|橙|棕|金|银|青|咖啡|米|卡其|军绿|藏青|天蓝|玫红|浅|深|亮|暗)',
                r'(\w+色|\w+红|\w+蓝|\w+绿|\w+黄)'
            ],
            # 图案模式
            'pattern': [
                r'(条纹|格子|波点|印花|纯色|渐变色|迷彩|碎花|豹纹|斑马纹|几何|抽象|卡通|字母|数字|LOGO|文字)'
            ],
            # 类型模式（扩展版）
            'type': [
                r'(T恤|卫衣|衬衫|连衣裙|裤子|外套|夹克|羽绒服|毛衣|针织衫|POLO衫|运动服|西装|马甲|背心|吊带|睡衣|内衣|袜子)'
            ],
            # 规格模式
            'spec': [
                r'(S|M|L|XL|XXL|XXXL|\d+X)',  # 尺码
                r'(\d+码|\d+号)',  # 号码
                r'(\d+\.?\d*[cm|毫米|厘米|米|寸|英寸|英尺|磅|公斤|千克|g|kg|ml|L|升|平方米|立方])'  # 尺寸规格
            ]
        }
        
        # 复合特征分隔符
        self.composite_separators = ['+', '&', '和', '与', '加', '带', '配', '伴', '搭']
        
    def parse_composite_features(self, text: str) -> Dict[str, List[str]]:
        """
        解析复合特征文本
        
        Args:
            text: 包含复合特征的文本
            
        Returns:
            分类的特征字典
        """
        if not text or not isinstance(text, str):
            return {}
            
        result = {
            'colors': [],
            'patterns': [],
            'types': [],
            'specs': [],
            'quantities': [],
            'remarks': []
        }
        
        # 1. 提取数量信息
        quantity_match = re.search(r'(\d+)[件|个|套|箱|包|盒|打|双|对|只|条|顶|件套]', text)
        if quantity_match:
            result['quantities'].append(quantity_match.group(1))
        
        # 2. 智能特征拆分
        # 先按复合分隔符拆分
        composite_parts = self._split_by_composite_separators(text)
        
        for part in composite_parts:
            # 在每个部分中识别特征类型
            self._identify_features_in_part(part, result)
        
        # 3. 清理和去重
        for key in result:
            result[key] = list(set([f for f in result[key] if f]))
        
        return result
    
    def _split_by_composite_separators(self, text: str) -> List[str]:
        """
        按复合分隔符拆分文本
        """
        # 构建正则表达式模式
        separator_pattern = '|'.join([re.escape(sep) for sep in self.composite_separators])
        
        if separator_pattern:
            # 使用正向查找确保分隔符前后都有内容
            parts = re.split(f'(?<=\w){separator_pattern}(?=\w)', text)
            return [part.strip() for part in parts if part.strip()]
        else:
            return [text.strip()]
    
    def _identify_features_in_part(self, part: str, result: Dict[str, List[str]]):
        """
        在文本部分中识别特征
        """
        # 颜色识别
        for pattern in self.patterns['color']:
            matches = re.findall(pattern, part)
            result['colors'].extend(matches)
        
        # 图案识别
        for pattern in self.patterns['pattern']:
            matches = re.findall(pattern, part)
            result['patterns'].extend(matches)
        
        # 类型识别
        for pattern in self.patterns['type']:
            matches = re.findall(pattern, part)
            result['types'].extend(matches)
        
        # 规格识别
        for pattern in self.patterns['spec']:
            matches = re.findall(pattern, part)
            result['specs'].extend(matches)
    
    def process_composite_dataframe(self, df: pd.DataFrame, error_handler: ErrorAggregator) -> pd.DataFrame:
        """
        处理包含复合样本的DataFrame
        
        Args:
            df: 原始DataFrame
            error_handler: 错误处理器
            
        Returns:
            处理后的DataFrame
        """
        try:
            # 创建副本避免修改原始数据
            result_df = df.copy()
            
            # 确定要解析的列
            text_columns = self._identify_text_columns(result_df)
            
            for col in text_columns:
                # 对每行数据进行复合解析
                result_df[f'{col}_复合解析'] = result_df[col].apply(
                    lambda x: self.parse_composite_features(str(x) if pd.notna(x) else '')
                )
                
                # 将解析结果展开为单独的列
                result_df = self._expand_composite_features(result_df, f'{col}_复合解析')
            
            logging.info(f"复合样本解析完成，共处理 {len(result_df)} 行数据")
            return result_df
            
        except Exception as e:
            error_handler.log("CompositeParser", 0, f"复合样本解析失败: {str(e)}")
            return df
    
    def _identify_text_columns(self, df: pd.DataFrame) -> List[str]:
        """
        识别包含文本信息的列
        """
        text_columns = []
        for col in df.columns:
            # 检查列名是否包含商品描述相关关键词
            if any(keyword in col for keyword in ['名称', '规格', '描述', '备注', '宝贝']):
                text_columns.append(col)
        
        return text_columns
    
    def _expand_composite_features(self, df: pd.DataFrame, composite_col: str) -> pd.DataFrame:
        """
        将复合特征解析结果展开为单独的列
        """
        # 创建新列来存储解析结果
        feature_columns = ['colors', 'patterns', 'types', 'specs', 'quantities', 'remarks']
        
        for feature in feature_columns:
            df[f'复合_{feature}'] = df[composite_col].apply(
                lambda x: ', '.join(x.get(feature, [])) if isinstance(x, dict) else ''
            )
        
        # 删除临时的复合解析列
        if composite_col in df.columns:
            df = df.drop(columns=[composite_col])
        
        return df

def enhance_composite_parsing(df: pd.DataFrame, error_handler: ErrorAggregator) -> pd.DataFrame:
    """
    复合样本增强解析函数
    
    Args:
        df: 原始DataFrame
        error_handler: 错误处理器
        
    Returns:
        增强解析后的DataFrame
    """
    parser = CompositeParser()
    return parser.process_composite_dataframe(df, error_handler)