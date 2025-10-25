import pandas as pd
import logging
from typing import List, Dict, Any
from config.config_manager import config_manager

class DataMerger:
    """数据合并模块，负责将相同特征的商品数据进行合并计算"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.spec_order_config = config_manager.get('spec_order')
        if self.spec_order_config is None:
            self.spec_order_config = {
                'enabled': True,
                'order': ["S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"]
            }
    
    def merge_duplicate_items(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        合并相同类型、图案、颜色、规格、备注的商品数据
        
        Args:
            df: 包含商品数据的DataFrame
            
        Returns:
            合并后的DataFrame
        """
        try:
            # 检查必要的列是否存在
            required_cols = ['类型', '图案', '颜色', '规格', '备注', '数量']
            missing_cols = [col for col in required_cols if col not in df.columns]
            
            if missing_cols:
                self.logger.warning(f"缺少必要的列: {missing_cols}，无法进行合并计算")
                return df
            
            # 记录合并前的数据量
            original_count = len(df)
            self.logger.info(f"合并前数据量: {original_count} 行")
            
            # 按类型、图案、颜色、规格、备注进行分组，对数量求和
            group_cols = ['类型', '图案', '颜色', '规格', '备注']
            
            # 处理空值，将NaN替换为空字符串以便正确分组
            for col in group_cols:
                df[col] = df[col].fillna('')
            
            # 执行分组聚合
            merged_df = df.groupby(group_cols, as_index=False).agg({
                '数量': 'sum'
            })
            
            # 记录合并后的数据量
            merged_count = len(merged_df)
            self.logger.info(f"合并后数据量: {merged_count} 行")
            self.logger.info(f"合并减少了 {original_count - merged_count} 行数据")
            
            # 按数量降序排列，便于查看
            merged_df = merged_df.sort_values('数量', ascending=False).reset_index(drop=True)
            
            return merged_df
            
        except Exception as e:
            self.logger.error(f"数据合并过程中出错: {str(e)}")
            return df
    
    def merge_with_config(self, df: pd.DataFrame, merge_config: Dict[str, Any] = None) -> pd.DataFrame:
        """
        根据配置进行数据合并
        
        Args:
            df: 原始数据
            merge_config: 合并配置
            
        Returns:
            合并后的数据
        """
        if merge_config is None:
            merge_config = {
                'enabled': True,
                'group_columns': ['类型', '图案', '颜色', '规格', '备注'],
                'aggregate_column': '数量',
                'aggregate_method': 'sum'
            }
        
        if not merge_config.get('enabled', True):
            self.logger.info("数据合并功能已禁用")
            return df
        
        try:
            group_cols = merge_config.get('group_columns', ['类型', '图案', '颜色', '规格', '备注'])
            agg_col = merge_config.get('aggregate_column', '数量')
            agg_method = merge_config.get('aggregate_method', 'sum')
            
            # 检查配置的列是否存在
            available_cols = [col for col in group_cols if col in df.columns]
            if agg_col not in df.columns:
                self.logger.warning(f"聚合列 '{agg_col}' 不存在，无法进行合并计算")
                return df
            
            if len(available_cols) == 0:
                self.logger.warning("没有可用的分组列，无法进行合并计算")
                return df
            
            # 处理空值
            for col in available_cols:
                df[col] = df[col].fillna('')
            
            # 执行分组聚合
            aggregation = {agg_col: agg_method}
            merged_df = df.groupby(available_cols, as_index=False).agg(aggregation)
            
            # 按聚合列降序排列
            merged_df = merged_df.sort_values(agg_col, ascending=False).reset_index(drop=True)
            
            self.logger.info(f"数据合并完成: {len(df)} -> {len(merged_df)} 行")
            
            return merged_df
            
        except Exception as e:
            self.logger.error(f"配置化数据合并失败: {str(e)}")
            return df
    
    def sort_by_spec_order(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        按照配置中心的规格顺序对数据进行排序
        
        Args:
            df: 要排序的DataFrame
            
        Returns:
            排序后的DataFrame
        """
        try:
            if not self.spec_order_config.get('enabled', True):
                self.logger.info("规格排序功能已禁用")
                return df
            
            if '规格' not in df.columns:
                self.logger.warning("数据中缺少'规格'列，无法进行规格排序")
                return df
            
            # 获取配置的规格顺序
            spec_order = self.spec_order_config.get('order', [])
            if not spec_order:
                self.logger.warning("规格顺序配置为空，使用默认排序")
                return df
            
            # 创建规格排序映射
            spec_order_map = {spec: i for i, spec in enumerate(spec_order)}
            
            # 为每个规格分配排序权重，不在配置中的规格排在最后
            def get_spec_weight(spec):
                if pd.isna(spec) or spec == '':
                    return len(spec_order) + 1
                return spec_order_map.get(str(spec).strip(), len(spec_order) + 2)
            
            # 添加排序权重列
            df['_spec_weight'] = df['规格'].apply(get_spec_weight)
            
            # 按规格权重和数量排序
            sorted_df = df.sort_values(['_spec_weight', '数量'], ascending=[True, False]).reset_index(drop=True)
            
            # 删除临时权重列
            sorted_df = sorted_df.drop('_spec_weight', axis=1)
            
            self.logger.info("数据已按照规格顺序排序")
            return sorted_df
            
        except Exception as e:
            self.logger.error(f"规格排序失败: {str(e)}")
            return df
    
    def merge_and_sort_by_spec(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        合并数据并按照规格顺序排序
        相同类型、图案、颜色、备注的商品放在一起，规格按照配置中心顺序排序
        
        Args:
            df: 原始数据
            
        Returns:
            合并并排序后的数据，列顺序为：类型、颜色、图案、规格、数量、备注
        """
        try:
            # 1. 合并重复数据（按类型、图案、颜色、规格、备注分组）
            merged_df = self.merge_duplicate_items(df)
            
            # 2. 按照类型、图案、颜色、备注分组，并在每个组内按照规格顺序排序
            final_df = self.group_by_type_color_pattern_remark(merged_df)
            
            # 3. 确保列顺序正确
            required_columns = ['类型', '颜色', '图案', '规格', '数量', '备注']
            existing_columns = [col for col in required_columns if col in final_df.columns]
            final_df = final_df[existing_columns]
            
            return final_df
            
        except Exception as e:
            self.logger.error(f"合并和排序失败: {str(e)}")
            return df
    
    def group_by_type_pattern(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        按照类型和图案分组，确保相同类型、图案的商品放在一起
        （保留方法用于向后兼容）
        
        Args:
            df: 要分组的DataFrame
            
        Returns:
            分组后的DataFrame
        """
        try:
            if '类型' not in df.columns or '图案' not in df.columns:
                self.logger.warning("缺少类型或图案列，无法进行分组")
                return df
            
            # 创建类型-图案组合的排序键
            df['_type_pattern_key'] = df['类型'].fillna('') + '_' + df['图案'].fillna('')
            
            # 获取唯一的类型-图案组合
            type_pattern_combinations = df['_type_pattern_key'].unique().tolist()
            
            # 按照类型-图案组合分组，并在每个组内保持规格排序
            grouped_dfs = []
            for key in type_pattern_combinations:
                group_df = df[df['_type_pattern_key'] == key].copy()
                grouped_dfs.append(group_df)
            
            # 合并所有分组
            final_df = pd.concat(grouped_dfs, ignore_index=True)
            
            # 删除临时列
            final_df = final_df.drop('_type_pattern_key', axis=1)
            
            self.logger.info(f"已按照类型和图案分组，共{len(type_pattern_combinations)}个组合")
            return final_df
            
        except Exception as e:
            self.logger.error(f"类型图案分组失败: {str(e)}")
            return df
    
    def group_by_type_color_pattern_remark(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        按照类型、颜色、图案、备注分组，并在每个组内按照规格顺序排序
        
        Args:
            df: 要分组的DataFrame
            
        Returns:
            分组后的DataFrame
        """
        try:
            # 检查必要的列是否存在
            required_cols = ['类型', '颜色', '图案', '规格', '备注']
            missing_cols = [col for col in required_cols if col not in df.columns]
            
            if missing_cols:
                self.logger.warning(f"缺少必要的列: {missing_cols}，无法进行分组排序")
                return df
            
            # 处理空值
            for col in ['类型', '颜色', '图案', '备注']:
                df[col] = df[col].fillna('')
            
            # 获取配置的规格顺序
            spec_order = self.spec_order_config.get('order', [])
            if not isinstance(spec_order, list):
                spec_order = []
            
            # 创建更精确的规格排序映射
            spec_order_map = {}
            for i, spec in enumerate(spec_order):
                spec_order_map[spec] = i
                # 同时添加小写版本
                spec_order_map[spec.lower()] = i
            
            # 为每个规格分配排序权重（简化精确匹配）
            def get_spec_weight(spec):
                if pd.isna(spec) or spec == '':
                    return len(spec_order) + 1000
                
                spec_str = str(spec).strip()
                
                # 精确匹配（包括大小写不敏感）
                if spec_str in spec_order_map:
                    return spec_order_map[spec_str]
                if spec_str.lower() in spec_order_map:
                    return spec_order_map[spec_str.lower()]
                
                # 对于数字规格（如2XL, 3XL等），直接提取数字
                import re
                # 匹配数字+XL的模式
                match = re.match(r'(\d+)XL', spec_str, re.IGNORECASE)
                if match:
                    num = int(match.group(1))
                    # 数字规格排在XL之后，按数字大小排序
                    return len(spec_order) + num - 1  # -1因为XL的索引是3
                
                return len(spec_order) + 1000
            
            # 添加规格权重列
            df['_spec_weight'] = df['规格'].apply(get_spec_weight)
            
            # 先按照类型、颜色、图案、备注分组，然后在每个组内按照规格权重排序
            # 创建分组键
            df['_group_key'] = (
                df['类型'].astype(str) + '_' + 
                df['颜色'].astype(str) + '_' + 
                df['图案'].astype(str) + '_' + 
                df['备注'].astype(str)
            )
            
            # 对每个组进行排序
            grouped_dfs = []
            for group_key in df['_group_key'].unique():
                group_df = df[df['_group_key'] == group_key].copy()
                
                # 在每个组内按照规格权重排序
                group_df = group_df.sort_values(['_spec_weight', '数量'], ascending=[True, False])
                grouped_dfs.append(group_df)
            
            # 合并所有分组
            final_df = pd.concat(grouped_dfs, ignore_index=True)
            
            # 删除临时列
            final_df = final_df.drop(['_group_key', '_spec_weight'], axis=1)
            
            self.logger.info(f"已按照类型、颜色、图案、备注和规格顺序排序，共{len(df['_group_key'].unique())}个组合")
            return final_df
            
        except Exception as e:
            self.logger.error(f"类型颜色图案备注分组排序失败: {str(e)}")
            return df