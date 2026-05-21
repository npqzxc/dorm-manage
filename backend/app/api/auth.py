"""认证相关 API 路由"""

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import (
    UserRegister, UserLogin, UserResponse, UserUpdate, TokenResponse,
    AdminUserCreate, AdminUserUpdate,
)
from app.services.auth_service import (
    register_user, authenticate_user, create_access_token,
    get_current_user, require_admin, hash_password,
)
from app.models.user import User, UserRole

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["认证管理"])


@router.post("/register", response_model=UserResponse, summary="用户注册")
def api_register(data: UserRegister, db: Session = Depends(get_db)):
    """学生用户注册"""
    try:
        user = register_user(
            db=db,
            username=data.username,
            password=data.password,
            real_name=data.real_name,
            role=UserRole.STUDENT,
            dorm_building=data.dorm_building,
            dorm_room=data.dorm_room,
            phone=data.phone,
        )
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error("注册失败: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="注册失败，请稍后重试",
        )


@router.post("/login", response_model=TokenResponse, summary="用户登录")
def api_login(data: UserLogin, db: Session = Depends(get_db)):
    """用户登录获取 Token"""
    try:
        user = authenticate_user(db, data.username, data.password)
        token = create_access_token(user.id, user.username, user.role.value)
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(user),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("登录失败: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="登录失败，请稍后重试",
        )


@router.get("/me", response_model=UserResponse, summary="获取当前用户信息")
def api_get_me(current_user: User = Depends(get_current_user)):
    """获取当前登录用户信息"""
    return current_user


@router.put("/me", response_model=UserResponse, summary="更新个人信息")
def api_update_me(
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """更新当前用户个人信息"""
    try:
        if data.real_name is not None:
            current_user.real_name = data.real_name
        if data.dorm_building is not None:
            current_user.dorm_building = data.dorm_building
        if data.dorm_room is not None:
            current_user.dorm_room = data.dorm_room
        if data.phone is not None:
            current_user.phone = data.phone
        db.commit()
        db.refresh(current_user)
        logger.info("用户 %s 更新了个人信息", current_user.username)
        return current_user
    except Exception as e:
        logger.error("更新个人信息失败: %s", str(e))
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新失败，请稍后重试",
        )


@router.get("/users", response_model=List[UserResponse], summary="获取用户列表 (管理员)")
def api_get_users(
    role: str = None,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """管理员获取用户列表"""
    query = db.query(User)
    if role:
        try:
            role_enum = UserRole(role)
            query = query.filter(User.role == role_enum)
        except ValueError:
            pass
    users = query.order_by(User.created_at.desc()).all()
    return users


@router.post("/users", response_model=UserResponse, summary="新增用户 (管理员)")
def api_create_user(
    data: AdminUserCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """管理员新增用户"""
    try:
        role_enum = UserRole(data.role)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效的角色: {data.role}",
        )
    user = register_user(
        db=db,
        username=data.username,
        password=data.password,
        real_name=data.real_name,
        role=role_enum,
        dorm_building=data.dorm_building,
        dorm_room=data.dorm_room,
        phone=data.phone,
    )
    logger.info("管理员 %s 创建了用户: %s (角色: %s)", admin.username, data.username, data.role)
    return user


@router.put("/users/{user_id}", response_model=UserResponse, summary="编辑用户 (管理员)")
def api_update_user(
    user_id: int,
    data: AdminUserUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """管理员编辑用户信息"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    try:
        if data.real_name is not None:
            user.real_name = data.real_name
        if data.role is not None:
            try:
                user.role = UserRole(data.role)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"无效的角色: {data.role}",
                )
        if data.dorm_building is not None:
            user.dorm_building = data.dorm_building
        if data.dorm_room is not None:
            user.dorm_room = data.dorm_room
        if data.phone is not None:
            user.phone = data.phone
        if data.password is not None:
            user.password_hash = hash_password(data.password)
        db.commit()
        db.refresh(user)
        logger.info("管理员 %s 编辑了用户: %s", admin.username, user.username)
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error("编辑用户失败: %s", str(e))
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="编辑用户失败",
        )


@router.delete("/users/{user_id}", summary="删除用户 (管理员)")
def api_delete_user(
    user_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """管理员删除用户"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    if user.id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己的账户",
        )
    try:
        username = user.username
        db.delete(user)
        db.commit()
        logger.info("管理员 %s 删除了用户: %s", admin.username, username)
        return {"detail": f"用户 {username} 已删除"}
    except Exception as e:
        logger.error("删除用户失败: %s", str(e))
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除用户失败，该用户可能有关联的报修工单",
        )
