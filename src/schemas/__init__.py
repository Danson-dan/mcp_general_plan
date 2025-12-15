"""
数据模式模块
Data schemas module
"""

from .schedule import (
    Schedule,
    ScheduleCreate,
    ScheduleUpdate,
    ScheduleQuery,
    ScheduleStatus,
    SchedulePriority,
    ScheduleCategory,
    Reminder,
    ReminderCreate,
    ReminderUpdate,
    ReminderType,
    Location,
    LocationCreate,
    LocationUpdate,
    Tag,
    TagCreate,
    TagUpdate,
)

from .user import (
    UserPreferences,
    UserPreferencesCreate,
    UserPreferencesUpdate,
    ConversationContext,
    ConversationContextCreate,
)

from .analytics import (
    ProductivityAnalytics,
    ProductivityAnalyticsCreate,
    ProductivityAnalyticsUpdate,
    SmartSuggestion,
    SmartSuggestionCreate,
    SmartSuggestionUpdate,
    HabitInsight,
    ScheduleConflict,
    TimeBlockSuggestion,
    ProductivityReport,
)

__all__ = [
    # Schedule schemas
    "Schedule",
    "ScheduleCreate", 
    "ScheduleUpdate",
    "ScheduleQuery",
    "ScheduleStatus",
    "SchedulePriority",
    "ScheduleCategory",
    # Reminder schemas
    "Reminder",
    "ReminderCreate",
    "ReminderUpdate", 
    "ReminderType",
    # Location schemas
    "Location",
    "LocationCreate",
    "LocationUpdate",
    # Tag schemas
    "Tag",
    "TagCreate",
    "TagUpdate",
    # User schemas
    "UserPreferences",
    "UserPreferencesCreate",
    "UserPreferencesUpdate",
    "ConversationContext",
    "ConversationContextCreate",
    # Analytics schemas
    "ProductivityAnalytics",
    "ProductivityAnalyticsCreate",
    "ProductivityAnalyticsUpdate",
    "SmartSuggestion",
    "SmartSuggestionCreate",
    "SmartSuggestionUpdate",
    "HabitInsight",
    "ScheduleConflict",
    "TimeBlockSuggestion",
    "ProductivityReport",
]