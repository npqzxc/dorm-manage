"""FastAPI 应用入口"""

import logging
import sys

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import APP_TITLE, APP_VERSION, APP_DESCRIPTION
from app.database import init_db, SessionLocal
from app.api.auth import router as auth_router
from app.api.repair import router as repair_router
from app.seed import seed_data

# ========== 日志配置 ==========
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)-25s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

# ========== 创建应用 ==========
app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ========== CORS 中间件 ==========
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== 注册路由 ==========
app.include_router(auth_router)
app.include_router(repair_router)


# ========== 全局异常处理 ==========
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("未处理的异常: %s - %s", type(exc).__name__, str(exc))
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误，请稍后重试"},
    )


# ========== 启动事件 ==========
@app.on_event("startup")
def on_startup():
    logger.info("=" * 60)
    logger.info("  %s v%s 正在启动...", APP_TITLE, APP_VERSION)
    logger.info("=" * 60)

    # 初始化数据库
    init_db()

    # 填充种子数据
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()

    logger.info("应用启动完成，API 文档: http://localhost:8000/docs")


# ========== 健康检查 ==========
@app.get("/api/health", tags=["系统"], summary="健康检查")
def health_check():
    return {"status": "ok", "service": APP_TITLE, "version": APP_VERSION}
