"""
Excel数据验证模块 (excel_validator.py)
=======================================

功能说明：
- 商品信息智能解析系统的Excel文件验证和读取模块
- 支持智能路径解析和文件格式验证
- 提供基础数据完整性校验功能

主要功能：
1. 智能路径解析：支持文件路径、文件夹路径和默认路径
2. 文件格式验证：检查是否为有效的Excel文件
3. 数据完整性校验：验证必要列和数据结构
4. 错误处理：完善的异常捕获和用户提示

维护说明：
- 修改默认文件路径时，更新DEFAULT_FILE_PATH常量
- 添加新的必要列时，更新REQUIRED_COLUMNS列表
- 扩展验证逻辑时，确保向后兼容
"""

import pandas as pd
import os
from pathlib import Path
import datetime
import logging

# 配置日志 - 只显示关键信息
logging.basicConfig(level=logging.WARNING, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ExcelValidator:
    """
    Excel数据验证器类
    
    功能：
    - 提供Excel文件的智能读取和基础验证功能
    - 支持多种输入路径格式和自动文件查找
    - 确保输入数据的完整性和可用性
    
    使用场景：
    - 系统启动时验证输入文件
    - 处理用户指定的文件路径
    - 自动查找最新Excel文件
    """
    
    # 从配置中心获取默认文件路径
    def get_default_file_path(self):
        """获取默认文件路径，优先使用配置中心，失败时使用默认路径"""
        try:
            from config.config_manager import config_manager
            file_paths = config_manager.get('file_paths')
            if isinstance(file_paths, dict):
                return file_paths.get('default_input', "inputs/复合样本.xlsx")
            else:
                return "inputs/复合样本.xlsx"
        except:
            return "inputs/复合样本.xlsx"
    
    DEFAULT_FILE_PATH = "inputs/复合样本.xlsx"
    
    # 必要列名 - 确保Excel文件包含这些关键列
    # 注意：数量列不是必须的，系统会智能提取数量信息
    REQUIRED_COLUMNS = ["宝贝名称", "宝贝规格"]
    
    def __init__(self):
        """
        初始化数据验证器
        
        功能：
        - 初始化验证器实例
        - 准备后续的文件读取和验证操作
        """
        pass
    
    def get_excel_file(self, input_path=None):
        """
        获取Excel文件路径
        
        功能：
        - 智能解析输入路径，支持多种输入格式
        - 自动查找最新文件，提供用户友好的提示信息
        - 验证文件格式和路径有效性
        
        支持路径类型：
        1. None: 使用默认路径
        2. 文件路径: 直接使用指定文件
        3. 文件夹路径: 自动查找最新Excel文件
        
        参数：
        - input_path (str, optional): 输入路径，可以是文件路径、文件夹路径或None
            
        返回值：
        - str: Excel文件的绝对路径
            
        异常：
        - FileNotFoundError: 文件不存在
        - ValueError: 路径不是Excel文件或文件夹中没有Excel文件
        """
        # 1. 如果未指定输入路径，使用默认路径
        if input_path is None:
            print(f"未指定输入路径，使用默认路径: {self.DEFAULT_FILE_PATH}")
            input_path = self.DEFAULT_FILE_PATH
        
        # 2. 转换为绝对路径，确保路径格式统一
        input_path = os.path.abspath(input_path)
        
        # 3. 检查路径是否存在
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"文件或文件夹不存在: {input_path}")
        
        # 4. 如果是文件路径
        if os.path.isfile(input_path):
            # 检查文件扩展名，确保是Excel文件
            _, ext = os.path.splitext(input_path)
            if ext.lower() not in ['.xls', '.xlsx']:
                raise ValueError(f"不支持的文件格式: {ext}，仅支持.xls和.xlsx文件")
            print(f"使用指定的Excel文件: {input_path}")
            return input_path
        
        # 5. 如果是文件夹路径，查找最新的非临时Excel文件
        elif os.path.isdir(input_path):
            excel_files = []
            for file in os.listdir(input_path):
                # 首先排除Excel临时文件（以~$开头的文件）
                if file.startswith('~$'):
                    print(f"跳过Excel临时文件: {file}")
                    continue
                    
                # 修复文件名显示异常问题
                file_path = os.path.join(input_path, file)
                
                # 检查文件是否为Excel格式（通过文件头或扩展名）
                if self._is_excel_file(file_path):
                    # 获取文件的修改时间，用于排序
                    mod_time = os.path.getmtime(file_path)
                    excel_files.append((mod_time, file_path))
            
            if not excel_files:
                raise ValueError(f"文件夹中未找到Excel文件: {input_path}")
            
            # 按修改时间排序，获取最新的文件
            excel_files.sort(reverse=True)
            latest_file = excel_files[0][1]
            print(f"在文件夹中找到最新的Excel文件: {latest_file}")
            return latest_file
        
        else:
            raise ValueError(f"无效的输入路径: {input_path}")
    
    def _is_excel_file(self, file_path):
        """
        检查文件是否为Excel格式
        
        参数：
        - file_path: 文件路径
            
        返回值：
        - bool: 是否为Excel文件
        """
        try:
            # 检查文件扩展名
            _, ext = os.path.splitext(file_path)
            if ext.lower() in ['.xls', '.xlsx']:
                return True
            
            # 如果扩展名不匹配，尝试通过文件头判断
            import struct
            with open(file_path, 'rb') as f:
                header = f.read(8)
                # Excel文件头检查
                if header.startswith(b'\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1'):  # .xls文件头
                    return True
                if header.startswith(b'PK\x03\x04'):  # .xlsx文件头（ZIP格式）
                    return True
            
            return False
        except:
            return False
    
    def read_and_validate_excel(self, input_path=None):
        """
        读取Excel文件并进行基础校验
        支持.xlsx和.xls格式
        
        功能：
        - 读取Excel文件并执行基础数据验证
        - 提供用户友好的进度提示和错误信息
        - 确保返回的数据符合处理要求
        
        处理流程：
        1. 获取文件路径 → 2. 读取Excel文件 → 3. 执行基础校验 → 4. 返回验证数据
        
        参数：
        - input_path (str, optional): 输入路径，可以是文件路径、文件夹路径或None
            
        返回值：
        - pd.DataFrame: 验证通过的原始数据
            
        异常：
        - Exception: 校验失败时抛出异常
        """
        try:
            # 1. 获取Excel文件路径
            excel_file = self.get_excel_file(input_path)
            
            # 2. 智能选择引擎，自动检测文件格式
            engine = self._detect_excel_engine(excel_file)
            
            # 3. 读取Excel文件的第一个Sheet
            print(f"开始读取Excel文件: {excel_file} (引擎: {engine})")
            df = pd.read_excel(excel_file, engine=engine)
            
            # 4. 基础校验
            self._validate_data(df)
            
            print(f"Excel文件读取和校验成功，共{len(df)}行数据")
            return df
            
        except Exception as e:
            print(f"Excel文件处理失败: {str(e)}")
            raise
    
    def _detect_excel_engine(self, file_path):
        """
        智能检测Excel文件格式并选择合适的引擎
        
        参数：
        - file_path: 文件路径
            
        返回值：
        - str: 引擎名称 ('openpyxl' 或 'xlrd')
        """
        # 首先尝试通过扩展名判断
        _, ext = os.path.splitext(file_path)
        if ext.lower() == '.xlsx':
            return 'openpyxl'
        elif ext.lower() == '.xls':
            return 'xlrd'
        
        # 如果扩展名不明确，通过文件头判断
        try:
            import struct
            with open(file_path, 'rb') as f:
                header = f.read(8)
                # Excel文件头检查
                if header.startswith(b'\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1'):  # .xls文件头
                    return 'xlrd'
                if header.startswith(b'PK\x03\x04'):  # .xlsx文件头（ZIP格式）
                    return 'openpyxl'
        except:
            pass
        
        # 默认使用openpyxl，如果失败再尝试xlrd
        return 'openpyxl'
    
    def _validate_data(self, df):
        """
        对读取的数据进行基础校验
        
        功能：
        - 验证DataFrame的基本结构和完整性
        - 检查必要列是否存在，确保后续处理能够正常进行
        - 提供详细的错误信息，便于问题定位
        
        验证项目：
        1. 文件是否为空
        2. 是否有表头
        3. 必要列是否存在
        4. 是否有数据行
        
        参数：
        - df (pd.DataFrame): 待校验的数据
            
        异常：
        - ValueError: 校验失败时抛出异常
        """
        # 1. 检查是否为空文件
        if df.empty:
            raise ValueError("Excel文件为空，没有数据行")
        
        # 2. 检查是否有表头
        if df.columns.empty:
            raise ValueError("Excel文件没有表头")
        
        # 3. 检查必要列是否存在
        for col in self.REQUIRED_COLUMNS:
            if col not in df.columns:
                raise ValueError(f"缺少必要列: {col}")
        
        # 4. 检查数据行是否为空
        if df.shape[0] == 0:
            raise ValueError("Excel文件没有数据行")
        
        # 5. 提示：检查合并单元格需要使用openpyxl或xlrd库直接读取文件
        # 这里只作为警告提示，不影响继续处理
        # logger.warning("当前版本未实现合并单元格的检测功能")