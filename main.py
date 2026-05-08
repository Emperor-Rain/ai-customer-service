"""AI智能客服系统 - FastAPI入口"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from config import settings
from models.llm_client import llm_client
from services.history_service import history_service
from routers import chat, prompts, history

# 日志配置
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动
    logger.info("🚀 AI智能客服系统启动中...")
    await history_service.init_db()
    logger.info(f"📦 可用模型: {[m['id'] for m in settings.available_models]}")
    logger.info(f"🌐 服务地址: http://{settings.HOST}:{settings.PORT}")
    yield
    # 关闭
    await llm_client.close()
    logger.info("👋 服务已关闭")


app = FastAPI(
    title="AI智能客服系统",
    description="多模型AI智能客服，支持DeepSeek/智谱GLM/通义千问",
    version="1.0.0",
    lifespan=lifespan,
)

# 注册API路由
app.include_router(chat.router)
app.include_router(prompts.router)
app.include_router(history.router)


# 模型列表接口
@app.get("/api/models")
async def list_models():
    """获取可用模型列表"""
    return settings.available_models


# 静态文件和前端页面
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def index():
    """主页"""
    return FileResponse("static/index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=True)
