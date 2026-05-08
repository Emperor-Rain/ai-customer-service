"""Prompt模板API路由"""
from fastapi import APIRouter, HTTPException

from models.schemas import PromptTemplateCreate, PromptTemplateUpdate
from services.prompt_service import prompt_service

router = APIRouter(prefix="/api/prompts", tags=["prompts"])


@router.get("")
async def list_prompts():
    """获取所有Prompt模板"""
    templates = await prompt_service.get_all()
    return templates


@router.get("/{template_id}")
async def get_prompt(template_id: str):
    """获取单个Prompt模板"""
    tpl = await prompt_service.get_by_id(template_id)
    if not tpl:
        raise HTTPException(status_code=404, detail="模板不存在")
    return tpl


@router.post("")
async def create_prompt(req: PromptTemplateCreate):
    """创建自定义Prompt模板"""
    tpl = await prompt_service.create(req)
    return tpl


@router.put("/{template_id}")
async def update_prompt(template_id: str, req: PromptTemplateUpdate):
    """更新自定义Prompt模板"""
    tpl = await prompt_service.update(template_id, req)
    if not tpl:
        raise HTTPException(status_code=404, detail="模板不存在或为预置模板")
    return tpl


@router.delete("/{template_id}")
async def delete_prompt(template_id: str):
    """删除自定义Prompt模板"""
    success = await prompt_service.delete(template_id)
    if not success:
        raise HTTPException(status_code=400, detail="无法删除：模板不存在或为预置模板")
    return {"message": "删除成功"}
