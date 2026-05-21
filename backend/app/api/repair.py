"""报修工单 API 路由"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.repair import (
    RepairOrderCreate, RepairOrderUpdate, RepairOrderFeedback,
    RepairOrderResponse, RepairOrderListResponse, RepairStatsResponse,
)
from app.services.auth_service import get_current_user, require_admin, require_maintainer_or_admin
from app.services.repair_service import (
    create_repair_order, get_repair_orders, get_repair_order_by_id,
    update_repair_order, add_feedback, cancel_repair_order, get_repair_stats,
)
from app.models.user import User, UserRole

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/repairs", tags=["报修管理"])


@router.post("", response_model=RepairOrderResponse, summary="提交报修工单")
def api_create_repair(
    data: RepairOrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """学生提交报修工单"""
    order = create_repair_order(
        db=db,
        user=current_user,
        title=data.title,
        description=data.description,
        category=data.category,
        location=data.location,
        urgency=data.urgency,
    )
    # 构建响应
    return _build_order_response(order)


@router.get("", response_model=RepairOrderListResponse, summary="获取报修工单列表")
def api_get_repairs(
    status: Optional[str] = Query(None, description="状态筛选"),
    category: Optional[str] = Query(None, description="类别筛选"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=50, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取报修工单列表（学生只能看自己的，管理员可看全部）"""
    is_admin = current_user.role == UserRole.ADMIN

    # 维修人员看分配给自己的工单
    assigned_to = None
    if current_user.role == UserRole.MAINTAINER:
        assigned_to = current_user.id

    result = get_repair_orders(
        db=db,
        user=current_user,
        status_filter=status,
        category_filter=category,
        page=page,
        page_size=page_size,
        is_admin=is_admin,
        assigned_to=assigned_to,
    )
    return result


@router.get("/stats", response_model=RepairStatsResponse, summary="获取报修统计")
def api_get_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取报修统计数据"""
    is_admin = current_user.role in (UserRole.ADMIN, UserRole.MAINTAINER)
    stats = get_repair_stats(db=db, user=current_user, is_admin=is_admin)
    return stats


@router.get("/{order_id}", response_model=RepairOrderResponse, summary="获取工单详情")
def api_get_repair_detail(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取报修工单详情"""
    order = get_repair_order_by_id(db, order_id)
    # 权限检查：学生只能看自己的
    if current_user.role == UserRole.STUDENT and order.user_id != current_user.id:
        from fastapi import HTTPException, status as http_status
        raise HTTPException(
            status_code=http_status.HTTP_403_FORBIDDEN,
            detail="无权查看此工单",
        )
    return _build_order_response(order)


@router.put("/{order_id}", response_model=RepairOrderResponse, summary="更新工单 (管理员)")
def api_update_repair(
    order_id: int,
    data: RepairOrderUpdate,
    current_user: User = Depends(require_maintainer_or_admin),
    db: Session = Depends(get_db),
):
    """管理员/维修人员更新工单状态"""
    order = update_repair_order(
        db=db,
        order_id=order_id,
        current_user=current_user,
        status_val=data.status,
        assigned_to=data.assigned_to,
        admin_remark=data.admin_remark,
    )
    return _build_order_response(order)


@router.post("/{order_id}/feedback", response_model=RepairOrderResponse, summary="提交反馈")
def api_add_feedback(
    order_id: int,
    data: RepairOrderFeedback,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """用户对已完成工单提交反馈"""
    order = add_feedback(db, order_id, current_user, data.feedback)
    return _build_order_response(order)


@router.post("/{order_id}/cancel", response_model=RepairOrderResponse, summary="取消工单")
def api_cancel_repair(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """取消报修工单"""
    order = cancel_repair_order(db, order_id, current_user)
    return _build_order_response(order)


def _build_order_response(order) -> dict:
    """构建工单响应数据"""
    return {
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
        "created_at": order.created_at,
        "updated_at": order.updated_at,
        "resolved_at": order.resolved_at,
        "user_name": order.user.real_name if order.user else None,
        "assignee_name": order.assignee.real_name if order.assignee else None,
    }
