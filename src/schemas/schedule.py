"""
日程数据模式定义
Schedule data schemas
"""

from datetime import datetime, date, time
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field, validator


class ScheduleStatus(str, Enum):
    """日程状态"""
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class SchedulePriority(str, Enum):
    """日程优先级"""
    LOW = "1"
    NORMAL = "2"
    HIGH = "3"
    URGENT = "4"
    CRITICAL = "5"


class ScheduleCategory(str, Enum):
    """日程分类"""
    PERSONAL = "personal"
    WORK = "work"
    STUDY = "study"
    MEETING = "meeting"
    HEALTH = "health"
    ENTERTAINMENT = "entertainment"
    OTHER = "other"


class ReminderType(str, Enum):
    """提醒类型"""
    NOTIFICATION = "notification"
    EMAIL = "email"
    SMS = "sms"
    SMART = "smart"


class ScheduleBase(BaseModel):
    """日程基础模型"""
    title: str = Field(..., min_length=1, max_length=200, description="日程标题")
    description: Optional[str] = Field(None, max_length=1000, description="日程描述")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    location_id: Optional[int] = Field(None, description="地点ID")
    priority: SchedulePriority = Field(SchedulePriority.NORMAL, description="优先级")
    category: ScheduleCategory = Field(ScheduleCategory.PERSONAL, description="分类")
    status: ScheduleStatus = Field(ScheduleStatus.PENDING, description="状态")
    recurrence_rule: Optional[str] = Field(None, description="重复规则JSON")
    ai_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="AI智能评分")

    @validator('end_time')
    def end_time_after_start_time(cls, v, values):
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('结束时间必须晚于开始时间')
        return v


class ScheduleCreate(ScheduleBase):
    """创建日程模型"""
    tags: Optional[List[str]] = Field(default_factory=list, description="标签列表")
    reminders: Optional[List[Dict[str, Any]]] = Field(default_factory=list, description="提醒设置")


class ScheduleUpdate(BaseModel):
    """更新日程模型"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location_id: Optional[int] = None
    priority: Optional[SchedulePriority] = None
    category: Optional[ScheduleCategory] = None
    status: Optional[ScheduleStatus] = None
    recurrence_rule: Optional[str] = None
    ai_score: Optional[float] = Field(None, ge=0.0, le=1.0)

    @validator('end_time')
    def end_time_after_start_time(cls, v, values):
        if v is not None and 'start_time' in values and values['start_time'] is not None:
            if v <= values['start_time']:
                raise ValueError('结束时间必须晚于开始时间')
        return v


class ScheduleInDB(ScheduleBase):
    """数据库中的日程模型"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Schedule(ScheduleInDB):
    """日程响应模型"""
    tags: Optional[List[str]] = []
    location: Optional[Dict[str, Any]] = None
    reminders: Optional[List[Dict[str, Any]]] = []


class ScheduleQuery(BaseModel):
    """日程查询模型"""
    start_date: Optional[date] = Field(None, description="开始日期")
    end_date: Optional[date] = Field(None, description="结束日期")
    category: Optional[ScheduleCategory] = None
    status: Optional[ScheduleStatus] = None
    priority: Optional[SchedulePriority] = None
    tags: Optional[List[str]] = Field(None, description="标签过滤")
    keyword: Optional[str] = Field(None, description="关键词搜索")
    limit: int = Field(100, ge=1, le=1000, description="返回数量限制")
    offset: int = Field(0, ge=0, description="偏移量")
    sort_by: str = Field("start_time", description="排序字段")
    sort_order: str = Field("asc", pattern="^(asc|desc)$", description="排序方向")


class ReminderBase(BaseModel):
    """提醒基础模型"""
    schedule_id: int = Field(..., description="日程ID")
    remind_at: datetime = Field(..., description="提醒时间")
    remind_type: ReminderType = Field(ReminderType.NOTIFICATION, description="提醒类型")
    ai_recommended: bool = Field(False, description="是否AI推荐")


class ReminderCreate(ReminderBase):
    """创建提醒模型"""
    pass


class ReminderUpdate(BaseModel):
    """更新提醒模型"""
    remind_at: Optional[datetime] = None
    remind_type: Optional[ReminderType] = None
    ai_recommended: Optional[bool] = None


class ReminderInDB(ReminderBase):
    """数据库中的提醒模型"""
    id: int
    is_sent: bool = Field(False, description="是否已发送")
    created_at: datetime

    class Config:
        from_attributes = True


class Reminder(ReminderInDB):
    """提醒响应模型"""
    schedule_title: Optional[str] = None


class LocationBase(BaseModel):
    """地点基础模型"""
    name: str = Field(..., min_length=1, max_length=100, description="地点名称")
    address: Optional[str] = Field(None, max_length=200, description="地址")
    latitude: Optional[float] = Field(None, ge=-90, le=90, description="纬度")
    longitude: Optional[float] = Field(None, ge=-180, le=180, description="经度")
    travel_time_cache: Optional[Dict[str, int]] = Field(default_factory=dict, description="交通时间缓存")


class LocationCreate(LocationBase):
    """创建地点模型"""
    pass


class LocationUpdate(BaseModel):
    """更新地点模型"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    address: Optional[str] = Field(None, max_length=200)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    travel_time_cache: Optional[Dict[str, int]] = None


class LocationInDB(LocationBase):
    """数据库中的地点模型"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class Location(LocationInDB):
    """地点响应模型"""
    schedule_count: Optional[int] = 0


class TagBase(BaseModel):
    """标签基础模型"""
    name: str = Field(..., min_length=1, max_length=50, description="标签名称")
    color: str = Field("#007ACC", description="标签颜色")


class TagCreate(TagBase):
    """创建标签模型"""
    pass


class TagUpdate(BaseModel):
    """更新标签模型"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    color: Optional[str] = None


class TagInDB(TagBase):
    """数据库中的标签模型"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class Tag(TagInDB):
    """标签响应模型"""
    usage_count: Optional[int] = 0