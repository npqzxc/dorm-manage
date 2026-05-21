"""报修工单相关 Pydantic Schema"""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class RepairOrderCreate(BaseModel):
    """创建报修工单请求"""
    title: str = Field(..., min_length=2, max_length=100, description="报修标题")
    description: str = Field(..., min_length=5, max_length=2000, description="问题描述")
    category: str = Field(..., description="报修类别")
    location: str = Field(..., min_length=2, max_length=200, description="报修地点")
    urgency: str = Field(default="medium", description="紧急程度")


class RepairOrderUpdate(BaseModel):
    """更新报修工单请求 (管理员)"""
    status: Optional[str] = Field(None, description="工单状态")
    assigned_to: Optional[int] = Field(None, description="指派维修人员ID")
    admin_remark: Optional[str] = Field(None, max_length=500, description="管理员备注")


class RepairOrderFeedback(BaseModel):
    """用户反馈"""
    feedback: str = Field(..., min_length=1, max_length=500, description="用户反馈")


class RepairOrderResponse(BaseModel):
    """报修工单响应"""
    id: int
    order_no: str
    user_id: int
    title: str
    description: str
    category: str
    location: str
    urgency: str
    status: str
    assigned_to: Optional[int] = None
    feedback: Optional[str] = None
    admin_remark: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None
    # 关联信息
    user_name: Optional[str] = None
    assignee_name: Optional[str] = None

    model_config = {"from_attributes": True}


class RepairOrderListResponse(BaseModel):
    """报修工单列表响应"""
    total: int
    items: List[RepairOrderResponse]
    page: int
    page_size: int


class RepairStatsResponse(BaseModel):
    """报修统计响应"""
    total_orders: int = 0
    pending_count: int = 0
    in_progress_count: int = 0
    completed_count: int = 0
    today_count: int = 0
    category_stats: dict = {}
