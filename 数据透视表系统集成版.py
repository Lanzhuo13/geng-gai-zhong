#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据透视表系统集成启动器
支持多种透视表生成方式
"""

import os
import sys
import logging
from datetime import datetime

# 添加模块路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入优化后的透视表模块
try:
    from modules import (
        OptimizedStaticPivotGenerator, 
        OptimizedPivotConfig, 
        create_pivot_table,
        StaticPivotModule,
        StaticPivotTableGenerator
    )
except ImportError as e:
    print(f"❌ 模块导入失败，请检查系统配置：{e}")
    OptimizedStaticPivotGenerator = None
    OptimizedPivotConfig = None
    create_pivot_table = None

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

class PivotTableSystem:
    """
    数据透视表系统集成版
    支持多种生成模式和配置
    """
    
    def __init__(self):
        self.setup_system()
    
    def setup_system(self):
        """系统初始化设置"""
        logger.info("=== 数据透视表系统启动 ===")
        logger.info("支持的透视表类型：")
        logger.info("1. 优化版静态透视表（推荐）- 完全配置化，支持公式校验")
        logger.info("2. 标准版静态透视表 - 基础功能，稳定可靠")
        logger.info("3. 原有系统透视表 - 兼容原有工作流")
    
    def generate_optimized_pivot(self, input_file, custom_config=None, auto_open=True):
        """
        使用优化版生成透视表（推荐）
        
        Args:
            input_file: 输入Excel文件路径
            custom_config: 自定义配置（OptimizedPivotConfig）
            auto_open: 是否自动打开文件
            
        Returns:
            str: 输出文件路径
        """
        try:
            logger.info("=== 使用优化版静态透视表生成器 ===")
            
            # 配置自动打开
            if auto_open and custom_config:
                custom_config.output['auto_open'] = True
            elif auto_open:
                custom_config = OptimizedPivotConfig()
                custom_config.output['auto_open'] = True
            
            # 生成透视表
            result = create_pivot_table(input_file, custom_config=custom_config, auto_open=auto_open)
            
            if result:
                logger.info(f"✅ 优化版透视表生成成功：{result}")
                return result
            else:
                logger.error("❌ 优化版透视表生成失败")
                return None
                
        except Exception as e:
            logger.error(f"优化版透视表生成异常：{str(e)}")
            return None
    
    def generate_standard_pivot(self, input_file, auto_open=True):
        """
        使用标准版生成透视表
        
        Args:
            input_file: 输入Excel文件路径
            auto_open: 是否自动打开文件
            
        Returns:
            str: 输出文件路径
        """
        try:
            logger.info("=== 使用标准版静态透视表生成器 ===")
            
            # 配置自动打开
            config = {
                'auto_open': auto_open,
                'output_timestamp': True,
                'backup_original': True
            }
            
            # 实例化并生成
            generator = StaticPivotModule(config)
            result = generator.generate_static_pivot_table(input_file)
            
            if result:
                logger.info(f"✅ 标准版透视表生成成功：{result}")
                return result
            else:
                logger.error("❌ 标准版透视表生成失败")
                return None
                
        except Exception as e:
            logger.error(f"标准版透视表生成异常：{str(e)}")
            return None
    
    def create_custom_config(self, 
                          zero_display="", 
                          null_display="无", 
                          spec_order=None,
                          auto_open=True,
                          timestamp_format="%m%d%H%M"):
        """
        创建自定义配置
        
        Args:
            zero_display: 0值显示方式
            null_display: 空值显示方式
            spec_order: 规格排序规则
            auto_open: 是否自动打开
            timestamp_format: 时间戳格式
            
        Returns:
            OptimizedPivotConfig: 自定义配置对象
        """
        config = OptimizedPivotConfig()
        
        # 应用自定义设置
        config.zero_display = zero_display
        config.null_display = null_display
        
        if spec_order:
            config.spec_order = spec_order
        
        config.output['auto_open'] = auto_open
        config.output['timestamp_format'] = timestamp_format
        
        return config
    
    def batch_process(self, input_folder, mode="optimized", **kwargs):
        """
        批量处理文件夹中的Excel文件
        
        Args:
            input_folder: 输入文件夹路径
            mode: 处理模式 ("optimized", "standard")
            **kwargs: 其他配置参数
            
        Returns:
            dict: 处理结果统计
        """
        import glob
        
        if not os.path.exists(input_folder):
            logger.error(f"文件夹不存在：{input_folder}")
            return {}
        
        # 查找Excel文件
        excel_files = glob.glob(os.path.join(input_folder, "*.xlsx"))
        
        if not excel_files:
            logger.warning(f"文件夹中未找到Excel文件：{input_folder}")
            return {}
        
        logger.info(f"开始批量处理 {len(excel_files)} 个文件（模式：{mode}）")
        
        results = {}
        success_count = 0
        
        for file_path in excel_files:
            try:
                file_name = os.path.basename(file_path)
                logger.info(f"处理文件：{file_name}")
                
                if mode == "optimized":
                    custom_config = self.create_custom_config(**kwargs)
                    result = self.generate_optimized_pivot(file_path, custom_config, auto_open=False)
                else:
                    result = self.generate_standard_pivot(file_path, auto_open=False)
                
                if result:
                    results[file_path] = result
                    success_count += 1
                    logger.info(f"✅ {file_name} 处理成功")
                else:
                    logger.warning(f"❌ {file_name} 处理失败")
                    
            except Exception as e:
                logger.error(f"处理文件 {file_path} 时出错：{str(e)}")
        
        logger.info(f"批量处理完成：{success_count}/{len(excel_files)} 成功")
        return results
    
    def interactive_mode(self):
        """交互式模式"""
        print("\n" + "="*60)
        print("🎯 数据透视表系统集成版 - 交互模式")
        print("="*60)
        print("请选择操作：")
        print("1. 生成优化版透视表（推荐）")
        print("2. 生成标准版透视表")
        print("3. 自定义配置生成透视表")
        print("4. 批量处理文件夹")
        print("5. 退出")
        
        while True:
            try:
                choice = input("\n请输入选择 (1-5): ").strip()
                
                if choice == "1":
                    self.interactive_optimized()
                elif choice == "2":
                    self.interactive_standard()
                elif choice == "3":
                    self.interactive_custom()
                elif choice == "4":
                    self.interactive_batch()
                elif choice == "5":
                    print("👋 感谢使用，再见！")
                    break
                else:
                    print("❌ 无效选择，请输入1-5")
                    
            except KeyboardInterrupt:
                print("\n👋 用户中断，退出程序")
                break
    
    def interactive_optimized(self):
        """交互式优化版透视表生成"""
        input_file = input("请输入Excel文件路径: ").strip()
        
        if not os.path.exists(input_file):
            print("❌ 文件不存在")
            return
        
        auto_open_choice = input("是否自动打开生成的文件？(y/n, 默认y): ").strip().lower()
        auto_open = auto_open_choice != 'n'
        
        result = self.generate_optimized_pivot(input_file, auto_open=auto_open)
        
        if result:
            print(f"✅ 透视表生成成功：{result}")
    
    def interactive_standard(self):
        """交互式标准版透视表生成"""
        input_file = input("请输入Excel文件路径: ").strip()
        
        if not os.path.exists(input_file):
            print("❌ 文件不存在")
            return
        
        auto_open_choice = input("是否自动打开生成的文件？(y/n, 默认y): ").strip().lower()
        auto_open = auto_open_choice != 'n'
        
        result = self.generate_standard_pivot(input_file, auto_open=auto_open)
        
        if result:
            print(f"✅ 透视表生成成功：{result}")
    
    def interactive_custom(self):
        """交互式自定义配置"""
        print("\n🎨 自定义配置选项：")
        
        # 0值显示
        zero_display = input("0值显示方式 (默认为空): ").strip()
        if not zero_display:
            zero_display = ""
        
        # 空值显示
        null_display = input("空值显示方式 (默认'无'): ").strip()
        if not null_display:
            null_display = "无"
        
        # 自动打开
        auto_open_choice = input("是否自动打开生成的文件？(y/n, 默认y): ").strip().lower()
        auto_open = auto_open_choice != 'n'
        
        # 创建配置
        config = self.create_custom_config(
            zero_display=zero_display,
            null_display=null_display,
            auto_open=auto_open
        )
        
        input_file = input("请输入Excel文件路径: ").strip()
        
        if not os.path.exists(input_file):
            print("❌ 文件不存在")
            return
        
        result = self.generate_optimized_pivot(input_file, config, auto_open=auto_open)
        
        if result:
            print(f"✅ 自定义透视表生成成功：{result}")
    
    def interactive_batch(self):
        """交互式批量处理"""
        folder = input("请输入文件夹路径: ").strip()
        
        if not os.path.exists(folder):
            print("❌ 文件夹不存在")
            return
        
        mode_choice = input("选择模式 (1-优化版, 2-标准版, 默认1): ").strip()
        mode = "standard" if mode_choice == "2" else "optimized"
        
        # 批量处理时不自动打开
        results = self.batch_process(folder, mode=mode)
        
        if results:
            print(f"\n✅ 批量处理完成，共生成 {len(results)} 个文件")
            for input_file, output_file in results.items():
                print(f"  {os.path.basename(input_file)} → {os.path.basename(output_file)}")
        else:
            print("❌ 批量处理失败")


def main():
    """主函数"""
    try:
        # 创建系统实例
        pivot_system = PivotTableSystem()
        
        # 检查命令行参数
        if len(sys.argv) > 1:
            # 命令行模式
            input_file = sys.argv[1]
            
            if len(sys.argv) > 2 and sys.argv[2] == "--standard":
                # 使用标准版
                result = pivot_system.generate_standard_pivot(input_file)
            elif len(sys.argv) > 2 and sys.argv[2] == "--custom":
                # 使用自定义配置
                config = pivot_system.create_custom_config(zero_display="-", null_display="无数据")
                result = pivot_system.generate_optimized_pivot(input_file, config)
            else:
                # 默认使用优化版
                result = pivot_system.generate_optimized_pivot(input_file)
            
            if result:
                print(f"✅ 透视表生成成功：{result}")
            else:
                print("❌ 透视表生成失败")
        else:
            # 交互式模式
            pivot_system.interactive_mode()
            
    except KeyboardInterrupt:
        print("\n👋 用户中断，程序退出")
    except Exception as e:
        logger.error(f"程序运行异常：{str(e)}")


if __name__ == "__main__":
    main()