"""Veri modeli (SQLAlchemy 2) – SRS'teki tüm varlıklar, modül bazında.

Alembic ``Base.metadata``'yı bu paketten okur; tüm modeller burada içe aktarılır.
"""

from fitdenge.models.account import EXPERT_ROLES, User, UserRole, UserSession
from fitdenge.models.base import Base
from fitdenge.models.community import Comment, Follow, Like, Post
from fitdenge.models.expert import (
    ApplicationDocument,
    ApplicationStatus,
    ExpertApplication,
    ExpertProfile,
)
from fitdenge.models.nutrition import Food, MealItem, MealType
from fitdenge.models.room import (
    DailySummaryCard,
    Message,
    Program,
    ProgramItem,
    ProgramItemStatus,
    ProgramType,
    Room,
)
from fitdenge.models.subscription import Subscription, SubscriptionStatus
from fitdenge.models.tracking import MetValue, WaterLog, WaterSetting, Workout, WorkoutType

__all__ = [
    "EXPERT_ROLES",
    "ApplicationDocument",
    "ApplicationStatus",
    "Base",
    "Comment",
    "DailySummaryCard",
    "ExpertApplication",
    "ExpertProfile",
    "Follow",
    "Food",
    "Like",
    "MealItem",
    "MealType",
    "Message",
    "MetValue",
    "Post",
    "Program",
    "ProgramItem",
    "ProgramItemStatus",
    "ProgramType",
    "Room",
    "Subscription",
    "SubscriptionStatus",
    "User",
    "UserRole",
    "UserSession",
    "WaterLog",
    "WaterSetting",
    "Workout",
    "WorkoutType",
]
