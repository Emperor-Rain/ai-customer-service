"""对话历史API路由"""
from fastapi import APIRouter, HTTPException

from services.history_service import history_service

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("")
async def list_sessions(limit: int = 50, offset: int = 0):
    """获取会话列表"""
    sessions = await history_service.get_sessions(limit=limit, offset=offset)
    return sessions


@router.get("/{session_id}")
async def get_session(session_id: str):
    """获取会话详情"""
    detail = await history_service.get_session_detail(session_id)
    if not detail:
        raise HTTPException(status_code=404, detail="会话不存在")
    return detail


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    """删除会话"""
    success = await history_service.delete_session(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="会话不存在")
    return {"message": "删除成功"}
