#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
兰城供水管网数据分析软件
Lancheng Water Supply Network Data Analysis Software

功能特点：
- 图形用户界面，操作简单直观
- 支持Excel数据文件导入
- 自动数据清洗和预处理
- 多维度数据分析（压力、流量、用水量等）
- 专业可视化图表生成
- 自动化报告生成
- 异常检测和趋势分析

作者：尹丽、蒙立昆
版本：1.0.1
日期：2025年
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import seaborn as sns
import os
import sys
from datetime import datetime, timedelta
import threading
import warnings
import gc  # 垃圾回收
import psutil  # 系统资源监控
warnings.filterwarnings('ignore')

# 导入自定义模块
try:
    from 高级数据分析模块 import AdvancedWaterNetworkAnalyzer
    from 可视化图表生成器 import WaterNetworkVisualizer
    ADVANCED_MODULES_AVAILABLE = True
except ImportError:
    ADVANCED_MODULES_AVAILABLE = False
    print("警告：高级分析模块未找到，将使用基础功能")

# 设置中文字体支持 - 使用Windows最通用字体
plt.rcParams['font.sans-serif'] = ['SimSun', 'SimHei', 'Microsoft YaHei', 'NSimSun', 'FangSong', 'KaiTi', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class WaterNetworkAnalyzer:
    def __init__(self, root):
        self.root = root
        self.data = None
        self.processed_data = None
        self.results = {}
        self.charts = {}
        self.file_path = ""
        self.output_dir = ""
        
        # 性能监控
        self.memory_usage = 0
        self.processing_time = 0
        
        self.setup_ui()
        self.create_widgets()
        
        # 添加窗口关闭事件处理
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def on_closing(self):
        """窗口关闭时的清理工作"""
        try:
            # 清理内存
            if hasattr(self, 'data') and self.data is not None:
                del self.data
            if hasattr(self, 'processed_data') and self.processed_data is not None:
                del self.processed_data
            if hasattr(self, 'results'):
                del self.results
            if hasattr(self, 'charts'):
                del self.charts
            
            # 强制垃圾回收
            gc.collect()
            
            # 关闭所有matplotlib图形
            plt.close('all')
            
        except Exception as e:
            print(f"清理资源时出错: {e}")
        finally:
            self.root.destroy()

    def create_widgets(self):
        """创建主界面"""
        # 主标题
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill='x', padx=10, pady=5)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="兰城供水管网数据分析软件", 
                              font=('Microsoft YaHei', 20, 'bold'), 
                              fg='white', bg='#2c3e50')
        title_label.pack(expand=True)
        
        subtitle_label = tk.Label(title_frame, text="Lancheng Water Supply Network Data Analysis Software", 
                                 font=('Arial', 12), 
                                 fg='#ecf0f1', bg='#2c3e50')
        subtitle_label.pack()
        
        # 创建主要内容区域
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # 左侧控制面板
        self.create_control_panel(main_frame)
        
        # 右侧结果显示区域
        self.create_results_panel(main_frame)
        
    def create_control_panel(self, parent):
        """创建左侧控制面板"""
        control_frame = tk.LabelFrame(parent, text="控制面板", font=('Microsoft YaHei', 12, 'bold'),
                                     bg='#f0f0f0', fg='#2c3e50', padx=10, pady=10)
        control_frame.pack(side='left', fill='y', padx=(0, 5))
        
        # 文件选择区域
        file_frame = tk.LabelFrame(control_frame, text="1. 数据文件选择", 
                                  font=('Microsoft YaHei', 10, 'bold'), bg='#f0f0f0')
        file_frame.pack(fill='x', pady=5)
        
        self.file_label = tk.Label(file_frame, text="未选择文件", 
                                  font=('Microsoft YaHei', 9), bg='#f0f0f0', fg='#7f8c8d')
        self.file_label.pack(pady=5)
        
        select_btn = tk.Button(file_frame, text="选择Excel文件", 
                              command=self.select_file,
                              font=('Microsoft YaHei', 10), 
                              bg='#3498db', fg='white', 
                              relief='flat', padx=20, pady=5)
        select_btn.pack(pady=5)
        
        # 分析选项区域
        options_frame = tk.LabelFrame(control_frame, text="2. 分析选项", 
                                     font=('Microsoft YaHei', 10, 'bold'), bg='#f0f0f0')
        options_frame.pack(fill='x', pady=5)
        
        # 分析选项复选框
        self.analysis_options = {
            'data_quality': tk.BooleanVar(value=True),
            'basic_stats': tk.BooleanVar(value=True),
            'pressure_analysis': tk.BooleanVar(value=True),
            'flow_analysis': tk.BooleanVar(value=True),
            'time_series': tk.BooleanVar(value=True),
            'anomaly_detection': tk.BooleanVar(value=True),
            'correlation': tk.BooleanVar(value=True)
        }
        
        option_labels = {
            'data_quality': '数据质量检查',
            'basic_stats': '基础统计分析',
            'pressure_analysis': '压力趋势分析',
            'flow_analysis': '流量分析',
            'time_series': '时间序列分析',
            'anomaly_detection': '异常检测',
            'correlation': '相关性分析'
        }
        
        for key, label in option_labels.items():
            cb = tk.Checkbutton(options_frame, text=label, variable=self.analysis_options[key],
                               font=('Microsoft YaHei', 9), bg='#f0f0f0')
            cb.pack(anchor='w', pady=2)
        
        # 开始分析按钮
        analyze_btn = tk.Button(control_frame, text="基础分析", 
                               command=self.start_analysis,
                               font=('Microsoft YaHei', 12, 'bold'), 
                               bg='#27ae60', fg='white', 
                               relief='flat', padx=30, pady=10)
        analyze_btn.pack(pady=10)
        
        # 高级分析按钮
        if ADVANCED_MODULES_AVAILABLE:
            advanced_btn = tk.Button(control_frame, text="高级分析", 
                                   command=self.run_advanced_analysis,
                                   font=('Microsoft YaHei', 12, 'bold'), 
                                   bg='#8e44ad', fg='white', 
                                   relief='flat', padx=30, pady=10)
            advanced_btn.pack(pady=5)
        else:
            disabled_btn = tk.Button(control_frame, text="高级分析 (不可用)", 
                                   state='disabled',
                                   font=('Microsoft YaHei', 12, 'bold'), 
                                   bg='#95a5a6', fg='white', 
                                   relief='flat', padx=30, pady=10)
            disabled_btn.pack(pady=5)
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(control_frame, variable=self.progress_var, 
                                           maximum=100, length=200)
        self.progress_bar.pack(pady=10)
        
        # 状态标签
        self.status_label = tk.Label(control_frame, text="就绪", 
                                    font=('Microsoft YaHei', 9), 
                                    bg='#f0f0f0', fg='#27ae60')
        self.status_label.pack(pady=5)
        
    def create_results_panel(self, parent):
        """创建右侧结果显示面板"""
        results_frame = tk.LabelFrame(parent, text="分析结果", font=('Microsoft YaHei', 12, 'bold'),
                                     bg='#f0f0f0', fg='#2c3e50', padx=10, pady=10)
        results_frame.pack(side='right', fill='both', expand=True)
        
        # 创建标签页
        self.notebook = ttk.Notebook(results_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # 数据预览标签页
        self.data_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(self.data_frame, text='数据预览')
        
        # 统计结果标签页
        self.stats_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(self.stats_frame, text='统计结果')
        
        # 图表标签页
        self.charts_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(self.charts_frame, text='可视化图表')
        
        # 报告标签页
        self.report_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(self.report_frame, text='分析报告')
        
        # 初始化各标签页内容
        self.init_data_preview()
        self.init_stats_display()
        self.init_charts_display()
        self.init_report_display()
        
    def init_data_preview(self):
        """初始化数据预览标签页"""
        # 数据表格
        self.data_tree = ttk.Treeview(self.data_frame)
        self.data_tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 滚动条
        data_scrollbar_y = ttk.Scrollbar(self.data_frame, orient='vertical', command=self.data_tree.yview)
        data_scrollbar_y.pack(side='right', fill='y')
        self.data_tree.configure(yscrollcommand=data_scrollbar_y.set)
        
        data_scrollbar_x = ttk.Scrollbar(self.data_frame, orient='horizontal', command=self.data_tree.xview)
        data_scrollbar_x.pack(side='bottom', fill='x')
        self.data_tree.configure(xscrollcommand=data_scrollbar_x.set)
        
    def init_stats_display(self):
        """初始化统计结果显示"""
        self.stats_text = scrolledtext.ScrolledText(self.stats_frame, wrap=tk.WORD, 
                                                   font=('Consolas', 10), bg='white')
        self.stats_text.pack(fill='both', expand=True, padx=10, pady=10)
        
    def init_charts_display(self):
        """初始化图表显示"""
        # 图表选择框
        chart_control_frame = tk.Frame(self.charts_frame, bg='white')
        chart_control_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(chart_control_frame, text="选择图表:", font=('Microsoft YaHei', 10), 
                bg='white').pack(side='left')
        
        self.chart_var = tk.StringVar(value="压力趋势图")
        self.chart_combo = ttk.Combobox(chart_control_frame, textvariable=self.chart_var,
                                       values=["压力趋势图", "流量分析图", "相关性热图", "异常检测图"],
                                       state="readonly")
        self.chart_combo.pack(side='left', padx=10)
        self.chart_combo.bind('<<ComboboxSelected>>', self.on_chart_select)
        
        # 图表显示区域
        self.chart_frame = tk.Frame(self.charts_frame, bg='white')
        self.chart_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
    def init_report_display(self):
        """初始化reportedisplay"""
        # 报告工具栏
        report_toolbar = tk.Frame(self.report_frame, bg='white')
        report_toolbar.pack(fill='x', padx=10, pady=5)
        
        export_btn = tk.Button(report_toolbar, text="导出报告", 
                              command=self.export_report,
                              font=('Microsoft YaHei', 9), 
                              bg='#e74c3c', fg='white', relief='flat')
        export_btn.pack(side='right')
        
        # 报告内容
        self.report_text = scrolledtext.ScrolledText(self.report_frame, wrap=tk.WORD, 
                                                    font=('Microsoft YaHei', 10), bg='white')
        self.report_text.pack(fill='both', expand=True, padx=10, pady=5)
        
    def select_file(self):
        """选择Excel文件"""
        file_path = filedialog.askopenfilename(
            title="选择Excel数据文件",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
        )
        
        if file_path:
            self.file_path = file_path
            filename = os.path.basename(file_path)
            self.file_label.config(text=f"已选择: {filename}", fg='#27ae60')
            self.update_status("文件已选择，可以开始分析")
            
    def update_status(self, message):
        """更新状态信息"""
        self.status_label.config(text=message)
        self.root.update()
        
    def update_progress(self, value):
        """更新进度条"""
        self.progress_var.set(value)
        self.root.update()
        
    def start_analysis(self):
        """开始数据分析"""
        if not self.file_path:
            messagebox.showerror("错误", "请先选择Excel数据文件！")
            return
            
        # 在新线程中运行分析，避免界面冻结
        analysis_thread = threading.Thread(target=self.run_analysis)
        analysis_thread.daemon = True
        analysis_thread.start()
        
    def run_analysis(self):
        """运行完整的数据分析流程"""
        try:
            self.update_status("正在加载数据...")
            self.update_progress(10)
            
            # 1. 加载数据
            self.load_data()
            self.update_progress(20)
            
            # 2. 数据预处理
            self.update_status("正在进行数据预处理...")
            self.preprocess_data()
            self.update_progress(30)
            
            # 3. 数据质量检查
            if self.analysis_options['data_quality'].get():
                self.update_status("正在进行数据质量检查...")
                self.check_data_quality()
                self.update_progress(40)
            
            # 4. 基础统计分析
            if self.analysis_options['basic_stats'].get():
                self.update_status("正在进行基础统计分析...")
                self.basic_statistical_analysis()
                self.update_progress(50)
            
            # 5. 压力分析
            if self.analysis_options['pressure_analysis'].get():
                self.update_status("正在进行压力分析...")
                self.pressure_analysis()
                self.update_progress(60)
            
            # 6. 流量分析
            if self.analysis_options['flow_analysis'].get():
                self.update_status("正在进行流量分析...")
                self.flow_analysis()
                self.update_progress(70)
            
            # 7. 时间序列分析
            if self.analysis_options['time_series'].get():
                self.update_status("正在进行时间序列分析...")
                self.time_series_analysis()
                self.update_progress(80)
            
            # 8. 异常检测
            if self.analysis_options['anomaly_detection'].get():
                self.update_status("正在进行异常检测...")
                self.anomaly_detection()
                self.update_progress(90)
            
            # 9. 生成报告
            self.update_status("正在生成分析报告...")
            self.generate_report()
            self.update_progress(100)
            
            self.update_status("分析完成！")
            messagebox.showinfo("完成", "数据分析已完成！请查看各个标签页的结果。")
            
        except Exception as e:
            messagebox.showerror("错误", f"分析过程中出现错误：{str(e)}")
            self.update_status("分析失败")
            self.update_progress(0)
            
    def run_advanced_analysis(self):
        """运行高级分析"""
        if not ADVANCED_MODULES_AVAILABLE:
            messagebox.showwarning("功能不可用", "高级分析模块未安装，请检查模块文件")
            return
            
        if self.data is None:
            messagebox.showwarning("警告", "请先加载数据文件")
            return
            
        try:
            # 显示进度
            progress_window = tk.Toplevel(self.root)
            progress_window.title("高级分析进行中...")
            progress_window.geometry("400x150")
            progress_window.transient(self.root)
            progress_window.grab_set()
            
            progress_label = tk.Label(progress_window, text="正在进行高级数据分析，请稍候...")
            progress_label.pack(pady=20)
            
            progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
            progress_bar.pack(pady=10, padx=20, fill='x')
            progress_bar.start()
            
            progress_window.update()
            
            # 创建高级分析器
            analyzer = AdvancedWaterNetworkAnalyzer(self.data)
            
            # 运行完整分析
            results = analyzer.run_complete_analysis()
            
            # 生成报告
            report = analyzer.generate_comprehensive_report()
            
            # 关闭进度窗口
            progress_bar.stop()
            progress_window.destroy()
            
            # 显示结果
            self.show_advanced_results(report, results)
            
            # 生成可视化图表
            self.generate_advanced_charts(results)
            
            messagebox.showinfo("成功", "高级分析完成！")
            
        except Exception as e:
            if 'progress_window' in locals():
                progress_window.destroy()
            messagebox.showerror("错误", f"高级分析失败：{str(e)}")
            
    def show_advanced_results(self, report, results):
        """显示高级分析结果"""
        # 创建结果窗口
        result_window = tk.Toplevel(self.root)
        result_window.title("高级分析结果")
        result_window.geometry("800x600")
        
        # 创建笔记本控件
        notebook = ttk.Notebook(result_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 综合报告标签页
        report_frame = ttk.Frame(notebook)
        notebook.add(report_frame, text="综合报告")
        
        report_text = scrolledtext.ScrolledText(report_frame, wrap=tk.WORD)
        report_text.pack(fill='both', expand=True, padx=5, pady=5)
        report_text.insert('1.0', report)
        report_text.config(state='disabled')
        
        # 数据质量标签页
        if 'data_quality' in results:
            quality_frame = ttk.Frame(notebook)
            notebook.add(quality_frame, text="数据质量")
            
            quality_info = self.format_quality_results(results['data_quality'])
            quality_text = scrolledtext.ScrolledText(quality_frame, wrap=tk.WORD)
            quality_text.pack(fill='both', expand=True, padx=5, pady=5)
            quality_text.insert('1.0', quality_info)
            quality_text.config(state='disabled')
            
        # 异常检测标签页
        if 'anomaly_detection' in results:
            anomaly_frame = ttk.Frame(notebook)
            notebook.add(anomaly_frame, text="异常检测")
            
            anomaly_info = self.format_anomaly_results(results['anomaly_detection'])
            anomaly_text = scrolledtext.ScrolledText(anomaly_frame, wrap=tk.WORD)
            anomaly_text.pack(fill='both', expand=True, padx=5, pady=5)
            anomaly_text.insert('1.0', anomaly_info)
            anomaly_text.config(state='disabled')
            
    def format_quality_results(self, quality_results):
        """格式化数据质量结果"""
        text = "数据质量评估结果\n"
        text += "=" * 50 + "\n\n"
        
        text += f"总体评分: {quality_results['total_score']:.1f}/100\n"
        text += f"质量等级: {quality_results['quality_grade']}\n\n"
        
        text += "详细评分:\n"
        text += f"- 完整性: {quality_results['detailed_scores']['completeness']:.1f}/40\n"
        text += f"- 一致性: {quality_results['detailed_scores']['consistency']:.1f}/30\n"
        text += f"- 准确性: {quality_results['detailed_scores']['accuracy']:.1f}/30\n\n"
        
        text += "改进建议:\n"
        for i, rec in enumerate(quality_results['recommendations'], 1):
            text += f"{i}. {rec}\n"
            
        return text
        
    def format_anomaly_results(self, anomaly_results):
        """格式化异常检测结果"""
        text = "异常检测结果\n"
        text += "=" * 50 + "\n\n"
        
        for key, result in anomaly_results.items():
            if 'iqr' in key:
                var_name = key.replace('_iqr', '')
                text += f"{var_name} (IQR方法):\n"
                text += f"  异常值数量: {result['outliers_count']}\n"
                text += f"  异常值比例: {result['outliers_percentage']:.2f}%\n"
                text += f"  正常范围: [{result['lower_bound']:.3f}, {result['upper_bound']:.3f}]\n\n"
                
        return text
        
    def generate_advanced_charts(self, results):
        """生成高级图表"""
        if not ADVANCED_MODULES_AVAILABLE:
            return
            
        try:
            # 创建可视化器
            visualizer = WaterNetworkVisualizer(self.data, output_dir="高级分析图表")
            
            # 生成所有图表
            anomaly_results = results.get('anomaly_detection', None)
            charts = visualizer.generate_all_charts(anomaly_results)
            
            # 显示图表路径
            if charts:
                chart_info = "生成的图表文件:\n"
                for chart in charts:
                    chart_info += f"- {chart}\n"
                    
                # 创建图表信息窗口
                chart_window = tk.Toplevel(self.root)
                chart_window.title("生成的图表")
                chart_window.geometry("500x400")
                
                chart_text = scrolledtext.ScrolledText(chart_window, wrap=tk.WORD)
                chart_text.pack(fill='both', expand=True, padx=10, pady=10)
                chart_text.insert('1.0', chart_info)
                chart_text.config(state='disabled')
                
        except Exception as e:
            messagebox.showerror("错误", f"图表生成失败：{str(e)}")
            
    def load_data(self):
        """加载Excel数据"""
        try:
            self.data = pd.read_excel(self.file_path)
            self.display_data_preview()
        except Exception as e:
            raise Exception(f"数据加载失败：{str(e)}")
            
    def display_data_preview(self):
        """显示数据预览"""
        # 清空现有数据
        for item in self.data_tree.get_children():
            self.data_tree.delete(item)
            
        # 设置列
        columns = list(self.data.columns)
        self.data_tree['columns'] = columns
        self.data_tree['show'] = 'headings'
        
        # 设置列标题
        for col in columns:
            self.data_tree.heading(col, text=col)
            self.data_tree.column(col, width=100)
            
        # 插入数据（只显示前100行）
        for index, row in self.data.head(100).iterrows():
            self.data_tree.insert('', 'end', values=list(row))
            
    def preprocess_data(self):
        """数据预处理"""
        if self.data is None:
            return
            
        # 处理时间列
        time_columns = [col for col in self.data.columns if '时间' in col or 'time' in col.lower()]
        for col in time_columns:
            try:
                self.data[col] = pd.to_datetime(self.data[col])
            except:
                pass
                
        # 处理缺失值
        numeric_columns = self.data.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            if self.data[col].isnull().sum() > 0:
                self.data[col] = self.data[col].fillna(self.data[col].median())
                
    def check_data_quality(self):
        """数据质量检查"""
        if self.data is None:
            return
            
        quality_report = []
        quality_report.append("=== 数据质量检查报告 ===\n")
        quality_report.append(f"数据形状: {self.data.shape[0]} 行, {self.data.shape[1]} 列\n")
        quality_report.append(f"数据类型分布:\n{self.data.dtypes.value_counts()}\n")
        
        # 缺失值检查
        missing_data = self.data.isnull().sum()
        if missing_data.sum() > 0:
            quality_report.append("缺失值统计:\n")
            for col, count in missing_data[missing_data > 0].items():
                quality_report.append(f"  {col}: {count} ({count/len(self.data)*100:.2f}%)\n")
        else:
            quality_report.append("✓ 数据中无缺失值\n")
            
        # 重复值检查
        duplicates = self.data.duplicated().sum()
        quality_report.append(f"重复行数: {duplicates}\n")
        
        self.quality_report = '\n'.join(quality_report)
        
    def basic_statistical_analysis(self):
        """基础统计分析"""
        if self.data is None:
            return
            
        numeric_data = self.data.select_dtypes(include=[np.number])
        if numeric_data.empty:
            return
            
        stats_report = []
        stats_report.append("=== 基础统计分析 ===\n")
        stats_report.append("描述性统计:\n")
        stats_report.append(str(numeric_data.describe()))
        stats_report.append("\n\n")
        
        # 更新统计结果显示
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, '\n'.join(stats_report))
        
    def pressure_analysis(self):
        """压力分析"""
        if self.data is None:
            return
            
        # 查找压力相关列
        pressure_cols = [col for col in self.data.columns if '压力' in col or 'pressure' in col.lower()]
        if not pressure_cols:
            return
            
        self.pressure_data = self.data[pressure_cols]
        
    def flow_analysis(self):
        """流量分析"""
        if self.data is None:
            return
            
        # 查找流量相关列
        flow_cols = [col for col in self.data.columns if '流量' in col or '流速' in col or 'flow' in col.lower()]
        if not flow_cols:
            return
            
        self.flow_data = self.data[flow_cols]
        
    def time_series_analysis(self):
        """时间序列分析"""
        if self.data is None:
            return
            
        # 查找时间列
        time_cols = [col for col in self.data.columns if '时间' in col or 'time' in col.lower()]
        if not time_cols:
            return
            
        # 进行时间序列分析
        pass
        
    def anomaly_detection(self):
        """异常检测"""
        if self.data is None:
            return
            
        numeric_data = self.data.select_dtypes(include=[np.number])
        if numeric_data.empty:
            return
            
        # 使用IQR方法检测异常值
        self.anomalies = {}
        for col in numeric_data.columns:
            Q1 = numeric_data[col].quantile(0.25)
            Q3 = numeric_data[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            anomaly_mask = (numeric_data[col] < lower_bound) | (numeric_data[col] > upper_bound)
            self.anomalies[col] = numeric_data[anomaly_mask][col]
            
    def generate_report(self):
        """生成分析报告"""
        report = []
        report.append("兰城供水管网数据分析报告")
        report.append("=" * 50)
        report.append(f"分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"数据文件: {os.path.basename(self.file_path)}")
        report.append("")
        
        if hasattr(self, 'quality_report'):
            report.append(self.quality_report)
            report.append("")
            
        # 添加其他分析结果
        if hasattr(self, 'anomalies'):
            report.append("=== 异常检测结果 ===")
            for col, anomalies in self.anomalies.items():
                if len(anomalies) > 0:
                    report.append(f"{col}: 检测到 {len(anomalies)} 个异常值")
                else:
                    report.append(f"{col}: 未检测到异常值")
            report.append("")
            
        # 显示报告
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(tk.END, '\n'.join(report))
        
    def on_chart_select(self, event=None):
        """图表选择事件"""
        chart_type = self.chart_var.get()
        self.display_chart(chart_type)
        
    def display_chart(self, chart_type):
        """显示图表"""
        if self.data is None:
            return
            
        # 清空现有图表
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
            
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            if chart_type == "压力趋势图" and hasattr(self, 'pressure_data'):
                self.pressure_data.plot(ax=ax)
                ax.set_title('压力趋势分析')
                ax.set_ylabel('压力值')
                
            elif chart_type == "流量分析图" and hasattr(self, 'flow_data'):
                self.flow_data.plot(ax=ax)
                ax.set_title('流量分析')
                ax.set_ylabel('流量值')
                
            elif chart_type == "相关性热图":
                numeric_data = self.data.select_dtypes(include=[np.number])
                if not numeric_data.empty:
                    corr_matrix = numeric_data.corr()
                    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', ax=ax)
                    ax.set_title('变量相关性热图')
                    
            elif chart_type == "异常检测图" and hasattr(self, 'anomalies'):
                # 显示第一个数值列的异常检测结果
                numeric_cols = self.data.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    col = numeric_cols[0]
                    self.data[col].plot(ax=ax, alpha=0.7)
                    if col in self.anomalies and len(self.anomalies[col]) > 0:
                        ax.scatter(self.anomalies[col].index, self.anomalies[col].values, 
                                 color='red', s=50, alpha=0.8, label='异常值')
                    ax.set_title(f'{col} - 异常检测')
                    ax.legend()
            
            plt.tight_layout()
            
            # 将图表嵌入到Tkinter中
            canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            # 可选：添加交互工具栏（缩放、保存等）
            try:
                toolbar = NavigationToolbar2Tk(canvas, self.chart_frame)
                toolbar.update()
            except Exception:
                pass
            
        except Exception as e:
            error_label = tk.Label(self.chart_frame, text=f"图表生成失败: {str(e)}", 
                                  font=('Microsoft YaHei', 10), fg='red', bg='white')
            error_label.pack(expand=True)
            
    def export_report(self):
        """导出分析报告"""
        if not hasattr(self, 'report_text'):
            messagebox.showwarning("警告", "没有可导出的报告！")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="保存分析报告",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.report_text.get(1.0, tk.END))
                messagebox.showinfo("成功", f"报告已保存到: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {str(e)}")

    def setup_ui(self):
        """设置用户界面"""
        self.root.title("兰城供水管网数据分析软件 v1.0.1")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # 设置最小窗口大小
        self.root.minsize(800, 600)
        
        # 居中显示窗口
        self.center_window()
        
        # 设置样式
        self.setup_styles()
        
    def center_window(self):
        """将窗口居中显示"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def setup_styles(self):
        """设置界面样式"""
        style = ttk.Style()
        
        # 设置进度条样式
        style.configure("Custom.Horizontal.TProgressbar",
                       background='#3498db',
                       troughcolor='#ecf0f1',
                       borderwidth=0,
                       lightcolor='#3498db',
                       darkcolor='#3498db')
        
        # 设置笔记本样式
        style.configure("Custom.TNotebook",
                       background='#f0f0f0',
                       borderwidth=0)
        
        style.configure("Custom.TNotebook.Tab",
                       background='#ecf0f1',
                       foreground='#2c3e50',
                       padding=[20, 10])
        
    def monitor_memory_usage(self):
        """监控内存使用情况"""
        try:
            process = psutil.Process()
            self.memory_usage = process.memory_info().rss / 1024 / 1024  # MB
            
            # 如果内存使用超过500MB，进行垃圾回收
            if self.memory_usage > 500:
                gc.collect()
                
        except Exception as e:
            print(f"内存监控错误: {e}")
            
    def optimize_data_loading(self, file_path, chunk_size=10000):
        """优化大文件数据加载"""
        try:
            # 获取文件大小
            file_size = os.path.getsize(file_path) / 1024 / 1024  # MB
            
            if file_size > 50:  # 大于50MB的文件使用分块加载
                self.update_status(f"检测到大文件 ({file_size:.1f}MB)，使用优化加载...")
                
                # 分块读取
                chunks = []
                for chunk in pd.read_excel(file_path, chunksize=chunk_size):
                    chunks.append(chunk)
                    self.update_status(f"已加载 {len(chunks)} 个数据块...")
                    
                self.data = pd.concat(chunks, ignore_index=True)
                del chunks  # 释放内存
                
            else:
                # 正常加载
                self.data = pd.read_excel(file_path)
                
            # 数据类型优化
            self.optimize_data_types()
            
        except Exception as e:
            raise Exception(f"优化数据加载失败：{str(e)}")
            
    def optimize_data_types(self):
        """优化数据类型以节省内存"""
        if self.data is None:
            return
            
        # 优化数值类型
        for col in self.data.select_dtypes(include=['int64']).columns:
            if self.data[col].min() >= 0:
                if self.data[col].max() < 255:
                    self.data[col] = self.data[col].astype('uint8')
                elif self.data[col].max() < 65535:
                    self.data[col] = self.data[col].astype('uint16')
                elif self.data[col].max() < 4294967295:
                    self.data[col] = self.data[col].astype('uint32')
            else:
                if self.data[col].min() > -128 and self.data[col].max() < 127:
                    self.data[col] = self.data[col].astype('int8')
                elif self.data[col].min() > -32768 and self.data[col].max() < 32767:
                    self.data[col] = self.data[col].astype('int16')
                elif self.data[col].min() > -2147483648 and self.data[col].max() < 2147483647:
                    self.data[col] = self.data[col].astype('int32')
                    
        # 优化浮点类型
        for col in self.data.select_dtypes(include=['float64']).columns:
            self.data[col] = pd.to_numeric(self.data[col], downcast='float')
            
        # 优化字符串类型
        for col in self.data.select_dtypes(include=['object']).columns:
            if self.data[col].dtype == 'object':
                try:
                    self.data[col] = self.data[col].astype('category')
                except:
                    pass
                    
    def show_memory_info(self):
        """显示内存使用信息"""
        try:
            process = psutil.Process()
            memory_info = process.memory_info()
            memory_mb = memory_info.rss / 1024 / 1024
            
            info_text = f"""
内存使用情况:
- 当前使用: {memory_mb:.1f} MB
- 数据大小: {self.data.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB (如果已加载数据)
- CPU使用率: {psutil.cpu_percent()}%
            """
            
            messagebox.showinfo("系统资源信息", info_text.strip())
            
        except Exception as e:
            messagebox.showerror("错误", f"获取系统信息失败: {str(e)}")
            
    def add_performance_menu(self):
        """添加性能菜单"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="打开数据文件", command=self.select_file)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.on_closing)
        
        # 工具菜单
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="工具", menu=tools_menu)
        tools_menu.add_command(label="内存使用情况", command=self.show_memory_info)
        tools_menu.add_command(label="清理内存", command=self.cleanup_memory)
        tools_menu.add_separator()
        tools_menu.add_command(label="数据预处理设置", command=self.show_preprocessing_settings)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="使用说明", command=self.show_help)
        help_menu.add_command(label="关于", command=self.show_about)
        
    def cleanup_memory(self):
        """清理内存"""
        try:
            # 清理matplotlib图形
            plt.close('all')
            
            # 强制垃圾回收
            gc.collect()
            
            # 显示清理后的内存使用
            self.show_memory_info()
            
            messagebox.showinfo("成功", "内存清理完成！")
            
        except Exception as e:
            messagebox.showerror("错误", f"内存清理失败: {str(e)}")
            
    def show_preprocessing_settings(self):
        """显示数据预处理设置"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("数据预处理设置")
        settings_window.geometry("400x300")
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # 设置选项
        tk.Label(settings_window, text="数据预处理选项", 
                font=('Microsoft YaHei', 12, 'bold')).pack(pady=10)
        
        # 缺失值处理
        missing_frame = tk.LabelFrame(settings_window, text="缺失值处理")
        missing_frame.pack(fill='x', padx=20, pady=5)
        
        self.missing_method = tk.StringVar(value="median")
        tk.Radiobutton(missing_frame, text="使用中位数填充", 
                      variable=self.missing_method, value="median").pack(anchor='w')
        tk.Radiobutton(missing_frame, text="使用均值填充", 
                      variable=self.missing_method, value="mean").pack(anchor='w')
        tk.Radiobutton(missing_frame, text="删除缺失值", 
                      variable=self.missing_method, value="drop").pack(anchor='w')
        
        # 异常值处理
        outlier_frame = tk.LabelFrame(settings_window, text="异常值检测")
        outlier_frame.pack(fill='x', padx=20, pady=5)
        
        self.outlier_method = tk.StringVar(value="iqr")
        tk.Radiobutton(outlier_frame, text="IQR方法", 
                      variable=self.outlier_method, value="iqr").pack(anchor='w')
        tk.Radiobutton(outlier_frame, text="Z-Score方法", 
                      variable=self.outlier_method, value="zscore").pack(anchor='w')
        tk.Radiobutton(outlier_frame, text="孤立森林", 
                      variable=self.outlier_method, value="isolation").pack(anchor='w')
        
        # 按钮
        button_frame = tk.Frame(settings_window)
        button_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Button(button_frame, text="确定", 
                 command=settings_window.destroy).pack(side='right', padx=5)
        tk.Button(button_frame, text="取消", 
                 command=settings_window.destroy).pack(side='right')
                 
    def show_help(self):
        """显示帮助信息"""
        help_text = """
兰城供水管网数据分析软件使用说明

1. 数据准备
   - 支持Excel格式文件 (.xlsx, .xls)
   - 建议数据包含时间、压力、流量等列
   - 确保数据格式正确，避免特殊字符

2. 基础分析
   - 选择Excel文件
   - 勾选需要的分析选项
   - 点击"基础分析"开始

3. 高级分析
   - 需要安装高级分析模块
   - 提供更详细的统计分析和可视化

4. 结果查看
   - 数据预览：查看原始数据
   - 统计结果：查看分析统计信息
   - 可视化图表：查看各种图表
   - 分析报告：查看完整报告

5. 性能优化
   - 大文件自动分块加载
   - 内存使用监控
   - 数据类型优化

如需技术支持，请联系开发团队。
        """
        
        help_window = tk.Toplevel(self.root)
        help_window.title("使用说明")
        help_window.geometry("600x500")
        
        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD)
        text_widget.pack(fill='both', expand=True, padx=10, pady=10)
        text_widget.insert('1.0', help_text.strip())
        text_widget.config(state='disabled')
        
    def show_about(self):
        """显示关于信息"""
        about_text = f"""
兰城供水管网数据分析软件 v1.0.1

开发团队：尹丽、蒙立昆
开发时间：2025年
技术栈：Python, Tkinter, Pandas, Matplotlib

功能特点：
✓ 直观的图形用户界面
✓ 强大的数据分析能力
✓ 专业的可视化图表
✓ 自动化报告生成
✓ 性能优化和内存管理

系统信息：
- Python版本：{sys.version.split()[0]}
- 操作系统：{os.name}
- 当前内存使用：{psutil.Process().memory_info().rss / 1024 / 1024:.1f} MB

感谢使用本软件！
        """
        
        messagebox.showinfo("关于", about_text.strip())

def main():
    """主函数"""
    root = tk.Tk()
    app = WaterNetworkAnalyzer(root)
    
    # 设置窗口图标（如果有的话）
    try:
        root.iconbitmap('icon.ico')
    except:
        pass
        
    # 设置窗口关闭事件
    def on_closing():
        if messagebox.askokcancel("退出", "确定要退出程序吗？"):
            root.destroy()
            
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # 启动主循环
    root.mainloop()

if __name__ == "__main__":
    main()