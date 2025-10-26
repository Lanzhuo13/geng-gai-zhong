# Copilot / AI Agent 说明 — 商品信息智能解析系统

以下是让 AI 编码代理迅速在此代码库中高效工作的要点、约定与示例。请把这些视为“快速上下文包”，用以减少来回询问。

核心架构（大局观）
- 主控制器：`main_large_data.py::LargeDataProcessor`。它按顺序执行：读取（`ExcelValidator`）→ 清洗（`data_cleaner`）→ 抽取（`quantity_extractor`/`field_splitter`/`color_pattern`/`spec_parser`/`type_extractor`）→ 合并（`data_merger`）→ 保存/透视表（`pivot_table_module`）。
- 配置中心：`config/config_manager.py::config_manager`（单例）。所有规则与路径应通过该对象读取/修改。优先读取 `config/unified_config.json`，兼容 `type_config.json` 与 `quantity_config.py`。
- I/O 约定：输入放 `inputs/`（常见子目录 `inputs/表格备货单/`），输出放 `outputs/`，日志写入 `outputs/large_data_processing.log`。

模块/接口约定（项目特有）
- 处理模块（位于 `modules/`）普遍遵循函数签名：fn(df: pandas.DataFrame, error_handler) -> pandas.DataFrame。示例：`data_cleaner.clean_data(df, error_handler)` 返回清洗后的 DataFrame。
- 有两个清洗风格：返回新 DataFrame（`clean_data`）与原地修改（`clean_data_inplace`）。修改时注意选择正确的函数以避免不必要复制。
- 错误收集使用 `modules.error_handler.ErrorAggregator`，调用者会把该实例传入各模块以记录行级错误（字段 `原始行号` 用于定位）。

配置与常见修改点（具体文件）
- 路径/列映射：`config/config_manager.py` 中 `column_mappings` 控制列名别名映射（data_cleaner 使用该映射）。修改映射请优先改 `config/unified_config.json`。
- 类型规则：`config/type_config.json` 或通过 `config_manager.get('type_rules')` 获取。`modules/type_extractor.py` 期望配置为 {目标类型: [关键词组合,...]}，内部会做兼容性转换。
- 数量提取策略：存在 `config/quantity_config.py`，`config_manager` 会兼容导入旧版 Python 配置。

运行与调试快速提示
- 推荐小白方式：双击 `运行系统.bat`（会在 Windows 下执行相同入口）。
- 命令行：在项目根目录运行：
  - python main_large_data.py
  - 调整并发/块大小：修改 `LargeDataProcessor(chunk_size=..., max_workers=...)` 或在 `config/unified_config.json` 的 `processing_settings` 中修改。
- 验证输入：`modules/excel_validator.ExcelValidator.get_excel_file(input_path)` 支持：None/文件路径/文件夹（会自动选择最新 Excel 文件）。注意它会抛出 FileNotFoundError 或 ValueError，AI 修改时不要吞掉这些异常，除非有明确替代流程。

代码风格与约定（项目特殊点）
- 列名使用中文（例如 `宝贝名称`, `宝贝规格`, `数量`, `原始行号`）。新功能应遵循中文列名约定并在 `config` 中提供映射。
- 模块应避免修改全局状态，首选函数式接口（接收 df，返回 df），或提供明确的原地版本命名（如 `*_inplace`）。
- 并行化注意：`main_large_data.py` 使用 `ProcessPoolExecutor` 提交 `self.process_chunk_parallel`。保持提交函数可序列化（避免捕获非序列化的闭包或打开的文件句柄）。

常见修复示例（可直接应用的改动范例）
- 添加新的类型规则：编辑 `config/unified_config.json` 中 `type_rules`，格式示例：
  {
    "连衣裙": ["连衣裙+短袖", "连衣裙+长袖"]
  }
- 新的列别名：在 `config/unified_config.json` 的 `column_mappings.data_cleaner` 下添加别名列表，`data_cleaner` 会自动使用。

要点回顾（快速核对清单）
- 输入文件位置：`inputs/`（或通过 `config_manager.get('file_paths')` 覆盖）
- 模块签名：保持 (df, error_handler) -> df
- 配置优先级：`unified_config.json` > `type_config.json` > `quantity_config.py` > 默认配置
- 日志与输出：`outputs/large_data_processing.log` 和 `outputs/解析结果_*.xlsx`

如果某处信息不完整或你要我把说明合并到已有 `.github/copilot-instructions.md`（若仓库已有旧版），请指出旧文件路径或粘贴内容；我会智能合并并保留原有有效条目。

—— 结束 ——

请审阅这份草稿并指出想要补充的具体区域（例如：更多模块签名示例、错误处理约定、或 CI/格式化命令）。
