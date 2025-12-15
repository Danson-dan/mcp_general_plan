"""
分析数据模式定义
Analytics data schemas
"""

from datetime import date, datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator


class ProductivityAnalyticsBase(BaseModel):
    """效率分析基础模型"""
    analysis_date: date = Field(..., alias="date", description="日期")
    total_schedules: int = Field(0, ge=0, description="总日程数")
    completed_schedules: int = Field(0, ge=0, description="完成日程数")
    focus_hours: float = Field(0.0, ge=0.0, description="专注小时数")
    interruptions: int = Field(0, ge=0, description="打断次数")
    mood_score: Optional[int] = Field(None, ge=1, le=5, description="心情评分")
    productivity_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="AI计算效率分数")

    @validator('completed_schedules')
    def completed_not_exceed_total(cls, v, values):
        if 'total_schedules' in values and v > values['total_schedules']:
            raise ValueError('完成日程数不能超过总日程数')
        return v


class ProductivityAnalyticsCreate(ProductivityAnalyticsBase):
    """创建效率分析模型"""
    
    class Config:
        populate_by_name = True


class ProductivityAnalyticsUpdate(BaseModel):
    """更新效率分析模型"""
    total_schedules: Optional[int] = Field(None, ge=0)
    completed_schedules: Optional[int] = Field(None, ge=0)
    focus_hours: Optional[float] = Field(None, ge=0.0)
    interruptions: Optional[int] = Field(None, ge=0)
    mood_score: Optional[int] = Field(None, ge=1, le=5)
    productivity_score: Optional[float] = Field(None, ge=0.0, le=1.0)

    @validator('completed_schedules')
    def completed_not_exceed_total(cls, v, values):
        # 这里需要在业务逻辑中处理，因为无法直接访问total_schedules
        return v


class ProductivityAnalyticsInDB(ProductivityAnalyticsBase):
    """数据库中的效率分析模型"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ProductivityAnalytics(ProductivityAnalyticsInDB):
    """效率分析响应模型"""
    completion_rate: Optional[float] = None

    def __init__(self, **data):
        super().__init__(**data)
        if self.total_schedules > 0:
            self.completion_rate = round(self.completed_schedules / self.total_schedules, 2)


class SmartSuggestionBase(BaseModel):
    """智能建议基础模型"""
    schedule_id: Optional[int] = Field(None, description="日程ID")
    suggestion_type: str = Field(..., description="建议类型")
    suggestion_content: str = Field(..., description="建议内容")
    confidence_score: float = Field(0.0, ge=0.0, le=1.0, description="置信度分数")
    is_accepted: bool = Field(False, description="是否被接受")


class SmartSuggestionCreate(SmartSuggestionBase):
    """创建智能建议模型"""
    pass


class SmartSuggestionUpdate(BaseModel):
    """更新智能建议模型"""
    suggestion_type: Optional[str] = None
    suggestion_content: Optional[str] = None
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    is_accepted: Optional[bool] = None


class SmartSuggestionInDB(SmartSuggestionBase):
    """数据库中的智能建议模型"""
    id: int
    created_at: datetime
    applied_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SmartSuggestion(SmartSuggestionInDB):
    """智能建议响应模型"""
    pass


class HabitInsight(BaseModel):
    """习惯洞察模型"""
    peak_productivity_hours: List[str] = Field(description="高效时段")
    preferred_meeting_days: List[str] = Field(description="偏好的会议日期")
    average_task_duration: float = Field(description="平均任务时长")
    completion_rate_trend: str = Field(description="完成率趋势")
    most_productive_day: str = Field(description="最高效日期")
    most_used_category: str = Field(description="最常用分类")
    time_allocation: Dict[str, float] = Field(description="时间分配")
    burnout_risk: str = Field(description="疲劳风险")
    recommendations: List[str] = Field(description="优化建议")


class ScheduleConflict(BaseModel):
    """日程冲突模型"""
    schedule1_id: int = Field(description="日程1 ID")
    schedule1_title: str = Field(description="日程1标题")
    schedule2_id: int = Field(description="日程2 ID")
    schedule2_title: str = Field(description="日程2标题")
    conflict_type: str = Field(description="冲突类型")
    conflict_duration: int = Field(description="冲突时长(分钟)")
    severity: str = Field(description="严重程度")
    suggested_resolution: List[str] = Field(description="建议解决方案")


class TimeBlockSuggestion(BaseModel):
    """时间块建议模型"""
    start_time: str = Field(description="开始时间")
    end_time: str = Field(description="结束时间")
    task_type: str = Field(description="任务类型")
    energy_level: str = Field(description="精力需求")
    priority: str = Field(description="优先级")
    reasoning: str = Field(description="建议理由")


class ProductivityReport(BaseModel):
    """生产力报告模型"""
    period: str = Field(description="报告周期")
    total_tasks: int = Field(description="总任务数")
    completed_tasks: int = Field(description="完成任务数")
    completion_rate: float = Field(description="完成率")
    average_focus_time: float = Field(description="平均专注时间")
    productivity_score: float = Field(description="生产力分数")
    top_categories: List[Dict[str, Any]] = Field(description="主要分类")
    insights: List[str] = Field(description="关键洞察")
    recommendations: List[str] = Field(description="改进建议")
    trends: Dict[str, str] = Field(description="趋势分析")