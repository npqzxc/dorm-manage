"""数据库种子数据填充模块"""

import logging
from datetime import datetime, timezone, timedelta

from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.models.repair import RepairOrder, RepairCategory, RepairUrgency, RepairStatus
from app.services.auth_service import hash_password

logger = logging.getLogger(__name__)

BEIJING_TZ = timezone(timedelta(hours=8))


def seed_data(db: Session):
    """填充演示数据"""
    # 检查是否已有数据
    if db.query(User).count() > 0:
        logger.info("数据库已有数据，跳过种子数据填充")
        return

    logger.info("开始填充种子数据...")

    # ========== 创建用户 ==========
    admin = User(
        username="admin",
        password_hash=hash_password("123456"),
        real_name="系统管理员",
        role=UserRole.ADMIN,
        phone="13800000001",
    )

    maintainer1 = User(
        username="worker01",
        password_hash=hash_password("123456"),
        real_name="张师傅",
        role=UserRole.MAINTAINER,
        phone="13800000002",
    )

    maintainer2 = User(
        username="worker02",
        password_hash=hash_password("123456"),
        real_name="李师傅",
        role=UserRole.MAINTAINER,
        phone="13800000003",
    )

    student1 = User(
        username="student01",
        password_hash=hash_password("123456"),
        real_name="王小明",
        role=UserRole.STUDENT,
        dorm_building="1号楼",
        dorm_room="302",
        phone="13900000001",
    )

    student2 = User(
        username="student02",
        password_hash=hash_password("123456"),
        real_name="李小红",
        role=UserRole.STUDENT,
        dorm_building="2号楼",
        dorm_room="415",
        phone="13900000002",
    )

    student3 = User(
        username="student03",
        password_hash=hash_password("123456"),
        real_name="赵小刚",
        role=UserRole.STUDENT,
        dorm_building="3号楼",
        dorm_room="618",
        phone="13900000003",
    )

    db.add_all([admin, maintainer1, maintainer2, student1, student2, student3])
    db.flush()

    # ========== 创建报修工单 ==========
    now = datetime.now(BEIJING_TZ)
    orders = [
        RepairOrder(
            order_no="BX202602100001",
            user_id=student1.id,
            title="宿舍水龙头漏水",
            description="洗手间的水龙头一直在滴水，关不紧，已经持续两天了，地面都是水。",
            category=RepairCategory.PLUMBING,
            location="1号楼302室 - 洗手间",
            urgency=RepairUrgency.HIGH,
            status=RepairStatus.ASSIGNED,
            assigned_to=maintainer1.id,
            created_at=now - timedelta(days=2),
            updated_at=now - timedelta(days=1),
        ),
        RepairOrder(
            order_no="BX202602100002",
            user_id=student1.id,
            title="空调不制热",
            description="宿舍空调开了制热模式后只吹冷风，温度一直上不去，室外温度很低非常冷。",
            category=RepairCategory.AIR_CONDITION,
            location="1号楼302室",
            urgency=RepairUrgency.URGENT,
            status=RepairStatus.COMPLETED,
            assigned_to=maintainer2.id,
            admin_remark="已更换压缩机",
            feedback="维修很及时，空调已恢复制热，感！",
            created_at=now - timedelta(days=5),
            updated_at=now - timedelta(days=3),
            resolved_at=now - timedelta(days=3),
        ),
        RepairOrder(
            order_no="BX202602100003",
            user_id=student2.id,
            title="宿舍门锁故障",
            description="门锁钥匙插入后无法转动，需要用力才能打开，担心哪天打不开。",
            category=RepairCategory.DOOR_LOCK,
            location="2号楼415室",
            urgency=RepairUrgency.MEDIUM,
            status=RepairStatus.PENDING,
            created_at=now - timedelta(hours=6),
            updated_at=now - timedelta(hours=6),
        ),
        RepairOrder(
            order_no="BX202602100004",
            user_id=student2.id,
            title="网络连接不稳定",
            description="宿舍WiFi信号很弱，经常断线，严重影响学习和上网课。晚上高峰期几乎无法使用。",
            category=RepairCategory.NETWORK,
            location="2号楼4层",
            urgency=RepairUrgency.HIGH,
            status=RepairStatus.IN_PROGRESS,
            assigned_to=maintainer1.id,
            admin_remark="已反馈至网络中心，正在排查",
            created_at=now - timedelta(days=1),
            updated_at=now - timedelta(hours=3),
        ),
        RepairOrder(
            order_no="BX202602100005",
            user_id=student3.id,
            title="书桌抽屉滑轨坏了",
            description="书桌的抽屉滑轨脱落，抽屉无法正常推拉，书本文具经常掉出来。",
            category=RepairCategory.FURNITURE,
            location="3号楼618室",
            urgency=RepairUrgency.LOW,
            status=RepairStatus.PENDING,
            created_at=now - timedelta(hours=2),
            updated_at=now - timedelta(hours=2),
        ),
        RepairOrder(
            order_no="BX202602100006",
            user_id=student3.id,
            title="宿舍灯管不亮",
            description="阳台的灯管突然不亮了，开关按了没反应，可能是灯管或镇流器坏了。",
            category=RepairCategory.ELECTRICAL,
            location="3号楼618室 - 阳台",
            urgency=RepairUrgency.MEDIUM,
            status=RepairStatus.ASSIGNED,
            assigned_to=maintainer2.id,
            created_at=now - timedelta(days=1, hours=5),
            updated_at=now - timedelta(hours=10),
        ),
        RepairOrder(
            order_no="BX202602100007",
            user_id=student1.id,
            title="卫生间下水道堵塞",
            description="卫生间下水道排水很慢，洗澡时水漫到脚踝。",
            category=RepairCategory.PLUMBING,
            location="1号楼302室 - 卫生间",
            urgency=RepairUrgency.HIGH,
            status=RepairStatus.COMPLETED,
            assigned_to=maintainer1.id,
            feedback="下水道已疏通，排水恢复正常",
            admin_remark="使用管道疏通剂处理",
            created_at=now - timedelta(days=8),
            updated_at=now - timedelta(days=6),
            resolved_at=now - timedelta(days=6),
        ),
    ]

    db.add_all(orders)
    db.commit()

    logger.info(
        "种子数据填充完成: %d 个用户, %d 个报修工单",
        db.query(User).count(),
        db.query(RepairOrder).count(),
    )
