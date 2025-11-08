import os
import glob
import shutil
import pandas as pd
import datetime
from modules.pivot_table_module import pivot_module

def make_sample_df():
	# 构造示例数据（包含备注列用于筛选测试）
	data = [
		{'类型': '连衣裙', '图案': '碎花', '颜色': '红', '规格': 'S', '数量': 2, '备注': 'a'},
		{'类型': '连衣裙', '图案': '碎花', '颜色': '红', '规格': 'M', '数量': 3, '备注': 'b'},
		{'类型': '连衣裙', '图案': '碎花', '颜色': '红', '规格': 'M', '数量': 1, '备注': 'c'},
		{'类型': '上衣',   '图案': '条纹', '颜色': '蓝', '规格': 'L', '数量': 5, '备注': 'd'},
	]
	return pd.DataFrame(data)

def test_create_pivot_and_file_generation(tmp_path):
	# 准备目录
	project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
	outputs_dir = os.path.join(project_root, 'outputs')
	if os.path.exists(outputs_dir):
		# 保持干净环境：删除旧 outputs 中以 测试产生 的文件（只删除本测试可识别的模式）
		for f in glob.glob(os.path.join(outputs_dir, '数据透视表_格式一致_*.xlsx')):
			try:
				os.remove(f)
			except:
				pass
	else:
		os.makedirs(outputs_dir, exist_ok=True)

	df = make_sample_df()

	# 调用透视表生成（会在 outputs/ 生成文件）
	pivot = pivot_module.create_pivot_table(df)

	# 验证透视表聚合结果（值为数量求和）
	assert pivot.loc[('连衣裙', '碎花', '红'), 'M'] == 4
	assert pivot.loc[('上衣', '条纹', '蓝'), 'L'] == 5

	# 验证输出文件存在
	files = glob.glob(os.path.join(outputs_dir, '数据透视表_格式一致_*.xlsx'))
	assert len(files) >= 1, "未找到生成的透视表文件"

	# 清理（保留文件以便人工检查可注释掉）
	# for f in files:
	#     os.remove(f)

def test_add_pivot_to_existing(tmp_path):
	# 准备目录与临时文件
	project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
	outputs_dir = os.path.join(project_root, 'outputs')
	os.makedirs(outputs_dir, exist_ok=True)

	ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
	temp_file = os.path.join(outputs_dir, f'test_input_{ts}.xlsx')

	# 写入 '解析数据' sheet（模拟 save_large_excel 的输出）
	df = make_sample_df()
	df.to_excel(temp_file, sheet_name='解析数据', index=False)

	# 调用在现有文件上添加透视表
	result = pivot_module.add_pivot_to_existing(temp_file)
	assert result is True, "向现有文件添加透视表失败"

	# 验证工作簿包含透视表sheet
	import openpyxl
	wb = openpyxl.load_workbook(temp_file)
	assert '商品报表透视表' in wb.sheetnames

	# 清理临时文件
	try:
		os.remove(temp_file)
	except:
		pass
