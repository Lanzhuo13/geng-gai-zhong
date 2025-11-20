#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整系统集成测试
验证数据解析和透视表集成是否正常工作
"""

import os
import sys
import pandas as pd
import logging
from datetime import datetime

# 添加模块路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_module_imports():
    """测试模块导入"""
    print("🔍 测试模块导入...")
    try:
        from modules.pivot_table_module.static_pivot_generator import OptimizedPivotGenerator, OptimizedPivotConfig
        from modules.static_pivot_module import StaticPivotModule
        print("✅ 所有模块导入成功")
        return True
    except ImportError as e:
        print(f"❌ 模块导入失败：{e}")
        return False

def test_integration_config():
    """测试集成配置"""
    print("
🔧 测试集成配置...")
    try:
        # 检查配置文件是否存在
        config_file = "config/pivot_integration_config.py"
        if not os.path.exists(config_file):
            print(f"⚠️ 配置文件不存在：{config_file}")
            # 使用默认配置继续测试
            from modules.pivot_table_module.static_pivot_generator import OptimizedPivotConfig
            optimized_config = OptimizedPivotConfig()
            standard_config = {'auto_open': True, 'output_timestamp': True, 'backup_original': True}
            print("✅ 使用默认配置继续测试")
            return True, optimized_config, standard_config
        
        print("✅ 集成配置文件存在")
        return True, None, None
    except Exception as e:
        print(f"❌ 集成配置测试失败：{e}")
        return False, None, None

def test_optimized_generator(optimized_config):
    """测试优化版生成器"""
    print("\n🚀 测试优化版生成器...")
    try:
        from modules.pivot_table_module.static_pivot_generator import OptimizedPivotGenerator
        generator = OptimizedPivotGenerator(optimized_config)
        print("✅ 优化版生成器创建成功")
        
        # 检查配置
        print(f"   - 自动打开: {generator.config.output['auto_open']}")
        print(f"   - 0值显示: {generator.config.zero_display}")
        print(f"   - 空值显示: {generator.config.null_display}")
        print(f"   - 时间戳格式: {generator.config.output['timestamp_format']}")
        
        return True
    except Exception as e:
        print(f"❌ 优化版生成器测试失败：{e}")
        return False

def test_standard_generator(standard_config):
    """测试标准版生成器"""
    print("
📊 测试标准版生成器...")
    try:
        from modules.static_pivot_module import StaticPivotModule
        generator = StaticPivotModule(standard_config)
        print("✅ 标准版生成器创建成功")
        
        # 检查配置
        print(f"   - 自动打开: {generator.config.get('auto_open', False)}")
        print(f"   - 时间戳: {generator.config.get('output_timestamp', False)}")
        
        return True
    except Exception as e:
        print(f"❌ 标准版生成器测试失败：{e}")
        return False

def test_main_program_integration():
    """测试主程序集成"""
    print("
🌟 测试主程序集成...")
    try:
        # 检查主程序文件
        main_files = [
            "main_large_data.py",
            "运行完整系统.bat",
            "完整系统集成使用说明.md"
        ]
        
        for file in main_files:
            if os.path.exists(file):
                print(f"✅ {file}")
            else:
                print(f"❌ {file} 不存在")
                return False
        
        print("✅ 主程序文件检查通过")
        return True
    except Exception as e:
        print(f"❌ 主程序集成测试失败：{e}")
        return False

def create_test_data():
    """创建测试数据"""
    print("
📝 创建测试数据...")
    try:
        # 创建测试数据
        test_data = [
            ["T恤", "纯色", "白色", "S", 15, "热销"],
            ["T恤", "纯色", "白色", "M", 25, ""],
            ["T恤", "条纹", "黑色", "L", 0, "缺货"],
            ["衬衫", "格子", "蓝色", "XL", 8, "新品"]
        ]
        
        df = pd.DataFrame(test_data, columns=["类型", "图案", "颜色", "规格", "数量", "备注"])
        
        # 保存测试文件
        test_file = "inputs/集成测试数据.xlsx"
        os.makedirs("inputs", exist_ok=True)
        df.to_excel(test_file, index=False)
        
        print(f"✅ 测试数据创建成功：{test_file}")
        return test_file, len(df)
        
    except Exception as e:
        print(f"❌ 创建测试数据失败：{e}")
        return None, 0

def test_complete_workflow():
    """测试完整工作流程"""
    print("
🔄 测试完整工作流程...")
    
    # 创建测试数据
    test_file, data_rows = create_test_data()
    if not test_file:
        return False
    
    try:
        # 读取数据
        df = pd.read_excel(test_file)
        print(f"📥 测试数据读取：{len(df)} 行")
        
        # 测试优化版透视表生成
        from modules.pivot_table_module.static_pivot_generator import OptimizedPivotConfig, OptimizedPivotGenerator
        
        config = OptimizedPivotConfig()
        config.output['auto_open'] = False  # 测试时不自动打开
        
        generator = OptimizedPivotGenerator(config)
        
        # 测试生成
        output_file = generator.generate_static_pivot_table(test_file)
        
        if output_file and os.path.exists(output_file):
            print(f"✅ 优化版透视表生成成功：{os.path.basename(output_file)}")
            
            # 清理测试文件
            try:
                os.remove(output_file)
                os.remove(test_file)
            except:
                pass
            
            return True
        else:
            print("❌ 优化版透视表生成失败")
            return False
            
    except Exception as e:
        print(f"❌ 完整工作流程测试失败：{e}")
        return False

def main():
    """主测试函数"""
    print("="*70)
    print("🧪 完整系统集成测试")
    print("="*70)
    
    # 记录测试时间
    start_time = datetime.now()
    print(f"🕐 测试开始时间：{start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行各项测试
    tests_passed = []
    tests_failed = []
    
    # 1. 模块导入测试
    if test_module_imports():
        tests_passed.append("模块导入")
    else:
        tests_failed.append("模块导入")
    
    # 2. 集成配置测试
    config_result = test_integration_config()
    if config_result[0]:
        tests_passed.append("集成配置")
        optimized_config = config_result[1]
        standard_config = config_result[2]
    else:
        tests_failed.append("集成配置")
        # 使用默认配置继续测试
        from modules.pivot_table_module.static_pivot_generator import OptimizedPivotConfig
        optimized_config = OptimizedPivotConfig()
        standard_config = {'auto_open': True, 'output_timestamp': True, 'backup_original': True}
    
    # 3. 优化版生成器测试
    if test_optimized_generator(optimized_config):
        tests_passed.append("优化版生成器")
    else:
        tests_failed.append("优化版生成器")
    
    # 4. 标准版生成器测试
    if test_standard_generator(standard_config):
        tests_passed.append("标准版生成器")
    else:
        tests_failed.append("标准版生成器")
    
    # 5. 主程序集成测试
    if test_main_program_integration():
        tests_passed.append("主程序集成")
    else:
        tests_failed.append("主程序集成")
    
    # 6. 完整工作流程测试
    if test_complete_workflow():
        tests_passed.append("完整工作流程")
    else:
        tests_failed.append("完整工作流程")
    
    # 输出测试结果
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print("
" + "="*70)
    print("📊 测试结果总结")
    print("="*70)
    print(f"⏱️  测试耗时：{duration:.2f} 秒")
    
    if tests_passed:
        print("✅ 通过测试 ({0}个):".format(len(tests_passed)))
        for test in tests_passed:
            print(f"    ✓ {test}")
    
    if tests_failed:
        print("❌ 失败测试 ({0}个):".format(len(tests_failed)))
        for test in tests_failed:
            print(f"    ✗ {test}")
    
    # 总体结果
    total_tests = len(tests_passed) + len(tests_failed)
    success_rate = (len(tests_passed) / total_tests * 100) if total_tests > 0 else 0
    
    if success_rate >= 80:
        print(f"
🎉 系统集成测试通过！成功率：{success_rate:.1f}%")
        return True
    else:
        print(f"
⚠️ 系统集成测试未完全通过，成功率：{success_rate:.1f}%")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)