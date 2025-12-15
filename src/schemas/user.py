"""
用户数据模式定义
User data schemas
"""

from datetime import time, datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, validator


class UserPreferencesBase(BaseModel):
    """用户偏好基础模型"""
    working_hours_start: time = Field(time(9, 0), description="工作时间开始")
    working_hours_end: time = Field(time(18, 0), description="工作时间结束")
    timezone: str = Field("Asia/Shanghai", description="时区")
    default_reminder_minutes: int = Field(15, ge=0, le=1440, description="默认提醒分钟数")
    preferred_language: str = Field("zh-CN", description="偏好语言")
    auto_prioritize: bool = Field(True, description="自动优先级")
    context_memory_days: int = Field(7, ge=1, le=30, description="上下文记忆天数")
    ai_assistance_level: int = Field(2, ge=1, le=5, description="AI辅助级别")

    @validator('working_hours_end')
    def working_hours_end_after_start(cls, v, values):
        if 'working_hours_start' in values and v <= values['working_hours_start']:
            raise ValueError('工作时间结束必须晚于开始时间')
        return v


class UserPreferencesCreate(UserPreferencesBase):
    """创建用户偏好模型"""
    pass


class UserPreferencesUpdate(BaseModel):
    """更新用户偏好模型"""
    working_hours_start: Optional[time] = None
    working_hours_end: Optional[time] = None
    timezone: Optional[str] = None
    default_reminder_minutes: Optional[int] = Field(None, ge=0, le=1440)
    preferred_language: Optional[str] = None
    auto_prioritize: Optional[bool] = None
    context_memory_days: Optional[int] = Field(None, ge=1, le=30)
    ai_assistance_level: Optional[int] = Field(None, ge=1, le=5)

    @validator('working_hours_end')
    def working_hours_end_after_start(cls, v, values):
        if v is not None and 'working_hours_start' in values and values['working_hours_start'] is not None:
            if v <= values['working_hours_start']:
                raise ValueError('工作时间结束必须晚于开始时间')
        return v


class UserPreferencesInDB(UserPreferencesBase):
    """数据库中的用户偏好模型"""
    id: int

    class Config:
        from_attributes = True


class UserPreferences(UserPreferencesInDB):
    """用户偏好响应模型"""
    pass


class ConversationContextBase(BaseModel):
    """对话上下文基础模型"""
    session_id: str = Field(..., description="会话ID")
    context_data: Dict[str, Any] = Field(default_factory=dict, description="上下文数据JSON")
    expires_at: Optional[datetime] = Field(None, description="过期时间")


class ConversationContextCreate(ConversationContextBase):
    """创建对话上下文模型"""
    pass


class ConversationContextInDB(ConversationContextBase):
    """数据库中的对话上下文模型"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationContext(ConversationContextInDB):
    """对话上下文响应模型"""
    pass