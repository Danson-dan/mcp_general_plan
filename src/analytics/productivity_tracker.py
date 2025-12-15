"""
效率追踪分析器
Productivity Tracker and Analyzer
"""

import statistics
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict, Counter
from ..database import ScheduleOperations
from ..services.schedule_service import ScheduleService


class ProductivityTracker:
    """效率追踪分析器"""
    
    def __init__(self):
        # 效率评估维度
        self.efficiency_dimensions = {
            'completion_rate': 0.3,      # 完成率权重
            'time_utilization': 0.25,     # 时间利用率权重
            'task_complexity': 0.2,       # 任务复杂度权重
            'consistency': 0.15,           # 一致性权重
            'adaptability': 0.1            # 适应性权重
        }
        
        # 时间分类
        self.time_categories = {
            'focused_work': (9, 12),     # 专注工作时间
            'collaborative': (14, 17),    # 协作时间
            'administrative': (8, 9),     # 行政时间
            'personal': (18, 20),         # 个人时间
            'planning': (17, 18)          # 规划时间
        }
        
        # 效率基准
        self.productivity_benchmarks = {
            'excellent': 0.9,
            'good': 0.75,
            'average': 0.6,
            'below_average': 0.4
        }
    
    def analyze_productivity(
        self, 
        period: str = 'week',
        include_recommendations: bool = True,
        comparison_period: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        分析效率
        
        Args:
            period: 分析周期 ('week', 'month', 'quarter', 'year')
            include_recommendations: 是否包含优化建议
            comparison_period: 对比周期（可选）
            
        Returns:
            效率分析报告
        """
        try:
            # 获取时间范围
            days_back = self._get_period_days(period)
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days_back)
            
            # 获取日程数据
            schedules_data = self._get_schedules_for_analysis(start_date, end_date)
            
            if not schedules_data:
                return {
                    "success": False,
                    "message": f"在过去的{days_back}天内没有找到日程数据，无法进行效率分析"
                }
            
            # 执行各维度分析
            completion_analysis = self._analyze_completion_efficiency(schedules_data)
            time_analysis = self._analyze_time_utilization(schedules_data)
            complexity_analysis = self._analyze_task_complexity(schedules_data)
            consistency_analysis = self._analyze_consistency(schedules_data)
            adaptability_analysis = self._analyze_adaptability(schedules_data)
            
            # 计算综合效率分数
            overall_score = self._calculate_overall_efficiency({
                'completion_rate': completion_analysis['completion_rate'],
                'time_utilization': time_analysis['utilization_score'],
                'task_complexity': complexity_analysis['complexity_score'],
                'consistency': consistency_analysis['consistency_score'],
                'adaptability': adaptability_analysis['adaptability_score']
            })
            
            # 对比分析（如果指定了对比周期）
            comparison = None
            if comparison_period:
                comparison = self._perform_comparison_analysis(overall_score, period, comparison_period)
            
            # 生成详细报告
            report = {
                "analysis_period": period,
                "data_range": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "total_days": days_back,
                    "total_schedules": len(schedules_data)
                },
                "efficiency_scores": {
                    "overall": overall_score,
                    "dimensions": {
                        "completion_rate": completion_analysis['completion_rate'],
                        "time_utilization": time_analysis['utilization_score'],
                        "task_complexity": complexity_analysis['complexity_score'],
                        "consistency": consistency_analysis['consistency_score'],
                        "adaptability": adaptability_analysis['adaptability_score']
                    }
                },
                "detailed_analysis": {
                    "completion": completion_analysis,
                    "time_utilization": time_analysis,
                    "complexity": complexity_analysis,
                    "consistency": consistency_analysis,
                    "adaptability": adaptability_analysis
                },
                "productivity_level": self._determine_productivity_level(overall_score),
                "key_metrics": self._calculate_key_metrics(schedules_data),
                "comparison": comparison
            }
            
            # 添加建议（如果启用）
            if include_recommendations:
                report['recommendations'] = self._generate_productivity_recommendations(report)
            
            return {
                "success": True,
                "message": f"成功生成{period}效率分析报告",
                "productivity_report": report,
                "analysis_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"效率分析失败: {str(e)}"
            }
    
    def _get_period_days(self, period: str) -> int:
        """获取周期的天数"""
        period_mapping = {
            'week': 7,
            'month': 30,
            'quarter': 90,
            'year': 365
        }
        return period_mapping.get(period, 30)
    
    def _get_schedules_for_analysis(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """获取用于分析的日程数据"""
        try:
            from src.schemas import ScheduleQuery
            
            query_params = ScheduleQuery(
                start_date=start_date.date(),
                end_date=end_date.date(),
                limit=1000,
                offset=0,
                sort_by="start_time",
                sort_order="asc"
            )
            
            result = ScheduleService.get_schedules(query_params)
            return result.get('schedules', []) if result.get('success') else []
        except Exception as e:
            print(f"获取日程数据失败: {str(e)}")
            return []
    
    def _analyze_completion_efficiency(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析完成效率"""
        status_counts = Counter(schedule.get('status', 'pending') for schedule in schedules)
        
        total_schedules = len(schedules)
        completed_count = status_counts.get('completed', 0)
        cancelled_count = status_counts.get('cancelled', 0)
        
        # 计算各种完成率
        completion_rate = completed_count / total_schedules if total_schedules > 0 else 0
        cancellation_rate = cancelled_count / total_schedules if total_schedules > 0 else 0
        
        # 按优先级分析完成率
        completion_by_priority = defaultdict(lambda: {'completed': 0, 'total': 0})
        for schedule in schedules:
            priority = schedule.get('priority', 'normal')
            completion_by_priority[priority]['total'] += 1
            if schedule.get('status') == 'completed':
                completion_by_priority[priority]['completed'] += 1
        
        priority_completion_rates = {}
        for priority, counts in completion_by_priority.items():
            if counts['total'] > 0:
                rate = counts['completed'] / counts['total']
                priority_completion_rates[priority] = round(rate, 3)
        
        # 按分类分析完成率
        completion_by_category = defaultdict(lambda: {'completed': 0, 'total': 0})
        for schedule in schedules:
            category = schedule.get('category', 'unknown')
            completion_by_category[category]['total'] += 1
            if schedule.get('status') == 'completed':
                completion_by_category[category]['completed'] += 1
        
        category_completion_rates = {}
        for category, counts in completion_by_category.items():
            if counts['total'] > 0:
                rate = counts['completed'] / counts['total']
                category_completion_rates[category] = round(rate, 3)
        
        return {
            "completion_rate": round(completion_rate, 3),
            "cancellation_rate": round(cancellation_rate, 3),
            "total_completed": completed_count,
            "total_cancelled": cancelled_count,
            "priority_completion_rates": priority_completion_rates,
            "category_completion_rates": category_completion_rates,
            "grade": self._grade_completion_rate(completion_rate)
        }
    
    def _analyze_time_utilization(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析时间利用率"""
        # 统计各类时间使用情况
        category_hours = defaultdict(float)
        time_slot_usage = defaultdict(int)
        daily_schedules = defaultdict(list)
        
        total_scheduled_hours = 0
        total_work_hours = 0
        
        for schedule in schedules:
            try:
                start_time = datetime.fromisoformat(schedule['start_time'])
                end_time = datetime.fromisoformat(schedule['end_time'])
                duration_hours = (end_time - start_time).total_seconds() / 3600
                
                category = schedule.get('category', 'unknown')
                category_hours[category] += duration_hours
                total_scheduled_hours += duration_hours
                
                # 统计时间段使用
                hour = start_time.hour
                for time_cat, (start_hour, end_hour) in self.time_categories.items():
                    if start_hour <= hour < end_hour:
                        time_slot_usage[time_cat] += 1
                        break
                
                # 按天统计
                day_key = start_time.date().isoformat()
                daily_schedules[day_key].append(duration_hours)
                
                # 工作时间统计
                if category in ['work', 'meeting', 'study']:
                    total_work_hours += duration_hours
                    
            except Exception:
                continue
        
        # 计算时间利用率指标
        analysis_period_days = self._get_distinct_days(schedules)
        available_work_hours = analysis_period_days * 8  # 假设每天8小时工作时间
        work_utilization = total_work_hours / available_work_hours if available_work_hours > 0 else 0
        
        # 计算日均工作量
        daily_workloads = []
        for day_schedules in daily_schedules.values():
            daily_workloads.append(sum(day_schedules))
        
        avg_daily_workload = statistics.mean(daily_workloads) if daily_workloads else 0
        workload_consistency = 1.0 - (statistics.stdev(daily_workloads) / avg_daily_workload) if daily_workloads and avg_daily_workload > 0 else 0
        
        return {
            "utilization_score": round(min(work_utilization, 1.0), 3),
            "total_scheduled_hours": round(total_scheduled_hours, 1),
            "total_work_hours": round(total_work_hours, 1),
            "available_work_hours": available_work_hours,
            "work_utilization_rate": round(work_utilization, 3),
            "category_time_distribution": {
                cat: round(hours, 1) for cat, hours in category_hours.items()
            },
            "time_slot_usage": dict(time_slot_usage),
            "daily_metrics": {
                "avg_daily_workload": round(avg_daily_workload, 1),
                "workload_consistency": round(workload_consistency, 3),
                "total_analyzed_days": analysis_period_days
            }
        }
    
    def _analyze_task_complexity(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析任务复杂度"""
        complexity_scores = []
        complexity_by_category = defaultdict(list)
        
        for schedule in schedules:
            # 基于多个维度计算复杂度
            complexity_score = self._calculate_task_complexity(schedule)
            complexity_scores.append(complexity_score)
            
            category = schedule.get('category', 'unknown')
            complexity_by_category[category].append(complexity_score)
        
        # 计算平均复杂度和分布
        avg_complexity = statistics.mean(complexity_scores) if complexity_scores else 0
        complexity_std = statistics.stdev(complexity_scores) if len(complexity_scores) > 1 else 0
        
        # 分类复杂度统计
        category_complexity_stats = {}
        for category, scores in complexity_by_category.items():
            if scores:
                category_complexity_stats[category] = {
                    "average": round(statistics.mean(scores), 2),
                    "std_dev": round(statistics.stdev(scores), 2) if len(scores) > 1 else 0,
                    "count": len(scores)
                }
        
        return {
            "complexity_score": round(avg_complexity, 3),
            "complexity_std": round(complexity_std, 3),
            "total_tasks_analyzed": len(complexity_scores),
            "category_complexity": category_complexity_stats,
            "complexity_distribution": self._analyze_complexity_distribution(complexity_scores),
            "grade": self._grade_complexity(avg_complexity)
        }
    
    def _calculate_task_complexity(self, schedule: Dict[str, Any]) -> float:
        """计算单个任务的复杂度"""
        complexity = 0.5  # 基础复杂度
        
        # 基于优先级
        priority_scores = {
            'critical': 0.3,
            'urgent': 0.25,
            'high': 0.2,
            'normal': 0.1,
            'low': 0.05
        }
        complexity += priority_scores.get(schedule.get('priority', 'normal'), 0.1)
        
        # 基于持续时间
        try:
            start_time = datetime.fromisoformat(schedule['start_time'])
            end_time = datetime.fromisoformat(schedule['end_time'])
            duration_hours = (end_time - start_time).total_seconds() / 3600
            
            if duration_hours > 4:
                complexity += 0.2
            elif duration_hours > 2:
                complexity += 0.1
        except:
            pass
        
        # 基于参与人数（如果有）
        participants = schedule.get('participants', [])
        if participants:
            participant_factor = min(len(participants) * 0.05, 0.2)
            complexity += participant_factor
        
        # 基于描述长度
        description = schedule.get('description', '')
        if len(description) > 100:
            complexity += 0.1
        
        return min(complexity, 1.0)
    
    def _analyze_complexity_distribution(self, complexity_scores: List[float]) -> Dict[str, int]:
        """分析复杂度分布"""
        distribution = {
            'low': 0,      # 0-0.3
            'medium': 0,    # 0.3-0.7
            'high': 0       # 0.7-1.0
        }
        
        for score in complexity_scores:
            if score < 0.3:
                distribution['low'] += 1
            elif score < 0.7:
                distribution['medium'] += 1
            else:
                distribution['high'] += 1
        
        return distribution
    
    def _analyze_consistency(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析一致性"""
        # 时间一致性
        schedule_times = []
        for schedule in schedules:
            try:
                start_time = datetime.fromisoformat(schedule['start_time'])
                schedule_times.append(start_time.hour)
            except:
                continue
        
        time_consistency = 0
        if len(schedule_times) > 1:
            time_std = statistics.stdev(schedule_times)
            # 时间标准差越小，一致性越高
            time_consistency = max(0, 1 - (time_std / 12))  # 12小时为最大可能差异
        
        # 分类一致性
        categories = [schedule.get('category', 'unknown') for schedule in schedules]
        category_diversity = len(set(categories)) / len(categories) if categories else 0
        consistency_score = time_consistency * (1 - category_diversity) + category_diversity * 0.5
        
        # 每日日程数量一致性
        daily_counts = defaultdict(int)
        for schedule in schedules:
            try:
                day = datetime.fromisoformat(schedule['start_time']).date()
                daily_counts[day] += 1
            except:
                continue
        
        daily_consistency = 0
        if len(daily_counts) > 1:
            counts = list(daily_counts.values())
            count_std = statistics.stdev(counts)
            mean_count = statistics.mean(counts)
            daily_consistency = max(0, 1 - (count_std / mean_count)) if mean_count > 0 else 0
        
        return {
            "consistency_score": round(consistency_score, 3),
            "time_consistency": round(time_consistency, 3),
            "daily_consistency": round(daily_consistency, 3),
            "category_diversity": round(category_diversity, 3),
            "grade": self._grade_consistency(consistency_score)
        }
    
    def _analyze_adaptability(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析适应性"""
        # 计算日程类型的多样性
        categories = set(schedule.get('category', 'unknown') for schedule in schedules)
        priorities = set(schedule.get('priority', 'normal') for schedule in schedules)
        
        # 计算时间分布的灵活性
        hours = set()
        weekdays = set()
        
        for schedule in schedules:
            try:
                start_time = datetime.fromisoformat(schedule['start_time'])
                hours.add(start_time.hour)
                weekdays.add(start_time.weekday())
            except:
                continue
        
        # 计算适应性分数
        category_adaptability = min(len(categories) / 5, 1.0)  # 最多5个主要分类
        priority_adaptability = min(len(priorities) / 5, 1.0)  # 最多5个优先级
        time_adaptability = min(len(hours) / 12, 1.0)  # 12个活跃小时
        weekday_adaptability = min(len(weekdays) / 7, 1.0)  # 7天
        
        adaptability_score = (
            category_adaptability * 0.3 +
            priority_adaptability * 0.2 +
            time_adaptability * 0.3 +
            weekday_adaptability * 0.2
        )
        
        return {
            "adaptability_score": round(adaptability_score, 3),
            "category_adaptability": round(category_adaptability, 3),
            "priority_adaptability": round(priority_adaptability, 3),
            "time_adaptability": round(time_adaptability, 3),
            "weekday_adaptability": round(weekday_adaptability, 3),
            "grade": self._grade_adaptability(adaptability_score)
        }
    
    def _calculate_overall_efficiency(self, dimension_scores: Dict[str, float]) -> float:
        """计算综合效率分数"""
        overall_score = (
            dimension_scores['completion_rate'] * self.efficiency_dimensions['completion_rate'] +
            dimension_scores['time_utilization'] * self.efficiency_dimensions['time_utilization'] +
            dimension_scores['task_complexity'] * self.efficiency_dimensions['task_complexity'] +
            dimension_scores['consistency'] * self.efficiency_dimensions['consistency'] +
            dimension_scores['adaptability'] * self.efficiency_dimensions['adaptability']
        )
        
        return round(min(overall_score, 1.0), 3)
    
    def _determine_productivity_level(self, score: float) -> str:
        """确定效率等级"""
        if score >= self.productivity_benchmarks['excellent']:
            return 'excellent'
        elif score >= self.productivity_benchmarks['good']:
            return 'good'
        elif score >= self.productivity_benchmarks['average']:
            return 'average'
        else:
            return 'below_average'
    
    def _calculate_key_metrics(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算关键指标"""
        total_schedules = len(schedules)
        completed_count = sum(1 for s in schedules if s.get('status') == 'completed')
        
        # 计算平均任务持续时间
        durations = []
        for schedule in schedules:
            try:
                start_time = datetime.fromisoformat(schedule['start_time'])
                end_time = datetime.fromisoformat(schedule['end_time'])
                duration_hours = (end_time - start_time).total_seconds() / 3600
                durations.append(duration_hours)
            except:
                continue
        
        avg_duration = statistics.mean(durations) if durations else 0
        
        # 计算最活跃的一天
        day_counts = defaultdict(int)
        for schedule in schedules:
            try:
                day = datetime.fromisoformat(schedule['start_time']).date()
                day_counts[day] += 1
            except:
                continue
        
        busiest_day = max(day_counts.items(), key=lambda x: x[1])[0] if day_counts else None
        
        return {
            "total_tasks": total_schedules,
            "completed_tasks": completed_count,
            "completion_rate": round(completed_count / total_schedules, 3) if total_schedules > 0 else 0,
            "avg_task_duration": round(avg_duration, 1),
            "busiest_day": busiest_day.isoformat() if busiest_day else None,
            "active_days": len(day_counts)
        }
    
    def _perform_comparison_analysis(self, current_score: float, period: str, comparison_period: str) -> Dict[str, Any]:
        """执行对比分析"""
        try:
            # 获取对比周期的分析结果
            comparison_result = self.analyze_productivity(comparison_period, False)
            
            if not comparison_result.get('success'):
                return None
            
            comparison_score = comparison_result['productivity_report']['efficiency_scores']['overall']
            score_change = current_score - comparison_score
            
            return {
                "comparison_period": comparison_period,
                "previous_score": comparison_score,
                "current_score": current_score,
                "score_change": round(score_change, 3),
                "improvement": score_change > 0,
                "improvement_percentage": round((score_change / comparison_score) * 100, 1) if comparison_score > 0 else 0
            }
        except:
            return None
    
    def _generate_productivity_recommendations(self, report: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成效率优化建议"""
        recommendations = []
        scores = report['efficiency_scores']['dimensions']
        
        # 完成率建议
        if scores['completion_rate'] < 0.6:
            recommendations.append({
                "category": "completion",
                "title": "提升任务完成率",
                "description": "当前完成率较低，建议优化任务规划和时间管理",
                "priority": "high",
                "actionable_steps": [
                    "使用智能提醒功能",
                    "将大任务分解为小任务",
                    "设置更合理的目标和截止时间",
                    "定期回顾和调整计划"
                ]
            })
        
        # 时间利用率建议
        if scores['time_utilization'] < 0.7:
            recommendations.append({
                "category": "time_utilization",
                "title": "优化时间利用率",
                "description": "时间利用率有提升空间，建议减少空闲时间",
                "priority": "medium",
                "actionable_steps": [
                    "识别并减少时间浪费",
                    "批量处理相似任务",
                    "使用时间块管理方法",
                    "设置专注时间"
                ]
            })
        
        # 一致性建议
        if scores['consistency'] < 0.6:
            recommendations.append({
                "category": "consistency",
                "title": "提高日程一致性",
                "description": "建议建立更规律的时间安排习惯",
                "priority": "medium",
                "actionable_steps": [
                    "固定重要任务的时间段",
                    "建立日常惯例",
                    "使用习惯追踪器",
                    "逐步优化作息时间"
                ]
            })
        
        # 适应性建议
        if scores['adaptability'] < 0.5:
            recommendations.append({
                "category": "adaptability",
                "title": "增强适应性",
                "description": "建议尝试更多样化的任务和时间安排",
                "priority": "low",
                "actionable_steps": [
                    "尝试新的工作方法",
                    "安排一些创造性任务",
                    "打破常规的时间安排",
                    "学习新的技能"
                ]
            })
        
        return recommendations
    
    def _get_distinct_days(self, schedules: List[Dict[str, Any]]) -> int:
        """获取涉及的不同天数"""
        days = set()
        for schedule in schedules:
            try:
                day = datetime.fromisoformat(schedule['start_time']).date()
                days.add(day)
            except:
                continue
        return len(days)
    
    def _grade_completion_rate(self, rate: float) -> str:
        """完成率评级"""
        if rate >= 0.9:
            return 'excellent'
        elif rate >= 0.8:
            return 'good'
        elif rate >= 0.7:
            return 'average'
        else:
            return 'needs_improvement'
    
    def _grade_complexity(self, complexity: float) -> str:
        """复杂度评级"""
        if complexity >= 0.7:
            return 'high'
        elif complexity >= 0.4:
            return 'medium'
        else:
            return 'low'
    
    def _grade_consistency(self, consistency: float) -> str:
        """一致性评级"""
        if consistency >= 0.8:
            return 'very_consistent'
        elif consistency >= 0.6:
            return 'consistent'
        elif consistency >= 0.4:
            return 'moderate'
        else:
            return 'inconsistent'
    
    def _grade_adaptability(self, adaptability: float) -> str:
        """适应性评级"""
        if adaptability >= 0.8:
            return 'highly_adaptable'
        elif adaptability >= 0.6:
            return 'adaptable'
        elif adaptability >= 0.4:
            return 'moderately_adaptable'
        else:
            return 'needs_flexibility_improvement'


# 全局效率追踪器实例
productivity_tracker = ProductivityTracker()