"""配置管理 - 从.env文件加载API密钥和运行参数"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """应用配置"""

    # DeepSeek
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

    # 智谱GLM
    ZHIPU_API_KEY: str = os.getenv("ZHIPU_API_KEY", "")
    ZHIPU_BASE_URL: str = os.getenv("ZHIPU_BASE_URL", "https://open.bigmodel.cn/api/paas/v4")

    # 通义千问
    QWEN_API_KEY: str = os.getenv("QWEN_API_KEY", "")
    QWEN_BASE_URL: str = os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")

    # 默认模型
    DEFAULT_MODEL: str = os.getenv("DEFAULT_MODEL", "deepseek-chat")

    # 数据库
    DB_PATH: str = os.getenv("DB_PATH", "data/chat.db")

    # 服务器
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))

    @property
    def model_configs(self) -> dict:
        """所有可用模型的配置映射"""
        configs = {}
        if self.DEEPSEEK_API_KEY:
            configs["deepseek-chat"] = {
                "api_key": self.DEEPSEEK_API_KEY,
                "base_url": self.DEEPSEEK_BASE_URL,
                "model": "deepseek-chat",
                "name": "DeepSeek Chat",
            }
        if self.ZHIPU_API_KEY:
            configs["glm-4-flash"] = {
                "api_key": self.ZHIPU_API_KEY,
                "base_url": self.ZHIPU_BASE_URL,
                "model": "glm-4-flash",
                "name": "智谱GLM-4-Flash",
            }
        if self.QWEN_API_KEY:
            configs["qwen-turbo"] = {
                "api_key": self.QWEN_API_KEY,
                "base_url": self.QWEN_BASE_URL,
                "model": "qwen-turbo",
                "name": "通义千问 Turbo",
            }
        return configs

    @property
    def available_models(self) -> list:
        """可用模型列表"""
        return [
            {"id": k, "name": v["name"]} for k, v in self.model_configs.items()
        ]


settings = Settings()
