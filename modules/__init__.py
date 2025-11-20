# 导入所有模块，使它们可以通过modules包访问
from . import data_cleaner
from . import quantity_extractor
from . import field_splitter
from . import color_pattern
from . import spec_parser
from . import type_extractor
from . import excel_validator
from . import data_merger
from .error_handler import ErrorAggregator

# 导入透视表模块
from .pivot_table_module import PivotTableModule, PivotConfig, ValueFieldConfig, StaticPivotTableGenerator
# 导入静态透视表系统模块
from .static_pivot_module import StaticPivotModule
# 导入优化后的静态数据透视表生成器
try:
    from .pivot_table_module.static_pivot_generator import StaticPivotTableGenerator as OptimizedStaticPivotGenerator, PivotConfig as OptimizedPivotConfig, create_pivot_table
    # 为兼容性提供别名
    OptimizedPivotGenerator = OptimizedStaticPivotGenerator
except ImportError:
    OptimizedStaticPivotGenerator = None
    OptimizedPivotConfig = None
    create_pivot_table = None
    OptimizedPivotGenerator = None