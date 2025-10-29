#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
兰城供水管网高级数据分析模块
Lancheng Water Supply Network Advanced Data Analysis Module

提供专业的供水管网数据分析功能，包括：
- 高级统计分析
- 机器学习算法
- 异常检测
- 趋势预测
- 数据质量评估
- 自动化报告生成

作者：尹丽、蒙立昆
版本：1.0
日期：2025年
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
import warnings
warnings.filterwarnings('ignore')

class AdvancedWaterNetworkAnalyzer:
    """高级供水管网数据分析器"""
    
    def __init__(self, data):
        """
        初始化分析器
        
        Parameters:
        data (pd.DataFrame): 供水管网数据
        """
        self.data = data.copy()
        self.results = {}
        self.prepare_data()
        
    def prepare_data(self):
        """数据预处理"""
        # 识别时间列
        self.time_columns = [col for col in self.data.columns 
                           if '时间' in col or 'time' in col.lower() or 'date' in col.lower()]
        
        # 识别数值列
        self.numeric_columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        # 识别压力列
        self.pressure_columns = [col for col in self.numeric_columns 
                               if '压力' in col or 'pressure' in col.lower()]
        
        # 识别流量列
        self.flow_columns = [col for col in self.numeric_columns 
                           if '流量' in col or '流速' in col or 'flow' in col.lower()]
        
        # 识别用水量列
        self.consumption_columns = [col for col in self.numeric_columns 
                                  if '用水量' in col or '日用量' in col or 'consumption' in col.lower()]
        
        # 处理时间索引
        if self.time_columns:
            try:
                self.data[self.time_columns[0]] = pd.to_datetime(self.data[self.time_columns[0]])
                self.data.set_index(self.time_columns[0], inplace=True)
            except:
                pass
                
    def advanced_statistical_analysis(self):
        """高级统计分析"""
        results = {}
        
        for col in self.numeric_columns:
            col_data = self.data[col].dropna()
            if len(col_data) == 0:
                continue
                
            # 基础统计
            stats_dict = {
                'count': len(col_data),
                'mean': col_data.mean(),
                'median': col_data.median(),
                'std': col_data.std(),
                'min': col_data.min(),
                'max': col_data.max(),
                'range': col_data.max() - col_data.min(),
                'cv': col_data.std() / col_data.mean() if col_data.mean() != 0 else np.nan
            }
            
            # 分布特征
            stats_dict['skewness'] = stats.skew(col_data)
            stats_dict['kurtosis'] = stats.kurtosis(col_data)
            
            # 正态性检验
            if len(col_data) >= 8:
                shapiro_stat, shapiro_p = stats.shapiro(col_data[:5000])  # 限制样本数量
                stats_dict['shapiro_stat'] = shapiro_stat
                stats_dict['shapiro_p'] = shapiro_p
                stats_dict['is_normal'] = shapiro_p > 0.05
            
            # 分位数
            stats_dict['q25'] = col_data.quantile(0.25)
            stats_dict['q75'] = col_data.quantile(0.75)
            stats_dict['iqr'] = stats_dict['q75'] - stats_dict['q25']
            
            results[col] = stats_dict
            
        self.results['advanced_stats'] = results
        return results
        
    def time_series_decomposition(self):
        """时间序列分解"""
        if not self.time_columns or len(self.numeric_columns) == 0:
            return None
            
        results = {}
        
        for col in self.numeric_columns[:3]:  # 限制分析前3个数值列
            try:
                # 确保数据是时间序列
                ts_data = self.data[col].dropna()
                if len(ts_data) < 10:
                    continue
                    
                # 简单的趋势分析
                x = np.arange(len(ts_data))
                slope, intercept, r_value, p_value, std_err = stats.linregress(x, ts_data)
                
                # 移动平均
                window_size = min(7, len(ts_data) // 4)
                if window_size >= 2:
                    moving_avg = ts_data.rolling(window=window_size).mean()
                    
                    results[col] = {
                        'trend_slope': slope,
                        'trend_r_squared': r_value**2,
                        'trend_p_value': p_value,
                        'moving_average': moving_avg,
                        'trend_direction': 'increasing' if slope > 0 else 'decreasing' if slope < 0 else 'stable'
                    }
                    
            except Exception as e:
                continue
                
        self.results['time_series'] = results
        return results
        
    def advanced_anomaly_detection(self):
        """高级异常检测"""
        results = {}
        
        # 方法1: 统计方法（IQR）
        for col in self.numeric_columns:
            col_data = self.data[col].dropna()
            if len(col_data) < 10:
                continue
                
            Q1 = col_data.quantile(0.25)
            Q3 = col_data.quantile(0.75)
            IQR = Q3 - Q1
            
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers_mask = (col_data < lower_bound) | (col_data > upper_bound)
            outliers = col_data[outliers_mask]
            
            results[f'{col}_iqr'] = {
                'method': 'IQR',
                'outliers_count': len(outliers),
                'outliers_percentage': len(outliers) / len(col_data) * 100,
                'outliers_indices': outliers.index.tolist(),
                'outliers_values': outliers.values.tolist(),
                'lower_bound': lower_bound,
                'upper_bound': upper_bound
            }
            
        # 方法2: Z-Score方法
        for col in self.numeric_columns:
            col_data = self.data[col].dropna()
            if len(col_data) < 10:
                continue
                
            z_scores = np.abs(stats.zscore(col_data))
            outliers_mask = z_scores > 3
            outliers = col_data[outliers_mask]
            
            results[f'{col}_zscore'] = {
                'method': 'Z-Score',
                'outliers_count': len(outliers),
                'outliers_percentage': len(outliers) / len(col_data) * 100,
                'outliers_indices': outliers.index.tolist(),
                'outliers_values': outliers.values.tolist(),
                'threshold': 3
            }
            
        # 方法3: Isolation Forest（如果数据足够）
        numeric_data = self.data[self.numeric_columns].dropna()
        if len(numeric_data) >= 50 and len(self.numeric_columns) >= 2:
            try:
                # 标准化数据
                scaler = StandardScaler()
                scaled_data = scaler.fit_transform(numeric_data)
                
                # Isolation Forest
                iso_forest = IsolationForest(contamination=0.1, random_state=42)
                outliers_pred = iso_forest.fit_predict(scaled_data)
                
                outliers_mask = outliers_pred == -1
                outliers_indices = numeric_data.index[outliers_mask]
                
                results['isolation_forest'] = {
                    'method': 'Isolation Forest',
                    'outliers_count': sum(outliers_mask),
                    'outliers_percentage': sum(outliers_mask) / len(numeric_data) * 100,
                    'outliers_indices': outliers_indices.tolist()
                }
                
            except Exception as e:
                pass
                
        self.results['anomaly_detection'] = results
        return results
        
    def pressure_performance_analysis(self):
        """压力性能分析"""
        if not self.pressure_columns:
            return None
            
        results = {}
        
        for col in self.pressure_columns:
            pressure_data = self.data[col].dropna()
            if len(pressure_data) == 0:
                continue
                
            # 压力稳定性分析
            stability_metrics = {
                'mean_pressure': pressure_data.mean(),
                'pressure_std': pressure_data.std(),
                'coefficient_of_variation': pressure_data.std() / pressure_data.mean(),
                'pressure_range': pressure_data.max() - pressure_data.min(),
                'min_pressure': pressure_data.min(),
                'max_pressure': pressure_data.max()
            }
            
            # 压力等级评估（假设正常压力范围为0.2-0.6 MPa）
            normal_range = (0.2, 0.6)
            low_pressure_count = sum(pressure_data < normal_range[0])
            high_pressure_count = sum(pressure_data > normal_range[1])
            normal_pressure_count = len(pressure_data) - low_pressure_count - high_pressure_count
            
            performance_metrics = {
                'normal_pressure_percentage': normal_pressure_count / len(pressure_data) * 100,
                'low_pressure_percentage': low_pressure_count / len(pressure_data) * 100,
                'high_pressure_percentage': high_pressure_count / len(pressure_data) * 100,
                'pressure_stability_score': max(0, 100 - stability_metrics['coefficient_of_variation'] * 100)
            }
            
            results[col] = {**stability_metrics, **performance_metrics}
            
        self.results['pressure_performance'] = results
        return results
        
    def flow_efficiency_analysis(self):
        """流量效率分析"""
        if not self.flow_columns:
            return None
            
        results = {}
        
        for col in self.flow_columns:
            flow_data = self.data[col].dropna()
            if len(flow_data) == 0:
                continue
                
            # 流量稳定性
            flow_metrics = {
                'mean_flow': flow_data.mean(),
                'flow_std': flow_data.std(),
                'flow_cv': flow_data.std() / flow_data.mean(),
                'min_flow': flow_data.min(),
                'max_flow': flow_data.max(),
                'flow_range': flow_data.max() - flow_data.min()
            }
            
            # 流量变化趋势
            if len(flow_data) >= 10:
                x = np.arange(len(flow_data))
                slope, _, r_value, p_value, _ = stats.linregress(x, flow_data)
                
                trend_metrics = {
                    'trend_slope': slope,
                    'trend_strength': abs(r_value),
                    'trend_significance': p_value < 0.05,
                    'trend_direction': 'increasing' if slope > 0 else 'decreasing' if slope < 0 else 'stable'
                }
                
                flow_metrics.update(trend_metrics)
                
            results[col] = flow_metrics
            
        self.results['flow_efficiency'] = results
        return results
        
    def correlation_network_analysis(self):
        """相关性网络分析"""
        if len(self.numeric_columns) < 2:
            return None
            
        # 计算相关性矩阵
        corr_matrix = self.data[self.numeric_columns].corr()
        
        # 找出强相关关系（|r| > 0.7）
        strong_correlations = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                corr_value = corr_matrix.iloc[i, j]
                if abs(corr_value) > 0.7:
                    strong_correlations.append({
                        'var1': corr_matrix.columns[i],
                        'var2': corr_matrix.columns[j],
                        'correlation': corr_value,
                        'strength': 'strong positive' if corr_value > 0.7 else 'strong negative'
                    })
                    
        # 计算网络密度
        total_possible_correlations = len(self.numeric_columns) * (len(self.numeric_columns) - 1) / 2
        network_density = len(strong_correlations) / total_possible_correlations if total_possible_correlations > 0 else 0
        
        results = {
            'correlation_matrix': corr_matrix,
            'strong_correlations': strong_correlations,
            'network_density': network_density,
            'total_variables': len(self.numeric_columns),
            'strong_correlation_count': len(strong_correlations)
        }
        
        self.results['correlation_network'] = results
        return results
        
    def data_quality_score(self):
        """数据质量评分"""
        scores = {}
        total_score = 0
        max_score = 0
        
        # 完整性评分（40分）
        completeness_score = 0
        max_completeness = 40
        
        for col in self.numeric_columns:
            missing_ratio = self.data[col].isnull().sum() / len(self.data)
            col_score = max(0, 40 * (1 - missing_ratio))
            completeness_score += col_score
            
        completeness_score = completeness_score / len(self.numeric_columns) if self.numeric_columns else 0
        scores['completeness'] = completeness_score
        
        # 一致性评分（30分）
        consistency_score = 0
        max_consistency = 30
        
        for col in self.numeric_columns:
            col_data = self.data[col].dropna()
            if len(col_data) > 0:
                # 基于变异系数评估一致性
                cv = col_data.std() / col_data.mean() if col_data.mean() != 0 else float('inf')
                col_score = max(0, 30 * (1 - min(cv, 1)))
                consistency_score += col_score
                
        consistency_score = consistency_score / len(self.numeric_columns) if self.numeric_columns else 0
        scores['consistency'] = consistency_score
        
        # 准确性评分（30分）- 基于异常值比例
        accuracy_score = 0
        max_accuracy = 30
        
        if 'anomaly_detection' in self.results:
            total_outliers = 0
            total_data_points = 0
            
            for col in self.numeric_columns:
                iqr_key = f'{col}_iqr'
                if iqr_key in self.results['anomaly_detection']:
                    outliers_pct = self.results['anomaly_detection'][iqr_key]['outliers_percentage']
                    total_outliers += outliers_pct
                    total_data_points += 100
                    
            if total_data_points > 0:
                avg_outlier_pct = total_outliers / len(self.numeric_columns)
                accuracy_score = max(0, 30 * (1 - avg_outlier_pct / 100))
            else:
                accuracy_score = 30
        else:
            accuracy_score = 25  # 默认分数
            
        scores['accuracy'] = accuracy_score
        
        # 计算总分
        total_score = completeness_score + consistency_score + accuracy_score
        
        # 质量等级
        if total_score >= 90:
            quality_grade = 'A (优秀)'
        elif total_score >= 80:
            quality_grade = 'B (良好)'
        elif total_score >= 70:
            quality_grade = 'C (一般)'
        elif total_score >= 60:
            quality_grade = 'D (较差)'
        else:
            quality_grade = 'E (很差)'
            
        results = {
            'total_score': total_score,
            'quality_grade': quality_grade,
            'detailed_scores': scores,
            'recommendations': self._generate_quality_recommendations(scores)
        }
        
        self.results['data_quality'] = results
        return results
        
    def _generate_quality_recommendations(self, scores):
        """生成数据质量改进建议"""
        recommendations = []
        
        if scores['completeness'] < 30:
            recommendations.append("数据完整性较差，建议检查数据采集系统，减少缺失值")
            
        if scores['consistency'] < 20:
            recommendations.append("数据一致性较差，建议检查传感器校准和数据传输稳定性")
            
        if scores['accuracy'] < 20:
            recommendations.append("数据准确性较差，存在较多异常值，建议检查设备状态和数据处理流程")
            
        if not recommendations:
            recommendations.append("数据质量良好，建议继续保持当前的数据管理水平")
            
        return recommendations
        
    def generate_comprehensive_report(self):
        """生成综合分析报告"""
        report = []
        report.append("=" * 60)
        report.append("兰城供水管网数据分析 - 综合报告")
        report.append("=" * 60)
        report.append(f"分析时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"数据记录数: {len(self.data)}")
        report.append(f"分析变量数: {len(self.numeric_columns)}")
        report.append("")
        
        # 数据质量评估
        if 'data_quality' in self.results:
            quality = self.results['data_quality']
            report.append("1. 数据质量评估")
            report.append("-" * 30)
            report.append(f"总体质量评分: {quality['total_score']:.1f}/100")
            report.append(f"质量等级: {quality['quality_grade']}")
            report.append(f"完整性评分: {quality['detailed_scores']['completeness']:.1f}/40")
            report.append(f"一致性评分: {quality['detailed_scores']['consistency']:.1f}/30")
            report.append(f"准确性评分: {quality['detailed_scores']['accuracy']:.1f}/30")
            report.append("")
            report.append("改进建议:")
            for rec in quality['recommendations']:
                report.append(f"- {rec}")
            report.append("")
            
        # 压力性能分析
        if 'pressure_performance' in self.results:
            report.append("2. 压力性能分析")
            report.append("-" * 30)
            for col, metrics in self.results['pressure_performance'].items():
                report.append(f"{col}:")
                report.append(f"  平均压力: {metrics['mean_pressure']:.3f} MPa")
                report.append(f"  压力稳定性评分: {metrics['pressure_stability_score']:.1f}")
                report.append(f"  正常压力比例: {metrics['normal_pressure_percentage']:.1f}%")
                report.append(f"  低压比例: {metrics['low_pressure_percentage']:.1f}%")
                report.append(f"  高压比例: {metrics['high_pressure_percentage']:.1f}%")
                report.append("")
                
        # 异常检测结果
        if 'anomaly_detection' in self.results:
            report.append("3. 异常检测结果")
            report.append("-" * 30)
            for key, result in self.results['anomaly_detection'].items():
                if 'iqr' in key:
                    var_name = key.replace('_iqr', '')
                    report.append(f"{var_name} (IQR方法):")
                    report.append(f"  异常值数量: {result['outliers_count']}")
                    report.append(f"  异常值比例: {result['outliers_percentage']:.2f}%")
                    report.append("")
                    
        # 相关性分析
        if 'correlation_network' in self.results:
            corr_results = self.results['correlation_network']
            report.append("4. 相关性网络分析")
            report.append("-" * 30)
            report.append(f"强相关关系数量: {corr_results['strong_correlation_count']}")
            report.append(f"网络密度: {corr_results['network_density']:.3f}")
            report.append("")
            if corr_results['strong_correlations']:
                report.append("强相关关系:")
                for corr in corr_results['strong_correlations']:
                    report.append(f"  {corr['var1']} ↔ {corr['var2']}: {corr['correlation']:.3f} ({corr['strength']})")
                report.append("")
                
        report.append("=" * 60)
        report.append("报告结束")
        report.append("=" * 60)
        
        return "\n".join(report)
        
    def run_complete_analysis(self):
        """运行完整的高级分析"""
        print("开始高级数据分析...")
        
        # 1. 高级统计分析
        print("1. 执行高级统计分析...")
        self.advanced_statistical_analysis()
        
        # 2. 时间序列分解
        print("2. 执行时间序列分析...")
        self.time_series_decomposition()
        
        # 3. 异常检测
        print("3. 执行异常检测...")
        self.advanced_anomaly_detection()
        
        # 4. 压力性能分析
        print("4. 执行压力性能分析...")
        self.pressure_performance_analysis()
        
        # 5. 流量效率分析
        print("5. 执行流量效率分析...")
        self.flow_efficiency_analysis()
        
        # 6. 相关性网络分析
        print("6. 执行相关性网络分析...")
        self.correlation_network_analysis()
        
        # 7. 数据质量评分
        print("7. 执行数据质量评估...")
        self.data_quality_score()
        
        print("高级分析完成！")
        return self.results

# 使用示例
if __name__ == "__main__":
    # 示例用法
    print("高级数据分析模块")
    print("请在主程序中导入并使用此模块")
    print("示例:")
    print("from 高级数据分析模块 import AdvancedWaterNetworkAnalyzer")
    print("analyzer = AdvancedWaterNetworkAnalyzer(your_data)")
    print("results = analyzer.run_complete_analysis()")
    print("report = analyzer.generate_comprehensive_report()")