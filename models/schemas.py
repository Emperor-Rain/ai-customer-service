"""数据模型定义"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict


# ========= 聊天相关 =========
class _BaseModel(BaseModel):
    model_config = ConfigDict(protected_namespaces=())


class ChatMessage(_BaseModel):
    """单条聊天消息"""
    role: str = Field(..., description="角色: user/assistant/system")
    content: str = Field(..., description="消息内容")
    timestamp: Optional[datetime] = None


class ChatRequest(_BaseModel):
    """聊天请求"""
    message: str = Field(..., description="用户消息", min_length=1)
    session_id: Optional[str] = Field(None, description="会话ID，为空则新建会话")
    model_id: Optional[str] = Field(None, description="模型ID")
    prompt_template_id: Optional[str] = Field(None, description="Prompt模板ID")
    temperature: float = Field(0.7, ge=0, le=2, description="生成温度")
    max_tokens: int = Field(2048, ge=1, le=8192, description="最大token数")


class ChatResponseChunk(_BaseModel):
    """流式响应片段"""
    session_id: str
    content: str
    done: bool = False


# ========= 会话相关 =========
class SessionInfo(_BaseModel):
    """会话信息"""
    id: str
    title: str
    model_id: str
    prompt_template_id: Optional[str] = None
    message_count: int = 0
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class SessionDetail(SessionInfo):
    """会话详情（含消息列表）"""
    messages: List[ChatMessage] = []


# ========= Prompt模板相关 =========
class PromptTemplate(_BaseModel):
    """Prompt模板"""
    id: str = Field(..., description="模板ID")
    name: str = Field(..., description="模板名称")
    description: str = Field("", description="模板描述")
    system_prompt: str = Field(..., description="系统提示词")
    variables: List[str] = Field(default_factory=list, description="模板变量列表")
    category: str = Field("custom", description="模板分类: preset/custom")


class PromptTemplateCreate(_BaseModel):
    """创建Prompt模板"""
    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field("", max_length=500)
    system_prompt: str = Field(..., min_length=1)
    variables: List[str] = Field(default_factory=list)


class PromptTemplateUpdate(_BaseModel):
    """更新Prompt模板"""
    name: Optional[str] = None
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    variables: Optional[List[str]] = None


# ========= 模型信息 =========
class ModelInfo(_BaseModel):
    """可用模型信息"""
    id: str
    name: str
