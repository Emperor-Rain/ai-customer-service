"""Prompt模板管理服务"""
import json
import os
import uuid
from pathlib import Path
from typing import Optional

from models.schemas import PromptTemplate, PromptTemplateCreate, PromptTemplateUpdate

TEMPLATES_DIR = Path(__file__).parent.parent / "data" / "prompts"
CUSTOM_TEMPLATES_FILE = TEMPLATES_DIR / "custom_templates.json"


class PromptService:
    """Prompt模板管理"""

    def __init__(self):
        self._preset_templates: dict = {}
        self._custom_templates: dict = {}
        self._loaded = False

    async def _ensure_loaded(self):
        """确保模板数据已加载"""
        if not self._loaded:
            await self._load_presets()
            await self._load_custom()
            self._loaded = True

    async def _load_presets(self):
        """加载预置模板"""
        if not TEMPLATES_DIR.exists():
            return
        for f in TEMPLATES_DIR.glob("*.json"):
            if f.name == "custom_templates.json":
                continue
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                data.setdefault("category", "preset")
                tpl = PromptTemplate(**data)
                self._preset_templates[tpl.id] = tpl
            except Exception as e:
                print(f"加载预置模板 {f.name} 失败: {e}")

    async def _load_custom(self):
        """加载自定义模板"""
        if CUSTOM_TEMPLATES_FILE.exists():
            try:
                data = json.loads(CUSTOM_TEMPLATES_FILE.read_text(encoding="utf-8"))
                for item in data:
                    tpl = PromptTemplate(**item, category="custom")
                    self._custom_templates[tpl.id] = tpl
            except Exception as e:
                print(f"加载自定义模板失败: {e}")

    async def _save_custom(self):
        """保存自定义模板到文件"""
        CUSTOM_TEMPLATES_FILE.parent.mkdir(parents=True, exist_ok=True)
        data = [tpl.model_dump() for tpl in self._custom_templates.values()]
        CUSTOM_TEMPLATES_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    async def get_all(self) -> list[PromptTemplate]:
        """获取所有模板"""
        await self._ensure_loaded()
        return list(self._preset_templates.values()) + list(self._custom_templates.values())

    async def get_by_id(self, template_id: str) -> Optional[PromptTemplate]:
        """根据ID获取模板"""
        await self._ensure_loaded()
        return self._preset_templates.get(template_id) or self._custom_templates.get(template_id)

    async def create(self, req: PromptTemplateCreate) -> PromptTemplate:
        """创建自定义模板"""
        await self._ensure_loaded()
        tpl = PromptTemplate(
            id=str(uuid.uuid4())[:8],
            name=req.name,
            description=req.description,
            system_prompt=req.system_prompt,
            variables=req.variables,
            category="custom",
        )
        self._custom_templates[tpl.id] = tpl
        await self._save_custom()
        return tpl

    async def update(self, template_id: str, req: PromptTemplateUpdate) -> Optional[PromptTemplate]:
        """更新自定义模板"""
        await self._ensure_loaded()
        tpl = self._custom_templates.get(template_id)
        if not tpl:
            return None
        if req.name is not None:
            tpl.name = req.name
        if req.description is not None:
            tpl.description = req.description
        if req.system_prompt is not None:
            tpl.system_prompt = req.system_prompt
        if req.variables is not None:
            tpl.variables = req.variables
        await self._save_custom()
        return tpl

    async def delete(self, template_id: str) -> bool:
        """删除自定义模板（预置模板不可删除）"""
        await self._ensure_loaded()
        if template_id in self._preset_templates:
            return False
        if template_id not in self._custom_templates:
            return False
        del self._custom_templates[template_id]
        await self._save_custom()
        return True

    def apply_variables(self, system_prompt: str, variables: dict[str, str]) -> str:
        """替换模板变量"""
        for key, value in variables.items():
            system_prompt = system_prompt.replace(f"{{{{{key}}}}}", value)
        return system_prompt


# 全局单例
prompt_service = PromptService()
