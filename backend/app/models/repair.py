"""报修工单数据模型"""

from datetime import datetime, timezone, timedelta

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
import enum

from app.database import Base

BEIJING_TZ = timezone(timedelta(hours=8))


class RepairCategory(str, enum.Enum):
    """报修类别枚举"""
    ELECTRICAL = "electrical"   # 电路问题
    PLUMBING = "plumbing"       # 水管问题
    FURNITURE = "furniture"     # 家具损坏
    DOOR_LOCK = "door_lock"     # 门锁问题
    NETWORK = "network"         # 网络故障
    AIR_CONDITION = "air_condition"  # 空调问题
    OTHER = "other"             # 其他


class RepairUrgency(str, enum.Enum):
    """紧急程度枚举"""
    LOW = "low"         # 低 - 一般维修
    MEDIUM = "medium"   # 中 - 较为紧急
    HIGH = "high"       # 高 - 很紧急
    URGENT = "urgent"   # 紧急 - 立即处理


class RepairStatus(str, enum.Enum):
    """工单状态枚举"""
    PENDING = "pending"         # 待处理
    ASSIGNED = "assigned"       # 已分配
    IN_PROGRESS = "in_progress" # 维修中
    COMPLETED = "completed"     # 已完成
    CANCELLED = "cancelled"     # 已取消
    REJECTED = "rejected"       # 已驳回


class RepairOrder(Base):
    """报修工单表"""
    __tablename__ = "repair_orders"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_no = Column(String(30), unique=True, nullable=False, index=True, comment="工单编号")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="报修用户ID")
    title = Column(String(100), nullable=False, comment="报修标题")
    description = Column(Text, nullable=False, comment="问题描述")
    category = Column(
        SAEnum(RepairCategory),
        nullable=False,
        default=RepairCategory.OTHER,
        comment="报修类别"
    )
    location = Column(String(200), nullable=False, comment="报修地点")
    urgency = Column(
        SAEnum(RepairUrgency),
        nullable=False,
        default=RepairUrgency.MEDIUM,
        comment="紧急程度"
    )
    status = Column(
        SAEnum(RepairStatus),
        nullable=False,
        default=RepairStatus.PENDING,
        comment="工单状态"
    )
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True, comment="指派维修人员ID")
    feedback = Column(Text, nullable=True, comment="用户反馈")
    admin_remark = Column(Text, nullable=True, comment="管理员备注")
    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(BEIJING_TZ),
        comment="创建时间"
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(BEIJING_TZ),
        onupdate=lambda: datetime.now(BEIJING_TZ),
        comment="更新时间"
    )
    resolved_at = Column(DateTime, nullable=True, comment="完成时间")

    # 关系
    user = relationship("User", foreign_keys=[user_id], backref="repair_orders")
    assignee = relationship("User", foreign_keys=[assigned_to], backref="assigned_orders")
