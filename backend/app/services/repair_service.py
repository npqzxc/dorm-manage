"""报修工单服务模块"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status

from app.models.repair import RepairOrder, RepairCategory, RepairUrgency, RepairStatus
from app.models.user import User, UserRole

logger = logging.getLogger(__name__)

BEIJING_TZ = timezone(timedelta(hours=8))

# 工单编号计数器
_order_counter = 0


def _generate_order_no(db: Session) -> str:
    """生成工单编号 (格式: BX + 年月日 + 序号)"""
    now = datetime.now(BEIJING_TZ)
    date_str = now.strftime("%Y%m%d")
    # 查询当天最大序号
    latest = (
        db.query(RepairOrder)
        .filter(RepairOrder.order_no.like(f"BX{date_str}%"))
        .order_by(RepairOrder.order_no.desc())
        .first()
    )
    if latest:
        seq = int(latest.order_no[-4:]) + 1
    else:
        seq = 1
    return f"BX{date_str}{seq:04d}"


def create_repair_order(
    db: Session,
    user: User,
    title: str,
    description: str,
    category: str,
    location: str,
    urgency: str = "medium",
) -> RepairOrder:
    """创建报修工单"""
    # 验证枚举值
    try:
        category_enum = RepairCategory(category)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效的报修类别: {category}",
        )
    try:
        urgency_enum = RepairUrgency(urgency)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效的紧急程度: {urgency}",
        )

    order_no = _generate_order_no(db)
    order = RepairOrder(
        order_no=order_no,
        user_id=user.id,
        title=title,
        description=description,
        category=category_enum,
        location=location,
        urgency=urgency_enum,
        status=RepairStatus.PENDING,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    logger.info("报修工单创建成功: %s (用户: %s)", order_no, user.username)
    return order


def get_repair_orders(
    db: Session,
    user: Optional[User] = None,
    status_filter: Optional[str] = None,
    category_filter: Optional[str] = None,
    page: int = 1,
    page_size: int = 10,
    is_admin: bool = False,
    assigned_to: Optional[int] = None,
) -> dict:
    """获取报修工单列表"""
    query = db.query(RepairOrder)

    # 非管理员只能看自己的工单
    if not is_admin and user:
        if assigned_to:
            query = query.filter(RepairOrder.assigned_to == assigned_to)
        else:
            query = query.filter(RepairOrder.user_id == user.id)

    # 状态筛选
    if status_filter:
        try:
            status_enum = RepairStatus(status_filter)
            query = query.filter(RepairOrder.status == status_enum)
        except ValueError:
            pass

    # 类别筛选
    if category_filter:
        try:
            category_enum = RepairCategory(category_filter)
            query = query.filter(RepairOrder.category == category_enum)
        except ValueError:
            pass

    total = query.count()
    orders = (
        query.order_by(RepairOrder.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    # 丰富关联信息
    items = []
    for order in orders:
        order_dict = {
            "id": order.id,
            "order_no": order.order_no,
            "user_id": order.user_id,
            "title": order.title,
            "description": order.description,
            "category": order.category.value if order.category else "",
            "location": order.location,
            "urgency": order.urgency.value if order.urgency else "",
            "status": order.status.value if order.status else "",
            "assigned_to": order.assigned_to,
            "feedback": order.feedback,
            "admin_remark": order.admin_remark,
            "created_at": order.created_at.isoformat() if order.created_at else None,
            "updated_at": order.updated_at.isoformat() if order.updated_at else None,
            "resolved_at": order.resolved_at.isoformat() if order.resolved_at else None,
            "user_name": order.user.real_name if order.user else None,
            "assignee_name": order.assignee.real_name if order.assignee else None,
        }
        items.append(order_dict)

    return {
        "total": total,
        "items": items,
        "page": page,
        "page_size": page_size,
    }


def get_repair_order_by_id(db: Session, order_id: int) -> RepairOrder:
    """根据ID获取报修工单"""
    order = db.query(RepairOrder).filter(RepairOrder.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="报修工单不存在",
        )
    return order


def update_repair_order(
    db: Session,
    order_id: int,
    current_user: User,
    status_val: Optional[str] = None,
    assigned_to: Optional[int] = None,
    admin_remark: Optional[str] = None,
) -> RepairOrder:
    """更新报修工单（管理员）"""
    order = get_repair_order_by_id(db, order_id)

    if status_val:
        try:
            new_status = RepairStatus(status_val)
            order.status = new_status
            if new_status == RepairStatus.COMPLETED:
                order.resolved_at = datetime.now(BEIJING_TZ)
            logger.info("工单 %s 状态更新为: %s (操作人: %s)", order.order_no, status_val, current_user.username)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的工单状态: {status_val}",
            )

    if assigned_to is not None:
        # 验证维修人员是否存在
        maintainer = db.query(User).filter(User.id == assigned_to).first()
        if not maintainer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="指派的维修人员不存在",
            )
        order.assigned_to = assigned_to
        if order.status == RepairStatus.PENDING:
            order.status = RepairStatus.ASSIGNED
        logger.info("工单 %s 已指派给: %s (操作人: %s)", order.order_no, maintainer.real_name, current_user.username)

    if admin_remark is not None:
        order.admin_remark = admin_remark

    db.commit()
    db.refresh(order)
    return order


def add_feedback(db: Session, order_id: int, user: User, feedback: str) -> RepairOrder:
    """添加用户反馈"""
    order = get_repair_order_by_id(db, order_id)
    if order.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只能对自己的工单进行反馈",
        )
    order.feedback = feedback
    db.commit()
    db.refresh(order)
    logger.info("用户 %s 对工单 %s 添加了反馈", user.username, order.order_no)
    return order


def cancel_repair_order(db: Session, order_id: int, user: User) -> RepairOrder:
    """取消报修工单"""
    order = get_repair_order_by_id(db, order_id)
    if order.user_id != user.id and user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权取消此工单",
        )
    if order.status in (RepairStatus.COMPLETED, RepairStatus.CANCELLED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该工单已完成或已取消，无法再次取消",
        )
    order.status = RepairStatus.CANCELLED
    db.commit()
    db.refresh(order)
    logger.info("工单 %s 已被 %s 取消", order.order_no, user.username)
    return order


def get_repair_stats(db: Session, user: Optional[User] = None, is_admin: bool = False) -> dict:
    """获取报修统计"""
    def _base_query():
        q = db.query(RepairOrder)
        if not is_admin and user:
            q = q.filter(RepairOrder.user_id == user.id)
        return q

    total = _base_query().count()
    pending = _base_query().filter(RepairOrder.status == RepairStatus.PENDING).count()
    assigned = _base_query().filter(RepairOrder.status == RepairStatus.ASSIGNED).count()
    in_progress = _base_query().filter(RepairOrder.status == RepairStatus.IN_PROGRESS).count()
    completed = _base_query().filter(RepairOrder.status == RepairStatus.COMPLETED).count()

    # 今日工单数
    today = datetime.now(BEIJING_TZ).replace(hour=0, minute=0, second=0, microsecond=0)
    today_count = _base_query().filter(RepairOrder.created_at >= today).count()

    # 分类统计
    category_stats = {}
    for cat in RepairCategory:
        count = _base_query().filter(RepairOrder.category == cat).count()
        if count > 0:
            category_stats[cat.value] = count

    return {
        "total_orders": total,
        "pending_count": pending,  # 待处理仅包含未分配的工单
        "in_progress_count": in_progress + assigned, # 已分配也可以算作处理中
        "completed_count": completed,
        "today_count": today_count,
        "category_stats": category_stats,
    }
