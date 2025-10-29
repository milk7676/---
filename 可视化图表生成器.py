#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可视化图表生成器
Visualization Chart Generator for Lancheng Water Supply Network

提供专业的供水管网数据可视化功能，包括：
- 多种图表类型
- 专业样式设计
- 交互式图表
- 批量图表生成
- 自定义主题

作者：尹丽、蒙立昆
版本：1.0
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from matplotlib import font_manager as fm
from matplotlib.dates import DateFormatter
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体（最强兼容性配置）
import matplotlib
matplotlib.rcParams['font.family'] = ['sans-serif']
matplotlib.rcParams['font.sans-serif'] = [
    'SimSun', 'SimHei', 'Microsoft YaHei', 'NSimSun', 'FangSong', 'KaiTi',
    'Arial Unicode MS', 'DejaVu Sans', 'Liberation Sans'
]
matplotlib.rcParams['axes.unicode_minus'] = False
matplotlib.rcParams['font.size'] = 10

# 强制设置matplotlib后端字体缓存
try:
    import matplotlib.font_manager
    matplotlib.font_manager._rebuild()
except:
    pass

plt.rcParams['font.family'] = ['sans-serif']
plt.rcParams['font.sans-serif'] = [
    'SimSun', 'SimHei', 'Microsoft YaHei', 'NSimSun', 'FangSong', 'KaiTi',
    'Arial Unicode MS', 'DejaVu Sans', 'Liberation Sans'
]
plt.rcParams['axes.unicode_minus'] = False

# 在 Windows 上主动注册系统中文字体，使用最强兼容策略
CHINESE_FONT_FAMILY = None

def ensure_chinese_font():
    """确保 Matplotlib 能使用中文字体。
    使用最强兼容性策略，支持所有Windows版本和环境。
    """
    global CHINESE_FONT_FAMILY

    # Windows系统字体路径（包含所有可能的位置）
    font_paths = [
        # 标准Windows字体目录
        r'C:\Windows\Fonts\simsun.ttc',
        r'C:\Windows\Fonts\simsun.ttf', 
        r'C:\Windows\Fonts\simhei.ttf',
        r'C:\Windows\Fonts\msyh.ttc',
        r'C:\Windows\Fonts\msyh.ttf',
        r'C:\Windows\Fonts\simkai.ttf',
        r'C:\Windows\Fonts\simfang.ttf',
        r'C:\Windows\Fonts\ARIALUNI.TTF',
        # 备用路径（某些系统版本）
        r'C:\WINDOWS\Fonts\simsun.ttc',
        r'C:\WINDOWS\Fonts\simhei.ttf',
        # 用户字体目录
        r'C:\Users\{}\AppData\Local\Microsoft\Windows\Fonts\simsun.ttc'.format(os.environ.get('USERNAME', '')),
    ]

    # 字体家族名称优先级
    font_families = [
        'SimSun', 'SimHei', 'Microsoft YaHei', 'NSimSun', 
        'FangSong', 'KaiTi', 'Arial Unicode MS'
    ]

    loaded_family = None
    
    # 1. 尝试注册字体文件
    for font_path in font_paths:
        try:
            if os.path.exists(font_path):
                fm.fontManager.addfont(font_path)
                print(f"成功注册字体: {font_path}")
        except Exception as e:
            continue

    # 2. 测试字体家族可用性
    for family in font_families:
        try:
            # 创建测试字体属性
            test_prop = fm.FontProperties(family=family)
            font_path = fm.findfont(test_prop)
            
            if font_path and os.path.exists(font_path):
                # 设置为全局默认
                plt.rcParams['font.family'] = family
                plt.rcParams['font.sans-serif'] = [family] + plt.rcParams['font.sans-serif']
                loaded_family = family
                print(f"成功设置字体家族: {family}")
                break
        except Exception as e:
            continue

    # 3. 强制兜底策略
    if loaded_family is None:
        # 使用最基础的配置
        loaded_family = 'SimSun'
        plt.rcParams['font.sans-serif'] = [
            'SimSun', 'SimHei', 'Microsoft YaHei', 'NSimSun', 'FangSong', 'KaiTi',
            'Arial Unicode MS', 'DejaVu Sans', 'Liberation Sans', 'sans-serif'
        ]
        # 强制重建字体缓存
        try:
            fm.fontManager._rebuild()
        except:
            pass

    CHINESE_FONT_FAMILY = loaded_family
    return loaded_family

def get_chinese_font_properties():
    """返回一个 FontProperties，使用最强兼容性策略。"""
    try:
        # 1. 优先使用已确定的字体家族
        if CHINESE_FONT_FAMILY:
            try:
                prop = fm.FontProperties(family=CHINESE_FONT_FAMILY)
                font_path = fm.findfont(prop)
                if font_path and os.path.exists(font_path):
                    return fm.FontProperties(fname=font_path)
            except:
                pass

        # 2. 尝试直接使用字体文件路径
        font_files = [
            r'C:\Windows\Fonts\simsun.ttc',
            r'C:\Windows\Fonts\simhei.ttf',
            r'C:\Windows\Fonts\msyh.ttc',
            r'C:\Windows\Fonts\msyh.ttf',
            r'C:\WINDOWS\Fonts\simsun.ttc',
            r'C:\WINDOWS\Fonts\simhei.ttf',
        ]
        
        for font_file in font_files:
            try:
                if os.path.exists(font_file):
                    return fm.FontProperties(fname=font_file)
            except:
                continue

        # 3. 尝试系统默认中文字体
        for family in ['SimSun', 'SimHei', 'Microsoft YaHei', 'Arial Unicode MS']:
            try:
                prop = fm.FontProperties(family=family)
                return prop
            except:
                continue

    except Exception as e:
        print(f"字体设置警告: {e}")

    # 4. 最终兜底
    return fm.FontProperties(family='SimSun')

try:
    sns.set_theme(style='whitegrid')
    # 强制使用已确定的中文字体家族
    if CHINESE_FONT_FAMILY:
        sns.set(font=CHINESE_FONT_FAMILY)
except Exception:
    pass

class WaterNetworkVisualizer:
    """供水管网数据可视化器"""
    
    def __init__(self, data, output_dir="charts"):
        """
        初始化可视化器
        
        Parameters:
        data (pd.DataFrame): 供水管网数据
        output_dir (str): 图表输出目录
        """
        self.data = data.copy()
        self.output_dir = output_dir
        self.charts_created = []
        
        # 设置样式主题
        self.setup_style()
        
        # 识别数据列类型
        self.identify_columns()
        
        # 中文字体属性（用于标题、坐标轴、图例统一设置）
        self.font_prop = get_chinese_font_properties()

    def apply_chinese_font(self, ax):
        """统一为当前坐标轴应用中文字体属性。"""
        try:
            # 标题与坐标轴标签
            if ax.get_title():
                ax.set_title(ax.get_title(), fontproperties=self.font_prop)
            if ax.get_xlabel():
                ax.set_xlabel(ax.get_xlabel(), fontproperties=self.font_prop)
            if ax.get_ylabel():
                ax.set_ylabel(ax.get_ylabel(), fontproperties=self.font_prop)
            # 刻度标签
            for label in ax.get_xticklabels() + ax.get_yticklabels():
                label.set_fontproperties(self.font_prop)
            # 文本注释
            for t in getattr(ax, 'texts', []):
                try:
                    t.set_fontproperties(self.font_prop)
                except Exception:
                    pass
            # 图例
            leg = ax.get_legend()
            if leg is not None:
                leg.set_prop(self.font_prop)
        except Exception:
            pass
        
    def setup_style(self):
        """设置图表样式"""
        # 使用专业的样式
        plt.style.use('seaborn-v0_8-whitegrid')
        
        # 自定义颜色方案
        self.colors = {
            'primary': '#2E86AB',      # 蓝色
            'secondary': '#A23B72',    # 紫色
            'accent': '#F18F01',       # 橙色
            'success': '#C73E1D',      # 红色
            'warning': '#FFB400',      # 黄色
            'info': '#17A2B8',         # 青色
            'light': '#F8F9FA',        # 浅灰
            'dark': '#343A40'          # 深灰
        }
        
        # 调色板
        self.palette = [self.colors['primary'], self.colors['secondary'], 
                       self.colors['accent'], self.colors['success'],
                       self.colors['warning'], self.colors['info']]
        
    def identify_columns(self):
        """识别数据列类型"""
        # 时间列
        self.time_columns = [col for col in self.data.columns 
                           if '时间' in col or 'time' in col.lower() or 'date' in col.lower()]
        
        # 数值列
        self.numeric_columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        # 压力列
        self.pressure_columns = [col for col in self.numeric_columns 
                               if '压力' in col or 'pressure' in col.lower()]
        
        # 流量列
        self.flow_columns = [col for col in self.numeric_columns 
                           if '流量' in col or '流速' in col or 'flow' in col.lower()]
        
        # 用水量列
        self.consumption_columns = [col for col in self.numeric_columns 
                                  if '用水量' in col or '日用量' in col or 'consumption' in col.lower()]
        
    def create_time_series_chart(self, columns=None, title="时间序列图", figsize=(12, 8)):
        """创建时间序列图表"""
        if not self.time_columns or not self.numeric_columns:
            return None
            
        if columns is None:
            columns = self.numeric_columns[:4]  # 最多显示4个变量
            
        fig, ax = plt.subplots(figsize=figsize)
        
        # 处理时间索引
        data_copy = self.data.copy()
        if self.time_columns:
            try:
                data_copy[self.time_columns[0]] = pd.to_datetime(data_copy[self.time_columns[0]])
                data_copy.set_index(self.time_columns[0], inplace=True)
            except:
                pass
                
        # 绘制时间序列
        for i, col in enumerate(columns):
            if col in data_copy.columns:
                color = self.palette[i % len(self.palette)]
                ax.plot(data_copy.index, data_copy[col], 
                       label=col, color=color, linewidth=2, alpha=0.8)
                
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('时间', fontsize=12)
        ax.set_ylabel('数值', fontsize=12)
        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        ax.grid(True, alpha=0.3)
        
        # 应用中文字体
        self.apply_chinese_font(ax)
        
        # 格式化x轴日期
        if hasattr(data_copy.index, 'to_pydatetime'):
            ax.xaxis.set_major_formatter(DateFormatter('%Y-%m-%d'))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
            
        plt.tight_layout()
        
        # 保存图表
        filename = f"time_series_{len(self.charts_created)+1}.png"
        filepath = f"{self.output_dir}/{filename}"
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        self.charts_created.append(filepath)
        
        return fig, ax
        
    def create_distribution_charts(self, columns=None):
        """创建分布图表"""
        if columns is None:
            columns = self.numeric_columns[:6]
            
        n_cols = min(3, len(columns))
        n_rows = (len(columns) + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5*n_rows))
        if n_rows == 1:
            axes = [axes] if n_cols == 1 else axes
        else:
            axes = axes.flatten()
            
        for i, col in enumerate(columns):
            if i >= len(axes):
                break
                
            ax = axes[i]
            data_col = self.data[col].dropna()
            
            if len(data_col) == 0:
                continue
                
            # 绘制直方图和密度曲线
            ax.hist(data_col, bins=30, alpha=0.7, color=self.colors['primary'], 
                   density=True, edgecolor='white', linewidth=0.5)
            
            # 添加密度曲线
            try:
                from scipy import stats
                kde = stats.gaussian_kde(data_col)
                x_range = np.linspace(data_col.min(), data_col.max(), 100)
                ax.plot(x_range, kde(x_range), color=self.colors['accent'], 
                       linewidth=2, label='密度曲线')
            except:
                pass
                
            ax.set_title(f'{col} 分布图', fontsize=12, fontweight='bold')
            ax.set_xlabel('数值', fontsize=10)
            ax.set_ylabel('密度', fontsize=10)
            ax.grid(True, alpha=0.3)
            # 应用中文字体
            self.apply_chinese_font(ax)
            
        # 隐藏多余的子图
        for i in range(len(columns), len(axes)):
            axes[i].set_visible(False)
            
        plt.tight_layout()
        
        # 保存图表
        filename = f"distributions_{len(self.charts_created)+1}.png"
        filepath = f"{self.output_dir}/{filename}"
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        self.charts_created.append(filepath)
        
        return fig, axes
        
    def create_correlation_heatmap(self, columns=None):
        """创建相关性热力图"""
        if columns is None:
            columns = self.numeric_columns
            
        if len(columns) < 2:
            return None
            
        # 计算相关性矩阵
        corr_matrix = self.data[columns].corr()
        
        # 创建热力图
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 创建遮罩（隐藏上三角）
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        
        # 绘制热力图
        sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdYlBu_r', 
                   center=0, square=True, linewidths=0.5, 
                   cbar_kws={"shrink": .8}, fmt='.2f', ax=ax)
        
        ax.set_title('变量相关性热力图', fontsize=16, fontweight='bold', pad=20)
        # 应用中文字体
        self.apply_chinese_font(ax)
        
        plt.tight_layout()
        
        # 保存图表
        filename = f"correlation_heatmap_{len(self.charts_created)+1}.png"
        filepath = f"{self.output_dir}/{filename}"
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        self.charts_created.append(filepath)
        
        return fig, ax
        
    def create_box_plots(self, columns=None):
        """创建箱线图"""
        if columns is None:
            columns = self.numeric_columns[:8]
            
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # 准备数据
        plot_data = []
        labels = []
        
        for col in columns:
            data_col = self.data[col].dropna()
            if len(data_col) > 0:
                plot_data.append(data_col)
                labels.append(col)
                
        if not plot_data:
            return None
            
        # 创建箱线图
        box_plot = ax.boxplot(plot_data, labels=labels, patch_artist=True,
                             notch=True, showmeans=True)
        
        # 设置颜色
        for i, patch in enumerate(box_plot['boxes']):
            color = self.palette[i % len(self.palette)]
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
            
        ax.set_title('数据分布箱线图', fontsize=16, fontweight='bold', pad=20)
        ax.set_ylabel('数值', fontsize=12)
        ax.grid(True, alpha=0.3)

        # 旋转x轴标签
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # 应用中文字体
        self.apply_chinese_font(ax)
        
        plt.tight_layout()
        
        # 保存图表
        filename = f"box_plots_{len(self.charts_created)+1}.png"
        filepath = f"{self.output_dir}/{filename}"
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        self.charts_created.append(filepath)
        
        return fig, ax
        
    def create_pressure_analysis_chart(self):
        """创建压力分析专用图表"""
        if not self.pressure_columns:
            return None
            
        n_pressure_cols = len(self.pressure_columns)
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        axes = axes.flatten()
        
        for i, col in enumerate(self.pressure_columns[:4]):
            ax = axes[i]
            pressure_data = self.data[col].dropna()
            
            if len(pressure_data) == 0:
                continue
                
            # 压力时间序列
            if self.time_columns:
                try:
                    time_data = pd.to_datetime(self.data[self.time_columns[0]])
                    ax.plot(time_data, self.data[col], color=self.colors['primary'], 
                           linewidth=1.5, alpha=0.8)
                    
                    # 添加压力等级区间
                    ax.axhspan(0.2, 0.6, alpha=0.2, color='green', label='正常压力区间')
                    ax.axhspan(0, 0.2, alpha=0.2, color='red', label='低压区间')
                    ax.axhspan(0.6, pressure_data.max()*1.1, alpha=0.2, color='orange', label='高压区间')
                    
                except:
                    # 如果时间处理失败，使用索引
                    ax.plot(pressure_data, color=self.colors['primary'], linewidth=1.5)
                    
            ax.set_title(f'{col} 压力分析', fontsize=12, fontweight='bold')
            ax.set_ylabel('压力 (MPa)', fontsize=10)
            ax.grid(True, alpha=0.3)
            ax.legend(fontsize=8)
            # 应用中文字体
            self.apply_chinese_font(ax)
            
        # 隐藏多余的子图
        for i in range(len(self.pressure_columns), 4):
            axes[i].set_visible(False)
            
        plt.suptitle('兰城供水管网压力分析图表', fontsize=16, fontweight='bold', fontproperties=self.font_prop)
        plt.tight_layout()
        
        # 保存图表
        filename = f"pressure_analysis_{len(self.charts_created)+1}.png"
        filepath = f"{self.output_dir}/{filename}"
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        self.charts_created.append(filepath)
        
        return fig, axes
        
    def create_flow_analysis_chart(self):
        """创建流量分析专用图表"""
        if not self.flow_columns:
            return None
            
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # 流量时间序列
        for i, col in enumerate(self.flow_columns[:3]):
            flow_data = self.data[col].dropna()
            if len(flow_data) == 0:
                continue
                
            color = self.palette[i % len(self.palette)]
            
            if self.time_columns:
                try:
                    time_data = pd.to_datetime(self.data[self.time_columns[0]])
                    ax1.plot(time_data, self.data[col], label=col, 
                            color=color, linewidth=2, alpha=0.8)
                except:
                    ax1.plot(self.data[col], label=col, color=color, linewidth=2)
            else:
                ax1.plot(flow_data, label=col, color=color, linewidth=2)
                
        ax1.set_title('流量时间序列', fontsize=14, fontweight='bold')
        ax1.set_xlabel('时间', fontsize=12)
        ax1.set_ylabel('流量', fontsize=12)
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        self.apply_chinese_font(ax1)
        
        # 流量分布对比
        flow_data_list = []
        flow_labels = []
        
        for col in self.flow_columns[:4]:
            data_col = self.data[col].dropna()
            if len(data_col) > 0:
                flow_data_list.append(data_col)
                flow_labels.append(col)
                
        if flow_data_list:
            ax2.violinplot(flow_data_list, positions=range(len(flow_data_list)), 
                          showmeans=True, showmedians=True)
            ax2.set_xticks(range(len(flow_labels)))
            ax2.set_xticklabels(flow_labels, rotation=45, ha='right')
            ax2.set_title('流量分布对比', fontsize=14, fontweight='bold')
            ax2.set_ylabel('流量', fontsize=12)
            ax2.grid(True, alpha=0.3)
            self.apply_chinese_font(ax2)
            
        plt.tight_layout()
        
        # 保存图表
        filename = f"flow_analysis_{len(self.charts_created)+1}.png"
        filepath = f"{self.output_dir}/{filename}"
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        self.charts_created.append(filepath)
        
        return fig, (ax1, ax2)
        
    def create_anomaly_detection_chart(self, anomaly_results=None):
        """创建异常检测可视化图表"""
        if anomaly_results is None or not self.numeric_columns:
            return None
            
        n_cols = min(2, len(self.numeric_columns))
        n_rows = (len(self.numeric_columns[:4]) + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5*n_rows))
        if n_rows == 1:
            axes = [axes] if n_cols == 1 else axes
        else:
            axes = axes.flatten()
            
        for i, col in enumerate(self.numeric_columns[:4]):
            if i >= len(axes):
                break
                
            ax = axes[i]
            series = self.data[col]

            if series.dropna().empty:
                continue

            # 绘制原始数据（优先使用时间轴）
            time_col = self.time_columns[0] if self.time_columns else None
            if time_col is not None:
                try:
                    time_data = pd.to_datetime(self.data[time_col], errors='coerce')
                    ax.plot(time_data, series, color=self.colors['primary'], alpha=0.7,
                            linewidth=1.5, label='正常数据')
                    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
                    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M'))
                except Exception:
                    ax.plot(series.values, color=self.colors['primary'], alpha=0.7,
                            linewidth=1.5, label='正常数据')
            else:
                ax.plot(series.values, color=self.colors['primary'], alpha=0.7,
                        linewidth=1.5, label='正常数据')
            
            # 标记异常值
            iqr_key = f'{col}_iqr'
            if iqr_key in anomaly_results:
                outlier_indices = anomaly_results[iqr_key].get('outliers_indices', [])
                outlier_values = anomaly_results[iqr_key].get('outliers_values', [])

                out_x = []
                out_y = []
                for idx, val in zip(outlier_indices, outlier_values):
                    try:
                        if time_col is not None:
                            # 通过原始索引取对应时间
                            t = pd.to_datetime(self.data.loc[idx, time_col], errors='coerce')
                            out_x.append(t)
                            out_y.append(val)
                        else:
                            # 回退到位置索引
                            pos = series.index.get_loc(idx)
                            out_x.append(pos)
                            out_y.append(val)
                    except Exception:
                        continue

                if out_x and out_y:
                    ax.scatter(out_x, out_y, color=self.colors['success'], s=50,
                               alpha=0.8, label='异常值', zorder=5)
                    
            ax.set_title(f'{col} 异常检测', fontsize=12, fontweight='bold')
            ax.set_xlabel('时间', fontsize=10)
            ax.set_ylabel('数值', fontsize=10)
            ax.legend()
            ax.grid(True, alpha=0.3)
            # 应用中文字体
            self.apply_chinese_font(ax)

        # 自动优化日期标签显示
        try:
            fig.autofmt_xdate()
        except Exception:
            pass
            
        # 隐藏多余的子图
        for i in range(len(self.numeric_columns[:4]), len(axes)):
            axes[i].set_visible(False)
            
        plt.suptitle('异常检测结果可视化', fontsize=16, fontweight='bold', fontproperties=self.font_prop)
        plt.tight_layout()
        
        # 保存图表
        filename = f"anomaly_detection_{len(self.charts_created)+1}.png"
        filepath = f"{self.output_dir}/{filename}"
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        self.charts_created.append(filepath)
        
        return fig, axes
        
    def create_summary_dashboard(self):
        """创建综合仪表板"""
        fig = plt.figure(figsize=(20, 12))
        
        # 创建网格布局
        gs = fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
        
        # 1. 数据概览 (左上)
        ax1 = fig.add_subplot(gs[0, :2])
        if self.numeric_columns:
            summary_stats = self.data[self.numeric_columns].describe()
            im = ax1.imshow(summary_stats.values, cmap='RdYlBu_r', aspect='auto')
            ax1.set_xticks(range(len(summary_stats.columns)))
            ax1.set_xticklabels(summary_stats.columns, rotation=45, ha='right')
            ax1.set_yticks(range(len(summary_stats.index)))
            ax1.set_yticklabels(summary_stats.index)
            ax1.set_title('数据统计概览', fontsize=14, fontweight='bold')
            self.apply_chinese_font(ax1)
            
            # 添加数值标注
            for i in range(len(summary_stats.index)):
                for j in range(len(summary_stats.columns)):
                    text = ax1.text(j, i, f'{summary_stats.iloc[i, j]:.2f}',
                                   ha="center", va="center", color="black", fontsize=8)
            # 再次应用中文字体以覆盖新增文本注释
            self.apply_chinese_font(ax1)
                                   
        # 2. 时间序列预览 (右上)
        ax2 = fig.add_subplot(gs[0, 2:])
        if self.numeric_columns and self.time_columns:
            try:
                time_data = pd.to_datetime(self.data[self.time_columns[0]])
                for i, col in enumerate(self.numeric_columns[:3]):
                    color = self.palette[i % len(self.palette)]
                    ax2.plot(time_data, self.data[col], label=col, 
                            color=color, linewidth=1.5, alpha=0.8)
                ax2.set_title('时间序列预览', fontsize=14, fontweight='bold')
                ax2.legend(fontsize=8)
                ax2.grid(True, alpha=0.3)
                self.apply_chinese_font(ax2)
            except:
                ax2.text(0.5, 0.5, '时间数据处理失败', ha='center', va='center', 
                        transform=ax2.transAxes, fontsize=12)
                
        # 3. 分布图 (中左)
        ax3 = fig.add_subplot(gs[1, :2])
        if self.numeric_columns:
            col = self.numeric_columns[0]
            data_col = self.data[col].dropna()
            if len(data_col) > 0:
                ax3.hist(data_col, bins=30, alpha=0.7, color=self.colors['primary'],
                        edgecolor='white', linewidth=0.5)
                ax3.set_title(f'{col} 分布图', fontsize=14, fontweight='bold')
                ax3.grid(True, alpha=0.3)
                # 应用中文字体
                self.apply_chinese_font(ax3)
                
        # 4. 相关性矩阵 (中右)
        ax4 = fig.add_subplot(gs[1, 2:])
        if len(self.numeric_columns) >= 2:
            corr_matrix = self.data[self.numeric_columns[:4]].corr()
            im = ax4.imshow(corr_matrix.values, cmap='RdYlBu_r', aspect='auto')
            ax4.set_xticks(range(len(corr_matrix.columns)))
            ax4.set_xticklabels(corr_matrix.columns, rotation=45, ha='right')
            ax4.set_yticks(range(len(corr_matrix.index)))
            ax4.set_yticklabels(corr_matrix.index)
            ax4.set_title('相关性矩阵', fontsize=14, fontweight='bold')
            
            # 添加相关系数标注
            for i in range(len(corr_matrix.index)):
                for j in range(len(corr_matrix.columns)):
                    text = ax4.text(j, i, f'{corr_matrix.iloc[i, j]:.2f}',
                                   ha="center", va="center", color="white", fontsize=10)
            # 应用中文字体（包含轴标签与文本注释）
            self.apply_chinese_font(ax4)
                                   
        # 5. 数据质量指标 (底部)
        ax5 = fig.add_subplot(gs[2, :])
        
        # 计算数据质量指标
        quality_metrics = {}
        for col in self.numeric_columns[:6]:
            missing_pct = self.data[col].isnull().sum() / len(self.data) * 100
            quality_metrics[col] = 100 - missing_pct
            
        if quality_metrics:
            bars = ax5.bar(quality_metrics.keys(), quality_metrics.values(), 
                          color=self.palette[:len(quality_metrics)])
            ax5.set_title('数据完整性指标 (%)', fontsize=14, fontweight='bold')
            ax5.set_ylabel('完整性 (%)', fontsize=12)
            ax5.set_ylim(0, 100)
            
            # 添加数值标签
            for bar in bars:
                height = bar.get_height()
                ax5.text(bar.get_x() + bar.get_width()/2., height + 1,
                        f'{height:.1f}%', ha='center', va='bottom', fontsize=10)
                        
            plt.setp(ax5.get_xticklabels(), rotation=45, ha='right')
            ax5.grid(True, alpha=0.3)
            # 应用中文字体
            self.apply_chinese_font(ax5)
            
        plt.suptitle('兰城供水管网数据分析仪表板', fontsize=18, fontweight='bold', fontproperties=self.font_prop)
        
        # 保存图表
        filename = f"summary_dashboard_{len(self.charts_created)+1}.png"
        filepath = f"{self.output_dir}/{filename}"
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        self.charts_created.append(filepath)
        
        return fig
        
    def generate_all_charts(self, anomaly_results=None):
        """生成所有类型的图表"""
        import os
        
        # 创建输出目录
        os.makedirs(self.output_dir, exist_ok=True)
        
        print("开始生成可视化图表...")
        
        # 1. 时间序列图
        print("1. 生成时间序列图...")
        self.create_time_series_chart()
        
        # 2. 分布图
        print("2. 生成分布图...")
        self.create_distribution_charts()
        
        # 3. 相关性热力图
        print("3. 生成相关性热力图...")
        self.create_correlation_heatmap()
        
        # 4. 箱线图
        print("4. 生成箱线图...")
        self.create_box_plots()
        
        # 5. 压力分析图
        if self.pressure_columns:
            print("5. 生成压力分析图...")
            self.create_pressure_analysis_chart()
            
        # 6. 流量分析图
        if self.flow_columns:
            print("6. 生成流量分析图...")
            self.create_flow_analysis_chart()
            
        # 7. 异常检测图
        if anomaly_results:
            print("7. 生成异常检测图...")
            self.create_anomaly_detection_chart(anomaly_results)
            
        # 8. 综合仪表板
        print("8. 生成综合仪表板...")
        self.create_summary_dashboard()
        
        print(f"图表生成完成！共生成 {len(self.charts_created)} 个图表")
        print(f"图表保存在: {self.output_dir}")
        
        return self.charts_created

# 使用示例
if __name__ == "__main__":
    print("可视化图表生成器")
    print("请在主程序中导入并使用此模块")
    print("示例:")
    print("from 可视化图表生成器 import WaterNetworkVisualizer")
    print("visualizer = WaterNetworkVisualizer(your_data)")
    print("charts = visualizer.generate_all_charts()")