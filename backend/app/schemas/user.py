"""用户相关 Pydantic Schema"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator
import re


class UserRegister(BaseModel):
    """用户注册请求"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=100, description="密码")
    confirm_password: str = Field(..., description="确认密码")
    real_name: str = Field(..., min_length=2, max_length=50, description="真实姓名")
    dorm_building: Optional[str] = Field(None, max_length=50, description="宿舍楼栋")
    dorm_room: Optional[str] = Field(None, max_length=20, description="宿舍房间号")
    phone: Optional[str] = Field(None, max_length=20, description="联系电话")

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError("用户名只能包含字母、数字和下划线")
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v and not re.match(r'^1[3-9]\d{9}$', v):
            raise ValueError("请输入有效的手机号码")
        return v

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("两次输入的密码不一致")
        return v


class UserLogin(BaseModel):
    """用户登录请求"""
    username: str = Field(..., min_length=1, description="用户名")
    password: str = Field(..., min_length=1, description="密码")


class UserResponse(BaseModel):
    """用户信息响应"""
    id: int
    username: str
    real_name: str
    role: str
    dorm_building: Optional[str] = None
    dorm_room: Optional[str] = None
    phone: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    """用户信息更新请求"""
    real_name: Optional[str] = Field(None, min_length=2, max_length=50)
    dorm_building: Optional[str] = Field(None, max_length=50)
    dorm_room: Optional[str] = Field(None, max_length=20)
    phone: Optional[str] = Field(None, max_length=20)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v and not re.match(r'^1[3-9]\d{9}$', v):
            raise ValueError("请输入有效的手机号码")
        return v


class AdminUserCreate(BaseModel):
    """管理员创建用户请求"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=100, description="密码")
    real_name: str = Field(..., min_length=2, max_length=50, description="真实姓名")
    role: str = Field("student", description="角色: student/maintainer/admin")
    dorm_building: Optional[str] = Field(None, max_length=50)
    dorm_room: Optional[str] = Field(None, max_length=20)
    phone: Optional[str] = Field(None, max_length=20)

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError("用户名只能包含字母、数字和下划线")
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v and not re.match(r'^1[3-9]\d{9}$', v):
            raise ValueError("请输入有效的手机号码")
        return v


class AdminUserUpdate(BaseModel):
    """管理员编辑用户请求"""
    real_name: Optional[str] = Field(None, min_length=2, max_length=50)
    role: Optional[str] = Field(None, description="角色: student/maintainer/admin")
    dorm_building: Optional[str] = Field(None, max_length=50)
    dorm_room: Optional[str] = Field(None, max_length=20)
    phone: Optional[str] = Field(None, max_length=20)
    password: Optional[str] = Field(None, min_length=6, max_length=100, description="新密码(可选)")

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v and not re.match(r'^1[3-9]\d{9}$', v):
            raise ValueError("请输入有效的手机号码")
        return v


class TokenResponse(BaseModel):
    """登录 Token 响应"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
