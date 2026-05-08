"""聊天API路由"""
from fastapi import APIRouter
from sse_starlette.sse import EventSourceResponse
import json

from models.schemas import ChatRequest
from services.chat_service import chat_service

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("")
async def chat(req: ChatRequest):
    """流式聊天接口（SSE）"""

    async def event_generator():
        async for chunk in chat_service.chat_stream(req):
            data = json.dumps(chunk, ensure_ascii=False)
            yield {"data": data}

    return EventSourceResponse(event_generator())
