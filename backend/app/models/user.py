"""用户数据模型"""

from datetime import datetime, timezone, timedelta

from sqlalchemy import Column, Integer, String, DateTime, Enum as SAEnum
import enum

from app.database import Base

# 北京时间
BEIJING_TZ = timezone(timedelta(hours=8))


class UserRole(str, enum.Enum):
    """用户角色枚举"""
    STUDENT = "student"       # 学生
    ADMIN = "admin"           # 管理员
    MAINTAINER = "maintainer" # 维修人员


class User(Base):
    """用户表"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True, comment="用户名")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    real_name = Column(String(50), nullable=False, comment="真实姓名")
    role = Column(
        SAEnum(UserRole),
        nullable=False,
        default=UserRole.STUDENT,
        comment="用户角色"
    )
    dorm_building = Column(String(50), nullable=True, comment="宿舍楼栋")
    dorm_room = Column(String(20), nullable=True, comment="宿舍房间号")
    phone = Column(String(20), nullable=True, comment="联系电话")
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
