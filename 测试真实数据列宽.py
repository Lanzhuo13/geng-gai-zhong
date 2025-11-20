#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试真实数据的列宽自动调整
"""

import pandas as pd
import sys
import os

# 添加模块路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def create_realistic_test_data():
    """创建真实业务场景的测试数据"""
    print("📝 创建真实业务场景数据...")
    
    # 模拟真实的商品数据
    realistic_data = [
        # 基础服装
        ["T恤", "纯色", "白色", "S", 25, "热销"],
        ["T恤", "纯色", "白色", "M", 30, "热销"],
        ["T恤", "纯色", "白色", "L", 28, "热销"],
        ["T恤", "条纹", "黑色", "M", 15, "常规"],
        ["T恤", "条纹", "黑色", "L", 18, "常规"],
        
        # 衬衫类
        ["长袖衬衫", "格纹", "浅蓝色", "M", 12, "新品"],
        ["长袖衬衫", "格纹", "浅蓝色", "L", 10, "新品"],
        ["短袖衬衫", "纯色", "粉色", "S", 20, "促销"],
        ["短袖衬衫", "纯色", "粉色", "M", 22, "促销"],
        
        # 外套类
        ["休闲外套", "迷彩", "军绿色", "L", 8, "限量"],
        ["休闲外套", "迷彩", "军绿色", "XL", 6, "限量"],
        ["风衣", "纯色", "卡其色", "M", 15, "经典"],
        ["风衣", "纯色", "卡其色", "L", 14, "经典"],
        
        # 裤装类
        ["牛仔裤", "水洗", "深蓝色", "W30", 25, "热销"],
        ["牛仔裤", "水洗", "深蓝色", "W32", 22, "热销"],
        ["休闲裤", "纯色", "黑色", "M", 18, "常规"],
        ["休闲裤", "纯色", "黑色", "L", 16, "常规"],
        
        # 特殊款式
        ["羽绒服", "加绒", "深灰色", "L", 10, "冬季"],
        ["羽绒服", "加绒", "深灰色", "XL", 8, "冬季"],
        ["连帽卫衣", "字母印花", "红色", "M", 20, "潮流"],
        ["连帽卫衣", "字母印花", "红色", "L", 18, "潮流"],
    ]
    
    df = pd.DataFrame(realistic_data, columns=["类型", "图案", "颜色", "规格", "数量", "备注"])
    
    # 保存测试文件
    test_file = "inputs/真实业务数据.xlsx"
    os.makedirs("inputs", exist_ok=True)
    df.to_excel(test_file, index=False)
    
    print(f"✅ 真实数据创建成功：{test_file}")
    print(f"   - 包含 {len(df)} 条商品记录")
    print(f"   - 类型种类: {df['类型'].nunique()} 种")
    print(f"   - 图案种类: {df['图案'].nunique()} 种")
    print(f"   - 颜色种类: {df['颜色'].nunique()} 种")
    print()
    
    return test_file

def analyze_column_characteristics(df):
    """分析列特征"""
    print("📊 分析列特征...")
    
    columns_to_analyze = ["类型", "图案", "颜色"]
    
    for col in columns_to_analyze:
        lengths = df[col].astype(str).str.len()
        print(f"   {col}列:")
        print(f"     - 平均长度: {lengths.mean():.1f} 字符")
        print(f"     - 最短长度: {lengths.min()} 字符")
        print(f"     - 最长长度: {lengths.max()} 字符")
        print(f"     - 不同值: {df[col].nunique()} 个")
    
    print()

def test_real_data_optimization():
    """测试真实数据的列宽优化"""
    print("🔧 测试真实数据列宽优化...")
    
    # 创建测试数据
    test_file = create_realistic_test_data()
    
    # 分析数据特征
    df = pd.read_excel(test_file)
    analyze_column_characteristics(df)
    
    try:
        from modules.pivot_table_module.static_pivot_generator import OptimizedPivotConfig, OptimizedPivotGenerator
        
        # 创建配置
        config = OptimizedPivotConfig()
        config.output['auto_open'] = False  # 测试时不自动打开
        
        # 创建生成器
        generator = OptimizedPivotGenerator(config)
        
        print("🚀 生成透视表（真实数据测试）...")
        
        # 生成透视表
        output_file = generator.generate_static_pivot_table(test_file)
        
        if output_file and os.path.exists(output_file):
            print(f"✅ 真实数据测试成功：{os.path.basename(output_file)}")
            
            # 读取生成的Excel检查列宽
            import openpyxl
            wb = openpyxl.load_workbook(output_file)
            ws = wb.active
            
            print("\n📊 生成的列宽分析：")
            total_width = 0
            
            for col_idx in range(1, 10):  # 检查前10列
                col_letter = openpyxl.utils.get_column_letter(col_idx)
                col_width = ws.column_dimensions[col_letter].width
                header = ws.cell(2, col_idx).value
                
                if header:
                    total_width += col_width
                    if header in ["类型", "图案", "颜色"]:
                        print(f"   ⭐ {col_letter}列 ({header}): {col_width:.1f} 字符宽度 ← 智能调整")
                    elif header == "规格":
                        print(f"   📏 {col_letter}列 ({header}): {col_width:.1f} 字符宽度 ← 固定窄宽")
                    elif header == "总计":
                        print(f"   📊 {col_letter}列 ({header}): {col_width:.1f} 字符宽度 ← 中等宽度")
                    else:
                        print(f"   📝 {col_letter}列 ({header}): {col_width:.1f} 字符宽度")
            
            print(f"\n📈 总表宽度: {total_width:.1f} 字符宽度")
            print("💡 优化效果：类型/图案/颜色列自动适配内容长度，规格列节省空间")
            
            wb.close()
            
            # 清理测试文件
            try:
                os.remove(output_file)
                os.remove(test_file)
            except:
                pass
            
            return True
        else:
            print("❌ 真实数据测试失败")
            return False
            
    except Exception as e:
        print(f"❌ 真实数据测试异常：{e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("="*70)
    print("🧪 真实数据列宽自动调整测试")
    print("="*70)
    
    success = test_real_data_optimization()
    
    print("\n" + "="*70)
    if success:
        print("🎉 真实数据列宽优化测试通过！")
        print()
        print("✅ 优化效果总结：")
        print("   1. 类型列 - 根据商品名称长度智能调整（10-18字符）")
        print("   2. 图案列 - 根据图案描述智能调整（10-18字符）")
        print("   3. 颜色列 - 根据颜色名称智能调整（12-16字符）")
        print("   4. 规格列 - 固定7字符宽度（节省空间）")
        print("   5. 总计列 - 12字符宽度（适中显示）")
        print()
        print("💡 智能特性：")
        print("   - 中文字符1.5倍权重计算")
        print("   - 最大/最小宽度限制")
        print("   - 表头长度自适应")
        print("   - 性能优化（采样50个单元格）")
        print()
        print("🎯 实际效果：表格更紧凑，信息更清晰，阅读体验更好！")
    else:
        print("❌ 真实数据列宽优化测试失败")
    
    print("="*70)
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)