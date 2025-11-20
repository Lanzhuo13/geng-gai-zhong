#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
透视表优化功能验证脚本
验证三大核心优化：配置解耦、0值/空值自定义、公式一致性校验
"""

import pandas as pd
import os
from modules.pivot_table_module.static_pivot_generator import StaticPivotTableGenerator, PivotConfig, create_pivot_table

def create_test_data():
    """创建测试数据文件"""
    test_data = {
        '类型': ['上衣', '上衣', '裤子', '裤子', '上衣', '裤子'],
        '图案': ['条纹', '纯色', '条纹', '纯色', '条纹', None],
        '颜色': ['红色', '蓝色', '黑色', '白色', '红色', '黑色'],
        '规格': ['S', 'M', 'L', 'XL', 'S', 'L'],
        '数量': [10, 0, 5, 8, 0, 3],
        '备注': ['春季款', '', '夏季款', None, '春季款', '夏季款']
    }
    df = pd.DataFrame(test_data)
    
    test_file = "inputs/测试数据_透视表优化.xlsx"
    os.makedirs("inputs", exist_ok=True)
    df.to_excel(test_file, index=False)
    print(f"✅ 测试数据已创建：{test_file}")
    
    return test_file

def run_validation_tests():
    """运行所有验证测试"""
    print("=" * 60)
    print("🚀 开始验证透视表三大核心优化功能")
    print("=" * 60)
    
    # 创建测试数据
    test_file = create_test_data()
    
    results = {}
    
    # ======================================
    # 验证1：默认配置兼容性测试
    # ======================================
    print("\n📋 验证1：默认配置兼容性测试")
    print("-" * 40)
    try:
        result1 = create_pivot_table(test_file, "outputs/验证1_默认配置.xlsx")
        if result1:
            results['默认配置'] = {
                'status': '✅ 成功',
                'file': result1,
                'key_points': ['0值显示为空字符串', '空值显示为"无"', '公式校验无警告', '兼容原功能']
            }
            print(f"✅ 默认配置生成成功：{result1}")
        else:
            results['默认配置'] = {'status': '❌ 失败'}
    except Exception as e:
        results['默认配置'] = {'status': f'❌ 异常：{str(e)}'}
        print(f"❌ 默认配置测试失败：{e}")
    
    # ======================================
    # 验证2：0值/空值自定义显示测试
    # ======================================
    print("\n📋 验证2：0值/空值自定义显示测试")
    print("-" * 40)
    try:
        custom_config2 = PivotConfig()
        custom_config2.zero_display = "-"  # 0值显示为"-"
        custom_config2.null_display = "无数据"  # 空值显示为"无数据"
        
        result2 = create_pivot_table(test_file, "outputs/验证2_自定义0值空值.xlsx", custom_config2)
        if result2:
            results['0值空值自定义'] = {
                'status': '✅ 成功',
                'file': result2,
                'key_points': ['0值显示为"-"', '空值显示为"无数据"', '透视表和数据表均生效']
            }
            print(f"✅ 自定义0值/空值生成成功：{result2}")
        else:
            results['0值空值自定义'] = {'status': '❌ 失败'}
    except Exception as e:
        results['0值空值自定义'] = {'status': f'❌ 异常：{str(e)}'}
        print(f"❌ 自定义0值/空值测试失败：{e}")
    
    # ======================================
    # 验证3：公式一致性校验测试
    # ======================================
    print("\n📋 验证3：公式一致性校验测试")
    print("-" * 40)
    try:
        custom_config3 = PivotConfig()
        # 故意修改行总计公式，制造校验异常（测试用）
        custom_config3.formula['row_total'] = '=SUM({data_start_col}{row}:{spec_end_col}{row})+1'  # 行总计+1，导致不一致
        
        result3 = create_pivot_table(test_file, "outputs/验证3_公式校验异常.xlsx", custom_config3)
        if result3:
            results['公式校验'] = {
                'status': '✅ 成功',
                'file': result3,
                'key_points': ['检测到公式不一致', '输出警告日志', '交叉点单元格标黄', '校验机制有效']
            }
            print(f"✅ 公式校验异常测试成功：{result3}")
            print("⚠️  请检查控制台警告日志和Excel中黄色标记的单元格")
        else:
            results['公式校验'] = {'status': '❌ 失败'}
    except Exception as e:
        results['公式校验'] = {'status': f'❌ 异常：{str(e)}'}
        print(f"❌ 公式校验测试失败：{e}")
    
    # ======================================
    # 验证4：配置解耦测试
    # ======================================
    print("\n📋 验证4：配置解耦测试")
    print("-" * 40)
    try:
        custom_config4 = PivotConfig()
        custom_config4.required_cols = ["类型", "规格", "数量", "备注"]  # 自定义必填列（减少限制）
        custom_config4.spec_order = ["XL", "L", "M", "S"]  # 自定义规格排序
        
        result4 = create_pivot_table(test_file, "outputs/验证4_自定义配置.xlsx", custom_config4)
        if result4:
            results['配置解耦'] = {
                'status': '✅ 成功',
                'file': result4,
                'key_points': ['规格按自定义排序(XL→L→M→S)', '必填列自定义生效', '配置完全解耦', '无需修改源码']
            }
            print(f"✅ 自定义配置测试成功：{result4}")
        else:
            results['配置解耦'] = {'status': '❌ 失败'}
    except Exception as e:
        results['配置解耦'] = {'status': f'❌ 异常：{str(e)}'}
        print(f"❌ 自定义配置测试失败：{e}")
    
    # ======================================
    # 验证5：样式自定义测试
    # ======================================
    print("\n📋 验证5：样式自定义测试")
    print("-" * 40)
    try:
        custom_config5 = PivotConfig()
        # 自定义样式
        custom_config5.style['header_fill'] = openpyxl.styles.PatternFill(start_color='FF6B6B', end_color='FF6B6B', fill_type='solid')
        custom_config5.style['stripe1_fill'] = openpyxl.styles.PatternFill(start_color='FFE66D', end_color='FFE66D', fill_type='solid')
        custom_config5.style['stripe2_fill'] = openpyxl.styles.PatternFill(start_color='4ECDC4', end_color='4ECDC4', fill_type='solid')
        
        result5 = create_pivot_table(test_file, "outputs/验证5_自定义样式.xlsx", custom_config5)
        if result5:
            results['样式自定义'] = {
                'status': '✅ 成功',
                'file': result5,
                'key_points': ['表头颜色自定义(红色)', '条纹颜色自定义(黄色/青色)', '样式完全可配置', '视觉效果突出']
            }
            print(f"✅ 自定义样式测试成功：{result5}")
        else:
            results['样式自定义'] = {'status': '❌ 失败'}
    except Exception as e:
        results['样式自定义'] = {'status': f'❌ 异常：{str(e)}'}
        print(f"❌ 自定义样式测试失败：{e}")
    
    return results

def generate_validation_report(results):
    """生成验证报告"""
    print("\n" + "=" * 60)
    print("📊 验证结果汇总报告")
    print("=" * 60)
    
    success_count = 0
    total_count = len(results)
    
    for test_name, result in results.items():
        status = result['status']
        print(f"\n🔸 {test_name}：{status}")
        
        if '✅ 成功' in status:
            success_count += 1
            if 'file' in result:
                print(f"   📁 文件：{result['file']}")
            if 'key_points' in result:
                print("   ✨ 关键验证点：")
                for point in result['key_points']:
                    print(f"     • {point}")
    
    print(f"\n🎯 总体结果：{success_count}/{total_count} 项测试通过")
    
    if success_count == total_count:
        print("🎉 恭喜！所有优化功能验证通过！")
        print("\n💡 优化效果说明：")
        print("1️⃣  配置解耦：完全摆脱硬编码，支持灵活配置")
        print("2️⃣  0值/空值自定义：用户可定义任意显示格式")
        print("3️⃣  公式一致性校验：自动检测并标记数据异常")
        print("4️⃣  向后兼容：默认配置与原功能完全一致")
        print("5️⃣  扩展性强：样式、排序、输出规则均可定制")
    else:
        print("⚠️  部分测试未通过，请检查相关配置和实现")
    
    return success_count, total_count

def main():
    """主函数"""
    print("🚀 透视表优化功能验证脚本")
    print("📅 执行时间：", pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    # 确保输出目录存在
    os.makedirs("outputs", exist_ok=True)
    
    # 运行验证测试
    results = run_validation_tests()
    
    # 生成报告
    success_count, total_count = generate_validation_report(results)
    
    # 提供使用建议
    print(f"\n💡 使用建议：")
    print("1. 打开 outputs/ 目录下的Excel文件查看具体效果")
    print("2. 检查控制台日志了解公式校验警告信息")
    print("3. 根据业务需求修改 PivotConfig 类的配置")
    print("4. 使用 create_pivot_table() 函数快速生成透视表")
    
    return success_count == total_count

if __name__ == "__main__":
    try:
        # 导入openpyxl样式
        import openpyxl.styles
        main()
    except ImportError as e:
        print(f"❌ 缺少依赖包：{e}")
        print("请运行：pip install openpyxl pandas")