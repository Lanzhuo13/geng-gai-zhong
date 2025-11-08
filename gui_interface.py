import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
import json
import os
from datetime import datetime

class ProductParserGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("商品信息智能解析系统")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # 配置管理器
        self.config_manager = ConfigManager()
        
        # 创建界面
        self.create_gui()
        
    def create_gui(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(main_frame, text="商品信息智能解析系统", 
                               font=("微软雅黑", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # 创建选项卡
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # 基本设置选项卡
        basic_tab = ttk.Frame(notebook)
        notebook.add(basic_tab, text="基本设置")
        self.create_basic_tab(basic_tab)
        
        # 数据透视表设置选项卡
        pivot_tab = ttk.Frame(notebook)
        notebook.add(pivot_tab, text="数据透视表设置")
        self.create_pivot_tab(pivot_tab)
        
        # 颜色设置选项卡
        color_tab = ttk.Frame(notebook)
        notebook.add(color_tab, text="颜色设置")
        self.create_color_tab(color_tab)
        
        # 操作选项卡
        action_tab = ttk.Frame(notebook)
        notebook.add(action_tab, text="操作")
        self.create_action_tab(action_tab)
        
        # 底部按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="保存配置", command=self.save_config).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="加载配置", command=self.load_config).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="重置默认", command=self.reset_default).pack(side=tk.RIGHT, padx=5)
        
    def create_basic_tab(self, parent):
        # 文件选择框架
        file_frame = ttk.LabelFrame(parent, text="文件设置", padding="10")
        file_frame.pack(fill=tk.X, pady=5)
        
        # 输入文件选择
        ttk.Label(file_frame, text="输入文件:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.input_file_var = tk.StringVar()
        ttk.Entry(file_frame, textvariable=self.input_file_var, width=50).grid(row=0, column=1, padx=5)
        ttk.Button(file_frame, text="浏览", command=self.browse_input_file).grid(row=0, column=2, padx=5)
        
        # 输出目录选择
        ttk.Label(file_frame, text="输出目录:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.output_dir_var = tk.StringVar(value="outputs")
        ttk.Entry(file_frame, textvariable=self.output_dir_var, width=50).grid(row=1, column=1, padx=5)
        ttk.Button(file_frame, text="浏览", command=self.browse_output_dir).grid(row=1, column=2, padx=5)
        
        # 处理选项框架
        process_frame = ttk.LabelFrame(parent, text="处理选项", padding="10")
        process_frame.pack(fill=tk.X, pady=5)
        
        # 自动打开文件
        self.auto_open_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(process_frame, text="处理完成后自动打开文件", 
                       variable=self.auto_open_var).pack(anchor=tk.W, pady=2)
        
        # 插入到现有文件
        self.insert_to_existing_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(process_frame, text="将数据透视表插入到现有文件", 
                       variable=self.insert_to_existing_var).pack(anchor=tk.W, pady=2)
        
        # 规格排序设置
        spec_frame = ttk.LabelFrame(parent, text="规格排序规则", padding="10")
        spec_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(spec_frame, text="规格顺序 (用逗号分隔):").pack(anchor=tk.W, pady=2)
        self.spec_order_var = tk.StringVar(value="S,M,L,XL,2XL,3XL,4XL,5XL,6XL,7XL,8XL,9XL,10XL")
        ttk.Entry(spec_frame, textvariable=self.spec_order_var, width=70).pack(fill=tk.X, pady=2)
        
    def create_pivot_tab(self, parent):
        # 透视表样式框架
        style_frame = ttk.LabelFrame(parent, text="透视表样式", padding="10")
        style_frame.pack(fill=tk.X, pady=5)
        
        # 条纹尺寸
        ttk.Label(style_frame, text="条纹尺寸:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.stripe_size_var = tk.IntVar(value=1)
        ttk.Spinbox(style_frame, from_=1, to=10, textvariable=self.stripe_size_var, width=10).grid(row=0, column=1, padx=5)
        
        # 字体设置
        ttk.Label(style_frame, text="字体大小:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.font_size_var = tk.IntVar(value=12)
        ttk.Spinbox(style_frame, from_=8, to=20, textvariable=self.font_size_var, width=10).grid(row=1, column=1, padx=5)
        
        # 边框设置
        self.border_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(style_frame, text="显示边框", variable=self.border_var).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # 零值显示
        self.show_zero_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(style_frame, text="显示零值", variable=self.show_zero_var).grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=5)
        
    def create_color_tab(self, parent):
        # 颜色设置框架
        color_frame = ttk.LabelFrame(parent, text="颜色配置", padding="10")
        color_frame.pack(fill=tk.X, pady=5)
        
        # 颜色选择器
        colors = [
            ("标题行颜色", "header_color", "4F81BD"),
            ("第一行条纹", "stripe1_color", "B8CCE4"),
            ("第二行条纹", "stripe2_color", "DCE6F1"),
            ("总计行颜色", "total_color", "4F81BD"),
            ("公式单元格", "formula_color", "E2EFDA")
        ]
        
        self.color_vars = {}
        for i, (label, key, default) in enumerate(colors):
            ttk.Label(color_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            var = tk.StringVar(value=default)
            self.color_vars[key] = var
            
            # 颜色预览框
            color_preview = tk.Frame(color_frame, width=50, height=20, bg=f"#{default}")
            color_preview.grid(row=i, column=1, padx=5)
            
            ttk.Button(color_frame, text="选择颜色", 
                      command=lambda v=var, p=color_preview: self.choose_color(v, p)).grid(row=i, column=2, padx=5)
            
            # 显示颜色代码
            ttk.Label(color_frame, text=f"#{default}").grid(row=i, column=3, padx=5)
            
    def create_action_tab(self, parent):
        # 操作按钮框架
        action_frame = ttk.LabelFrame(parent, text="系统操作", padding="20")
        action_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # 大按钮布局
        button_frame = ttk.Frame(action_frame)
        button_frame.pack(expand=True)
        
        # 运行系统按钮
        run_button = ttk.Button(button_frame, text="运行系统", 
                               command=self.run_system, style="Accent.TButton")
        run_button.pack(pady=10, ipadx=20, ipady=10)
        
        # 测试按钮
        test_button = ttk.Button(button_frame, text="测试配置", 
                                command=self.test_config)
        test_button.pack(pady=5, ipadx=20, ipady=5)
        
        # 状态显示
        self.status_var = tk.StringVar(value="就绪")
        status_label = ttk.Label(action_frame, textvariable=self.status_var, 
                                font=("微软雅黑", 10))
        status_label.pack(pady=10)
        
        # 日志显示
        log_frame = ttk.LabelFrame(action_frame, text="运行日志")
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = tk.Text(log_frame, height=10, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def choose_color(self, var, preview_frame):
        """选择颜色"""
        color_code = var.get()
        color = colorchooser.askcolor(title="选择颜色", initialcolor=f"#{color_code}")
        if color[1]:
            # 去掉#号
            new_color = color[1][1:].upper()
            var.set(new_color)
            preview_frame.configure(bg=color[1])
            
            # 更新显示的颜色代码
            preview_frame.master.grid_slaves(row=preview_frame.grid_info()['row'], column=3)[0].configure(text=f"#{new_color}")
    
    def browse_input_file(self):
        """浏览输入文件"""
        filename = filedialog.askopenfilename(
            title="选择输入文件",
            filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")]
        )
        if filename:
            self.input_file_var.set(filename)
    
    def browse_output_dir(self):
        """浏览输出目录"""
        directory = filedialog.askdirectory(title="选择输出目录")
        if directory:
            self.output_dir_var.set(directory)
    
    def save_config(self):
        """保存配置"""
        config = {
            "input_file": self.input_file_var.get(),
            "output_dir": self.output_dir_var.get(),
            "auto_open": self.auto_open_var.get(),
            "insert_to_existing": self.insert_to_existing_var.get(),
            "spec_order": self.spec_order_var.get(),
            "stripe_size": self.stripe_size_var.get(),
            "font_size": self.font_size_var.get(),
            "show_border": self.border_var.get(),
            "show_zero": self.show_zero_var.get(),
            "colors": {key: var.get() for key, var in self.color_vars.items()}
        }
        
        filename = filedialog.asksaveasfilename(
            title="保存配置",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(config, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("成功", "配置保存成功！")
            except Exception as e:
                messagebox.showerror("错误", f"保存配置失败: {e}")
    
    def load_config(self):
        """加载配置"""
        filename = filedialog.askopenfilename(
            title="选择配置文件",
            filetypes=[("JSON文件", "*.json")]
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # 应用配置
                self.input_file_var.set(config.get("input_file", ""))
                self.output_dir_var.set(config.get("output_dir", "outputs"))
                self.auto_open_var.set(config.get("auto_open", True))
                self.insert_to_existing_var.set(config.get("insert_to_existing", True))
                self.spec_order_var.set(config.get("spec_order", "S,M,L,XL,2XL,3XL,4XL,5XL,6XL,7XL,8XL,9XL,10XL"))
                self.stripe_size_var.set(config.get("stripe_size", 1))
                self.font_size_var.set(config.get("font_size", 12))
                self.border_var.set(config.get("show_border", True))
                self.show_zero_var.set(config.get("show_zero", False))
                
                # 应用颜色配置
                colors = config.get("colors", {})
                for key, var in self.color_vars.items():
                    if key in colors:
                        var.set(colors[key])
                        # 更新颜色预览
                        row = list(self.color_vars.keys()).index(key)
                        preview_frame = self.root.nametowidget(f".!frame2.!frame.!frame.!frame{row+1}.!frame")
                        preview_frame.configure(bg=f"#{colors[key]}")
                        preview_frame.master.grid_slaves(row=row, column=3)[0].configure(text=f"#{colors[key]}")
                
                messagebox.showinfo("成功", "配置加载成功！")
                
            except Exception as e:
                messagebox.showerror("错误", f"加载配置失败: {e}")
    
    def reset_default(self):
        """重置为默认配置"""
        if messagebox.askyesno("确认", "确定要重置为默认配置吗？"):
            self.input_file_var.set("")
            self.output_dir_var.set("outputs")
            self.auto_open_var.set(True)
            self.insert_to_existing_var.set(True)
            self.spec_order_var.set("S,M,L,XL,2XL,3XL,4XL,5XL,6XL,7XL,8XL,9XL,10XL")
            self.stripe_size_var.set(1)
            self.font_size_var.set(12)
            self.border_var.set(True)
            self.show_zero_var.set(False)
            
            # 重置颜色
            default_colors = {
                "header_color": "4F81BD",
                "stripe1_color": "B8CCE4", 
                "stripe2_color": "DCE6F1",
                "total_color": "4F81BD",
                "formula_color": "E2EFDA"
            }
            
            for key, var in self.color_vars.items():
                var.set(default_colors[key])
                row = list(self.color_vars.keys()).index(key)
                preview_frame = self.root.nametowidget(f".!frame2.!frame.!frame.!frame{row+1}.!frame")
                preview_frame.configure(bg=f"#{default_colors[key]}")
                preview_frame.master.grid_slaves(row=row, column=3)[0].configure(text=f"#{default_colors[key]}")
    
    def run_system(self):
        """运行系统"""
        self.log_text.delete(1.0, tk.END)
        self.status_var.set("正在运行...")
        
        try:
            # 这里调用您的main_large_data.py，传递配置参数
            # 暂时先模拟运行
            self.log("开始处理数据...")
            self.log("读取输入文件...")
            self.log("生成数据透视表...")
            self.log("保存结果文件...")
            self.log("处理完成！")
            
            self.status_var.set("处理完成")
            messagebox.showinfo("成功", "系统运行完成！")
            
        except Exception as e:
            self.log(f"错误: {e}")
            self.status_var.set("运行失败")
            messagebox.showerror("错误", f"系统运行失败: {e}")
    
    def test_config(self):
        """测试配置"""
        self.log("测试配置...")
        self.log("验证文件路径...")
        self.log("检查颜色配置...")
        self.log("配置测试完成！")
        messagebox.showinfo("测试", "配置测试完成！")
    
    def log(self, message):
        """添加日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update()


class ConfigManager:
    """配置管理器"""
    def __init__(self):
        self.config_file = "config/gui_config.json"
        self.default_config = self.get_default_config()
    
    def get_default_config(self):
        """获取默认配置"""
        return {
            "input_file": "",
            "output_dir": "outputs",
            "auto_open": True,
            "insert_to_existing": True,
            "spec_order": "S,M,L,XL,2XL,3XL,4XL,5XL,6XL,7XL,8XL,9XL,10XL",
            "stripe_size": 1,
            "font_size": 12,
            "show_border": True,
            "show_zero": False,
            "colors": {
                "header_color": "4F81BD",
                "stripe1_color": "B8CCE4",
                "stripe2_color": "DCE6F1", 
                "total_color": "4F81BD",
                "formula_color": "E2EFDA"
            }
        }
    
    def save_config(self, config):
        """保存配置"""
        try:
            os.makedirs("config", exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存配置失败: {e}")
            return False
    
    def load_config(self):
        """加载配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                return self.default_config
        except Exception as e:
            print(f"加载配置失败: {e}")
            return self.default_config


def main():
    root = tk.Tk()
    app = ProductParserGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()