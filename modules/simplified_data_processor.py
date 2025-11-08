"""
简化数据处理器 - 替代复杂的数据提取模块
采用直接、可靠的数据处理方式
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple
from modules.error_handler import ErrorAggregator

class SimplifiedDataProcessor:
    """简化数据处理器，采用直接可靠的数据处理方式"""
    
    def __init__(self):
        self.error_handler = ErrorAggregator()
        
    def standardize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        标准化列名 - 采用直接映射方式
        """
        column_mapping = {
            # 商品名称相关
            '商品名称': '类型', '品名': '类型', '产品名称': '类型', '宝贝名称': '类型',
            '商品信息': '类型', '名称': '类型',
            
            # 规格相关
            '规格': '规格', '型号': '规格', '尺寸': '规格', '商品规格': '规格',
            '宝贝规格': '规格', '规格名称': '规格',
            
            # 数量相关
            '数量': '数量', '件数': '数量', '库存': '数量', '销量': '数量',
            '订单数量': '数量', '单品数量': '数量', '合计数量': '数量',
            
            # 备注相关
            '备注': '备注', '说明': '备注', '描述': '备注'
        }
        
        # 直接重命名列
        rename_dict = {}
        for old_col in df.columns:
            if old_col in column_mapping:
                rename_dict[old_col] = column_mapping[old_col]
        
        if rename_dict:
            df = df.rename(columns=rename_dict)
            logging.info(f"列名标准化完成: {rename_dict}")
        
        return df
    
    def extract_quantity_simple(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        简化数量提取 - 直接处理，避免复杂逻辑
        """
        # 确保有数量列
        if '数量' not in df.columns:
            df['数量'] = 0
            logging.warning("未找到数量列，已创建默认数量列")
        
        # 直接转换为数值，空值填充为0
        df['数量'] = pd.to_numeric(df['数量'], errors='coerce').fillna(0)
        
        # 如果规格列存在，尝试从规格中提取数量
        if '规格' in df.columns:
            df['规格'] = df['规格'].astype(str)
            
            # 简单的数量提取逻辑
            def extract_qty_from_spec(spec):
                if pd.isna(spec) or spec == 'nan':
                    return 0
                
                # 查找常见的数量模式
                import re
                
                # 模式1: 数字在末尾 (如 "XL 2")
                match = re.search(r'(\d+)$', spec.strip())
                if match:
                    return int(match.group(1))
                
                # 模式2: 数字在分隔符后 (如 "XL*2")
                for sep in ['*', 'x', 'X', '×']:
                    if sep in spec:
                        parts = spec.split(sep)
                        if len(parts) > 1:
                            try:
                                return int(parts[-1].strip())
                            except:
                                pass
                
                return 0
            
            # 如果数量列为0，尝试从规格中提取
            mask = df['数量'] == 0
            df.loc[mask, '数量'] = df.loc[mask, '规格'].apply(extract_qty_from_spec)
        
        logging.info(f"数量提取完成，有效数据: {(df['数量'] > 0).sum()}/{len(df)}")
        return df
    
    def extract_color_pattern_simple(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        简化颜色和图案提取
        """
        # 常见颜色列表
        common_colors = ['黑色', '白色', '红色', '蓝色', '绿色', '黄色', '紫色', '粉色', 
                        '灰色', '棕色', '橙色', '金色', '银色', '米色', '卡其色', '藏青色']
        
        # 常见图案列表
        common_patterns = ['纯色', '条纹', '格子', '印花', '波点', '渐变', '迷彩', 
                          '卡通', '字母', 'logo', '几何', '碎花', '抽象']
        
        # 初始化列
        df['颜色'] = '无颜色'
        df['图案'] = '无图案'
        
        if '规格' in df.columns:
            df['规格'] = df['规格'].astype(str)
            
            def extract_features(spec):
                if pd.isna(spec) or spec == 'nan':
                    return '无颜色', '无图案'
                
                color_found = '无颜色'
                pattern_found = '无图案'
                
                # 查找颜色
                for color in common_colors:
                    if color in spec:
                        color_found = color
                        break
                
                # 查找图案
                for pattern in common_patterns:
                    if pattern in spec:
                        pattern_found = pattern
                        break
                
                return color_found, pattern_found
            
            results = df['规格'].apply(extract_features)
            df[['颜色', '图案']] = pd.DataFrame(results.tolist(), index=df.index)
        
        logging.info(f"颜色提取: {df['颜色'].value_counts().to_dict()}")
        logging.info(f"图案提取: {df['图案'].value_counts().to_dict()}")
        
        return df
    
    def clean_data_simple(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        简化数据清洗
        """
        # 删除空行
        df = df.dropna(how='all')
        
        # 删除汇总行
        summary_keywords = ['汇总', '合计', '总计', '小计', '共', 'total', 'Total']
        mask = pd.Series(False, index=df.index)
        
        for col in df.columns:
            if df[col].dtype == 'object':
                col_mask = df[col].astype(str).str.contains('|'.join(summary_keywords), na=False)
                mask = mask | col_mask
        
        df = df[~mask]
        
        # 填充空值
        fill_values = {
            '类型': '未知类型', '颜色': '无颜色', '图案': '无图案',
            '规格': '无规格', '数量': 0, '备注': ''
        }
        
        for col, default in fill_values.items():
            if col in df.columns:
                df[col] = df[col].fillna(default)
        
        logging.info(f"数据清洗完成，剩余行数: {len(df)}")
        return df
    
    def process_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        完整的数据处理流程
        """
        try:
            logging.info("开始简化数据处理...")
            
            # 1. 标准化列名
            df = self.standardize_column_names(df)
            
            # 2. 数据清洗
            df = self.clean_data_simple(df)
            
            # 3. 提取颜色和图案
            df = self.extract_color_pattern_simple(df)
            
            # 4. 提取数量
            df = self.extract_quantity_simple(df)
            
            # 5. 确保必需列存在
            required_columns = ['类型', '颜色', '图案', '规格', '数量', '备注']
            for col in required_columns:
                if col not in df.columns:
                    df[col] = fill_values.get(col, '')
            
            # 6. 只保留需要的列
            final_columns = [col for col in required_columns if col in df.columns]
            df = df[final_columns]
            
            logging.info("简化数据处理完成!")
            return df
            
        except Exception as e:
            logging.error(f"简化数据处理失败: {str(e)}")
            self.error_handler.log("SimplifiedProcessor", 0, f"处理失败: {str(e)}")
            raise

def create_pivot_table_simple(df: pd.DataFrame, output_path: str) -> None:
    """
    创建简化的数据透视表
    """
    try:
        # 使用pandas创建静态透视表
        pivot_df = pd.pivot_table(
            df,
            values='数量',
            index=['类型', '图案', '颜色'],
            columns=['规格'],
            aggfunc='sum',
            fill_value=0
        ).reset_index()
        
        # 保存结果
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # 透视表
            pivot_df.to_excel(writer, sheet_name='透视表', index=False)
            
            # 原始数据
            df.to_excel(writer, sheet_name='原始数据', index=False)
        
        logging.info(f"简化透视表已生成: {output_path}")
        
    except Exception as e:
        logging.error(f"创建简化透视表失败: {str(e)}")
        raise

# 使用示例
if __name__ == "__main__":
    # 测试数据
    test_data = pd.DataFrame({
        '商品名称': ['T恤', '衬衫', '裤子'],
        '规格': ['黑色 XL 2', '白色 M', '蓝色 L 3'],
        '数量': [2, 1, 3],
        '备注': ['热销', '新品', '常规']
    })
    
    processor = SimplifiedDataProcessor()
    result = processor.process_data(test_data)
    print(result)