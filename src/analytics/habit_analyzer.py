"""
用户习惯洞察分析器
User Habit Insights Analyzer
"""

from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict, Counter
import statistics
from ..database import ScheduleOperations
from ..services.schedule_service import ScheduleService


class HabitAnalyzer:
    """用户习惯分析器"""
    
    def __init__(self):
        # 分析周期配置
        self.analysis_periods = {
            'week': 7,
            'month': 30,
            'quarter': 90,
            'year': 365
        }
        
        # 习惯模式配置
        self.habit_patterns = {
            'time_preferences': {
                'morning': (6, 12),
                'afternoon': (12, 18),
                'evening': (18, 24),
                'night': (0, 6)
            },
            'work_days': [0, 1, 2, 3, 4],  # 周一到周五
            'weekend': [5, 6],              # 周六、周日
            'peak_hours': [(9, 11), (14, 16), (19, 21)]  # 高效时间段
        }
        
        # 评分权重
        self.scoring_weights = {
            'consistency': 0.3,      # 一致性权重
            'efficiency': 0.25,      # 效率权重
            'balance': 0.2,          # 平衡性权重
            'regularity': 0.15,      # 规律性权重
            'flexibility': 0.1        # 灵活性权重
        }
    
    def analyze_user_habits(
        self, 
        analysis_period: str = 'month',
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        分析用户习惯
        
        Args:
            analysis_period: 分析周期 ('week', 'month', 'quarter', 'year')
            user_id: 用户ID（可选，用于多用户系统）
            
        Returns:
            习惯分析结果
        """
        try:
            # 获取分析时间范围
            days_back = self.analysis_periods.get(analysis_period, 30)
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days_back)
            
            # 获取日程数据
            schedules_data = self._get_schedules_for_analysis(start_date, end_date)
            
            if not schedules_data:
                return {
                    "success": False,
                    "message": f"在过去的{days_back}天内没有找到日程数据，无法进行习惯分析",
                    "analysis_period": analysis_period
                }
            
            # 执行各种分析
            time_preferences = self._analyze_time_preferences(schedules_data)
            category_patterns = self._analyze_category_patterns(schedules_data)
            work_life_balance = self._analyze_work_life_balance(schedules_data)
            productivity_patterns = self._analyze_productivity_patterns(schedules_data)
            completion_patterns = self._analyze_completion_patterns(schedules_data)
            flexibility_score = self._analyze_flexibility(schedules_data)
            
            # 计算总体习惯分数
            overall_score = self._calculate_overall_habit_score({
                'time_preferences': time_preferences,
                'category_patterns': category_patterns,
                'work_life_balance': work_life_balance,
                'productivity_patterns': productivity_patterns,
                'completion_patterns': completion_patterns,
                'flexibility_score': flexibility_score
            })
            
            # 生成习惯洞察和建议
            insights = self._generate_habit_insights({
                'time_preferences': time_preferences,
                'category_patterns': category_patterns,
                'work_life_balance': work_life_balance,
                'productivity_patterns': productivity_patterns,
                'completion_patterns': completion_patterns,
                'flexibility_score': flexibility_score,
                'overall_score': overall_score
            })
            
            return {
                "success": True,
                "analysis_period": analysis_period,
                "data_range": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "total_schedules": len(schedules_data)
                },
                "habit_analysis": {
                    "time_preferences": time_preferences,
                    "category_patterns": category_patterns,
                    "work_life_balance": work_life_balance,
                    "productivity_patterns": productivity_patterns,
                    "completion_patterns": completion_patterns,
                    "flexibility_score": flexibility_score,
                    "overall_score": overall_score
                },
                "insights": insights,
                "recommendations": self._generate_habit_recommendations(insights),
                "analysis_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"习惯分析失败: {str(e)}",
                "analysis_period": analysis_period
            }
    
    def _get_schedules_for_analysis(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """获取用于分析的日程数据"""
        try:
            # 构建查询参数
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
            
            if result.get('success'):
                return result.get('schedules', [])
            else:
                return []
                
        except Exception as e:
            print(f"获取日程数据失败: {str(e)}")
            return []
    
    def _analyze_time_preferences(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析时间偏好"""
        # 按时间段统计
        time_period_counts = defaultdict(int)
        hourly_distribution = defaultdict(int)
        weekday_distribution = defaultdict(int)
        
        for schedule in schedules:
            try:
                start_time = datetime.fromisoformat(schedule['start_time'])
                hour = start_time.hour
                weekday = start_time.weekday()
                
                # 统计小时分布
                hourly_distribution[hour] += 1
                
                # 统计星期几分布
                weekday_distribution[weekday] += 1
                
                # 统计时间段
                for period, (start_hour, end_hour) in self.habit_patterns['time_preferences'].items():
                    if start_hour <= hour < end_hour:
                        time_period_counts[period] += 1
                        break
                        
            except Exception:
                continue
        
        # 分析最活跃时间段
        most_active_period = max(time_period_counts.items(), key=lambda x: x[1])[0] if time_period_counts else 'unknown'
        most_active_hour = max(hourly_distribution.items(), key=lambda x: x[1])[0] if hourly_distribution else 12
        most_active_weekday = max(weekday_distribution.items(), key=lambda x: x[1])[0] if weekday_distribution else 0
        
        # 计算工作日vs周末偏好
        work_day_count = sum(weekday_distribution[day] for day in self.habit_patterns['work_days'])
        weekend_count = sum(weekday_distribution[day] for day in self.habit_patterns['weekend'])
        
        # 计算规律性分数
        regularity_score = self._calculate_time_regularity(hourly_distribution)
        
        return {
            "most_active_period": most_active_period,
            "most_active_hour": most_active_hour,
            "most_active_weekday": self._get_weekday_name(most_active_weekday),
            "time_period_distribution": dict(time_period_counts),
            "hourly_distribution": dict(hourly_distribution),
            "weekday_distribution": {
                self._get_weekday_name(day): count 
                for day, count in weekday_distribution.items()
            },
            "work_weekend_ratio": {
                "work_days": work_day_count,
                "weekends": weekend_count,
                "work_preference": work_day_count / (work_day_count + weekend_count) if (work_day_count + weekend_count) > 0 else 0
            },
            "regularity_score": regularity_score,
            "analysis": self._analyze_time_pattern_description(time_period_counts, regularity_score)
        }
    
    def _analyze_category_patterns(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析分类模式"""
        category_counts = Counter()
        category_by_time = defaultdict(lambda: defaultdict(int))
        
        for schedule in schedules:
            category = schedule.get('category', 'unknown')
            category_counts[category] += 1
            
            # 按时间段统计分类
            try:
                start_time = datetime.fromisoformat(schedule['start_time'])
                hour = start_time.hour
                
                for period, (start_hour, end_hour) in self.habit_patterns['time_preferences'].items():
                    if start_hour <= hour < end_hour:
                        category_by_time[period][category] += 1
                        break
            except:
                continue
        
        # 计算分类多样性
        total_schedules = len(schedules)
        category_diversity = len(category_counts) / total_schedules if total_schedules > 0 else 0
        
        # 找出主要分类
        if category_counts:
            main_category = max(category_counts.items(), key=lambda x: x[1])
            main_category_ratio = main_category[1] / total_schedules
        else:
            main_category = ('unknown', 0)
            main_category_ratio = 0
        
        return {
            "category_distribution": dict(category_counts),
            "main_category": {
                "name": main_category[0],
                "count": main_category[1],
                "percentage": main_category_ratio
            },
            "category_diversity": category_diversity,
            "category_by_time_period": {
                period: dict(categories) 
                for period, categories in category_by_time.items()
            },
            "analysis": self._analyze_category_pattern_description(category_counts, category_diversity)
        }
    
    def _analyze_work_life_balance(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析工作生活平衡"""
        work_count = 0
        personal_count = 0
        work_hours = []
        personal_hours = []
        
        for schedule in schedules:
            category = schedule.get('category', 'unknown')
            try:
                start_time = datetime.fromisoformat(schedule['start_time'])
                end_time = datetime.fromisoformat(schedule['end_time'])
                duration_hours = (end_time - start_time).total_seconds() / 3600
                
                if category in ['work', 'meeting']:
                    work_count += 1
                    work_hours.append(duration_hours)
                elif category in ['personal', 'entertainment', 'health']:
                    personal_count += 1
                    personal_hours.append(duration_hours)
            except:
                continue
        
        total_work_hours = sum(work_hours)
        total_personal_hours = sum(personal_hours)
        total_hours = total_work_hours + total_personal_hours
        
        # 计算平衡分数
        if total_hours > 0:
            work_ratio = total_work_hours / total_hours
            personal_ratio = total_personal_hours / total_hours
            
            # 理想的工作时间比例约为60-70%
            ideal_work_ratio = 0.65
            balance_score = 1.0 - abs(work_ratio - ideal_work_ratio)
        else:
            work_ratio = 0
            personal_ratio = 0
            balance_score = 0
        
        return {
            "schedule_counts": {
                "work": work_count,
                "personal": personal_count
            },
            "time_distribution": {
                "work_hours": round(total_work_hours, 1),
                "personal_hours": round(total_personal_hours, 1),
                "work_ratio": round(work_ratio, 3),
                "personal_ratio": round(personal_ratio, 3)
            },
            "average_duration": {
                "work": round(statistics.mean(work_hours), 1) if work_hours else 0,
                "personal": round(statistics.mean(personal_hours), 1) if personal_hours else 0
            },
            "balance_score": round(balance_score, 3),
            "analysis": self._analyze_balance_description(balance_score, work_ratio, personal_ratio)
        }
    
    def _analyze_productivity_patterns(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析效率模式"""
        hourly_productivity = defaultdict(list)
        weekday_productivity = defaultdict(list)
        
        for schedule in schedules:
            try:
                start_time = datetime.fromisoformat(schedule['start_time'])
                hour = start_time.hour
                weekday = start_time.weekday()
                
                # 根据优先级评估效率
                priority = schedule.get('priority', 'normal')
                priority_scores = {
                    'critical': 5,
                    'urgent': 4,
                    'high': 3,
                    'normal': 2,
                    'low': 1
                }
                productivity_score = priority_scores.get(priority, 2)
                
                hourly_productivity[hour].append(productivity_score)
                weekday_productivity[weekday].append(productivity_score)
                
            except:
                continue
        
        # 计算平均效率
        hourly_avg = {
            hour: statistics.mean(scores) 
            for hour, scores in hourly_productivity.items() 
            if scores
        }
        
        weekday_avg = {
            weekday: statistics.mean(scores)
            for weekday, scores in weekday_productivity.items()
            if scores
        }
        
        # 找出最高效时间段
        if hourly_avg:
            peak_hour = max(hourly_avg.items(), key=lambda x: x[1])[0]
            peak_score = hourly_avg[peak_hour]
        else:
            peak_hour = 10
            peak_score = 0
        
        if weekday_avg:
            peak_weekday = max(weekday_avg.items(), key=lambda x: x[1])[0]
            weekday_peak_score = weekday_avg[peak_weekday]
        else:
            peak_weekday = 1
            weekday_peak_score = 0
        
        # 计算效率一致性
        if hourly_avg:
            efficiency_consistency = 1.0 - (statistics.stdev(hourly_avg.values()) / max(hourly_avg.values())) if max(hourly_avg.values()) > 0 else 0
        else:
            efficiency_consistency = 0
        
        return {
            "peak_productivity_hour": peak_hour,
            "peak_productivity_score": peak_score,
            "peak_productivity_weekday": self._get_weekday_name(peak_weekday),
            "weekday_peak_score": weekday_peak_score,
            "hourly_productivity": {hour: round(score, 2) for hour, score in hourly_avg.items()},
            "weekday_productivity": {
                self._get_weekday_name(day): round(score, 2) 
                for day, score in weekday_avg.items()
            },
            "efficiency_consistency": round(efficiency_consistency, 3),
            "analysis": self._analyze_productivity_description(peak_hour, peak_score, efficiency_consistency)
        }
    
    def _analyze_completion_patterns(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析完成模式"""
        status_counts = Counter()
        completion_by_category = defaultdict(lambda: {'completed': 0, 'total': 0})
        
        for schedule in schedules:
            status = schedule.get('status', 'pending')
            category = schedule.get('category', 'unknown')
            
            status_counts[status] += 1
            completion_by_category[category]['total'] += 1
            
            if status == 'completed':
                completion_by_category[category]['completed'] += 1
        
        # 计算总体完成率
        total_schedules = len(schedules)
        completed_count = status_counts.get('completed', 0)
        overall_completion_rate = completed_count / total_schedules if total_schedules > 0 else 0
        
        # 计算分类完成率
        category_completion_rates = {}
        for category, counts in completion_by_category.items():
            if counts['total'] > 0:
                rate = counts['completed'] / counts['total']
                category_completion_rates[category] = round(rate, 3)
        
        # 计算完成一致性
        if category_completion_rates:
            completion_consistency = 1.0 - (statistics.stdev(category_completion_rates.values()) / max(category_completion_rates.values())) if max(category_completion_rates.values()) > 0 else 0
        else:
            completion_consistency = 0
        
        return {
            "status_distribution": dict(status_counts),
            "overall_completion_rate": round(overall_completion_rate, 3),
            "category_completion_rates": category_completion_rates,
            "completion_consistency": round(completion_consistency, 3),
            "analysis": self._analyze_completion_description(overall_completion_rate, completion_consistency)
        }
    
    def _analyze_flexibility(self, schedules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析灵活性"""
        # 计算日程类型多样性
        categories = set(schedule.get('category', 'unknown') for schedule in schedules)
        priorities = set(schedule.get('priority', 'normal') for schedule in schedules)
        
        # 计算时间分布的广度
        hours = set()
        weekdays = set()
        
        for schedule in schedules:
            try:
                start_time = datetime.fromisoformat(schedule['start_time'])
                hours.add(start_time.hour)
                weekdays.add(start_time.weekday())
            except:
                continue
        
        # 计算灵活性分数
        category_diversity = len(categories) / 6  # 最多6个主要分类
        priority_diversity = len(priorities) / 5  # 最多5个优先级
        time_diversity = len(hours) / 24  # 24小时
        weekday_diversity = len(weekdays) / 7  # 7天
        
        flexibility_score = (category_diversity + priority_diversity + time_diversity + weekday_diversity) / 4
        
        return {
            "category_diversity": round(category_diversity, 3),
            "priority_diversity": round(priority_diversity, 3),
            "time_diversity": round(time_diversity, 3),
            "weekday_diversity": round(weekday_diversity, 3),
            "overall_flexibility": round(flexibility_score, 3),
            "analysis": self._analyze_flexibility_description(flexibility_score)
        }
    
    def _calculate_overall_habit_score(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """计算总体习惯分数"""
        # 提取各项分数
        time_score = analysis_results['time_preferences']['regularity_score']
        balance_score = analysis_results['work_life_balance']['balance_score']
        productivity_score = analysis_results['productivity_patterns']['efficiency_consistency']
        completion_score = analysis_results['completion_patterns']['completion_consistency']
        flexibility_score = analysis_results['flexibility_score']['overall_flexibility']
        
        # 加权计算总分
        total_score = (
            time_score * self.scoring_weights['consistency'] +
            productivity_score * self.scoring_weights['efficiency'] +
            balance_score * self.scoring_weights['balance'] +
            completion_score * self.scoring_weights['regularity'] +
            flexibility_score * self.scoring_weights['flexibility']
        )
        
        # 确定等级
        if total_score >= 0.8:
            grade = 'excellent'
        elif total_score >= 0.6:
            grade = 'good'
        elif total_score >= 0.4:
            grade = 'average'
        else:
            grade = 'needs_improvement'
        
        return {
            "overall_score": round(total_score, 3),
            "grade": grade,
            "component_scores": {
                "time_consistency": round(time_score, 3),
                "productivity": round(productivity_score, 3),
                "work_life_balance": round(balance_score, 3),
                "completion_consistency": round(completion_score, 3),
                "flexibility": round(flexibility_score, 3)
            }
        }
    
    def _generate_habit_insights(self, analysis_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成习惯洞察"""
        insights = []
        
        # 时间偏好洞察
        time_prefs = analysis_results['time_preferences']
        if time_prefs['regularity_score'] > 0.7:
            insights.append({
                "type": "strength",
                "title": "规律性强",
                "description": f"您在{time_prefs['most_active_period']}时段最为活跃，且有很强的规律性",
                "impact": "high"
            })
        
        # 工作生活平衡洞察
        balance = analysis_results['work_life_balance']
        if balance['balance_score'] > 0.8:
            insights.append({
                "type": "strength",
                "title": "工作生活平衡良好",
                "description": f"您的工作与个人时间分配较为合理，工作占比{balance['time_distribution']['work_ratio']:.1%}",
                "impact": "high"
            })
        elif balance['balance_score'] < 0.4:
            insights.append({
                "type": "improvement",
                "title": "需要改善工作生活平衡",
                "description": f"工作占比{balance['time_distribution']['work_ratio']:.1%}，建议增加个人时间",
                "impact": "high"
            })
        
        # 效率模式洞察
        productivity = analysis_results['productivity_patterns']
        if productivity['efficiency_consistency'] > 0.7:
            insights.append({
                "type": "strength",
                "title": "效率稳定",
                "description": f"您在{productivity['peak_productivity_hour']}点效率最高，且整体效率较为稳定",
                "impact": "medium"
            })
        
        # 完成模式洞察
        completion = analysis_results['completion_patterns']
        if completion['overall_completion_rate'] > 0.8:
            insights.append({
                "type": "strength",
                "title": "完成率高",
                "description": f"您的日程完成率达到{completion['overall_completion_rate']:.1%}，执行力强",
                "impact": "high"
            })
        elif completion['overall_completion_rate'] < 0.5:
            insights.append({
                "type": "improvement",
                "title": "需要提升完成率",
                "description": f"当前完成率为{completion['overall_completion_rate']:.1%}，建议优化时间规划",
                "impact": "high"
            })
        
        return insights
    
    def _generate_habit_recommendations(self, insights: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """生成习惯建议"""
        recommendations = []
        
        # 基于洞察生成建议
        improvement_insights = [i for i in insights if i['type'] == 'improvement']
        
        for insight in improvement_insights:
            if '工作生活平衡' in insight['title']:
                recommendations.append({
                    "category": "work_life_balance",
                    "title": "增加个人时间",
                    "description": "建议每天安排至少1小时的个人时间，用于运动、爱好或休息",
                    "actionable_steps": [
                        "在日历中预留固定的个人时间",
                        "设置个人时间提醒",
                        "尝试将工作集中在特定时间段"
                    ]
                })
            
            elif '完成率' in insight['title']:
                recommendations.append({
                    "category": "productivity",
                    "title": "提升日程完成率",
                    "description": "优化时间规划，设置更合理的目标和提醒",
                    "actionable_steps": [
                        "使用智能提醒功能",
                        "避免过度安排日程",
                        "优先完成重要任务"
                    ]
                })
        
        # 通用建议
        if not recommendations:
            recommendations.append({
                "category": "maintenance",
                "title": "保持良好习惯",
                "description": "继续维持当前的优秀习惯，定期回顾和优化",
                "actionable_steps": [
                    "每周回顾日程安排",
                    "每月评估时间使用效率",
                    "根据需要调整日程策略"
                ]
            })
        
        return recommendations
    
    def _calculate_time_regularity(self, hourly_distribution: Dict[int, int]) -> float:
        """计算时间规律性"""
        if not hourly_distribution:
            return 0.0
        
        # 计算集中度，越集中越规律
        total_schedules = sum(hourly_distribution.values())
        if total_schedules == 0:
            return 0.0
        
        # 找出最活跃的小时
        peak_hour = max(hourly_distribution.items(), key=lambda x: x[1])[0]
        peak_count = hourly_distribution[peak_hour]
        
        # 计算在高峰时间段±2小时内的日程比例
        nearby_hours = sum(
            hourly_distribution.get(hour, 0) 
            for hour in range(peak_hour - 2, peak_hour + 3)
        )
        
        regularity = nearby_hours / total_schedules
        return min(regularity, 1.0)
    
    def _get_weekday_name(self, weekday: int) -> str:
        """获取星期名称"""
        weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        return weekday_names[weekday] if 0 <= weekday <= 6 else '未知'
    
    def _analyze_time_pattern_description(self, time_period_counts: Dict[str, int], regularity_score: float) -> str:
        """分析时间模式描述"""
        if not time_period_counts:
            return "数据不足，无法分析时间偏好"
        
        most_period = max(time_period_counts.items(), key=lambda x: x[1])[0]
        
        if regularity_score > 0.7:
            return f"您是一个很有规律的人，主要在{most_period}安排日程，时间管理良好"
        elif regularity_score > 0.4:
            return f"您有一定的规律性，倾向于在{most_period}安排事务"
        else:
            return f"您的日程安排较为灵活，没有明显的时间偏好"
    
    def _analyze_category_pattern_description(self, category_counts: Counter, diversity: float) -> str:
        """分析分类模式描述"""
        if not category_counts:
            return "数据不足，无法分析分类偏好"
        
        main_category = max(category_counts.items(), key=lambda x: x[1])[0]
        
        if diversity > 0.5:
            return f"您的日程类型丰富多样，主要关注{main_category}，同时也兼顾其他方面"
        else:
            return f"您主要专注于{main_category}相关的日程"
    
    def _analyze_balance_description(self, balance_score: float, work_ratio: float, personal_ratio: float) -> str:
        """分析平衡状况描述"""
        if balance_score > 0.8:
            return "您的工作生活平衡状态良好，工作与个人时间分配合理"
        elif balance_score > 0.5:
            return "您的工作生活基本平衡，但仍有改善空间"
        else:
            return "您需要关注工作生活平衡，建议增加个人时间"
    
    def _analyze_productivity_description(self, peak_hour: int, peak_score: float, consistency: float) -> str:
        """分析效率模式描述"""
        if consistency > 0.7:
            return f"您的效率模式稳定，在{peak_hour}点达到峰值，整体表现良好"
        elif consistency > 0.4:
            return f"您在{peak_hour}点效率较高，但可以进一步提升整体稳定性"
        else:
            return "您的效率波动较大，建议找出最佳工作时间并规律化"
    
    def _analyze_completion_description(self, completion_rate: float, consistency: float) -> str:
        """分析完成模式描述"""
        if completion_rate > 0.8:
            return "您的日程完成率很高，执行力强"
        elif completion_rate > 0.6:
            return "您的日程完成率良好，建议继续提升"
        else:
            return "您的日程完成率偏低，建议优化时间规划和目标设定"
    
    def _analyze_flexibility_description(self, flexibility_score: float) -> str:
        """分析灵活性描述"""
        if flexibility_score > 0.7:
            return "您的日程安排灵活多样，适应性强"
        elif flexibility_score > 0.4:
            return "您的日程安排有一定灵活性"
        else:
            return "您的日程安排较为规律，可以考虑增加一些灵活性"


# 全局习惯分析器实例
habit_analyzer = HabitAnalyzer()