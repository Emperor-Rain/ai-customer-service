"""对话核心逻辑服务"""
import uuid
from typing import AsyncGenerator

from models.llm_client import llm_client
from models.schemas import ChatRequest
from services.history_service import history_service
from services.prompt_service import prompt_service


class ChatService:
    """对话核心逻辑"""

    async def chat_stream(self, req: ChatRequest) -> AsyncGenerator[dict, None]:
        """
        流式对话

        Yields:
            {"session_id": str, "content": str, "done": bool}
        """
        # 确定/创建会话
        session_id = req.session_id
        is_new_session = False
        if not session_id:
            session_id = str(uuid.uuid4())[:12]
            is_new_session = True

        # 获取历史消息
        if not is_new_session:
            history_msgs = await history_service.get_session_messages(session_id)
            messages = [{"role": m.role, "content": m.content} for m in history_msgs]
        else:
            messages = []

        # 构建系统提示词
        system_prompt = "你是一个专业的AI智能客服，友好、耐心、专业地回答用户问题。"
        if req.prompt_template_id:
            tpl = await prompt_service.get_by_id(req.prompt_template_id)
            if tpl:
                system_prompt = tpl.system_prompt

        # 确保系统提示词在开头
        if messages and messages[0]["role"] == "system":
            messages[0]["content"] = system_prompt
        else:
            messages.insert(0, {"role": "system", "content": system_prompt})

        # 添加用户消息
        messages.append({"role": "user", "content": req.message})

        # 保存用户消息到数据库
        if is_new_session:
            title = req.message[:30] + ("..." if len(req.message) > 30 else "")
            await history_service.create_session(
                session_id=session_id,
                title=title,
                model_id=req.model_id or "deepseek-chat",
                prompt_template_id=req.prompt_template_id,
            )
        await history_service.add_message(session_id, "user", req.message)

        # 流式调用大模型
        full_response = ""
        async for chunk in llm_client.chat_stream(
            messages=messages,
            model_id=req.model_id,
            temperature=req.temperature,
            max_tokens=req.max_tokens,
        ):
            full_response += chunk
            yield {"session_id": session_id, "content": chunk, "done": False}

        # 保存助手回复
        await history_service.add_message(session_id, "assistant", full_response)

        # 完成信号
        yield {"session_id": session_id, "content": "", "done": True}


# 全局单例
chat_service = ChatService()
