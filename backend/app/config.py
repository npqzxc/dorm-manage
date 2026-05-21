"""应用配置模块"""

import os


# 数据库配置
DATABASE_DIR = os.getenv("DATABASE_DIR", "/app/data")
DATABASE_URL = f"sqlite:///{DATABASE_DIR}/dormitory_repair.db"

# JWT 配置
SECRET_KEY = os.getenv("SECRET_KEY", "dormitory-repair-system-secret-key-2024")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 小时

# 应用配置
APP_TITLE = "宿舍报修管理系统"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "宿舍报修登录注册系统 API"

# 时区配置 (北京时间)
TIMEZONE = "Asia/Shanghai"
