from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    DATABASE_URL: str  # 必填，从 .env 读取，不在源码中保留默认密码
    JWT_SECRET_KEY: str
    JWT_EXPIRE_HOURS: int
    JWT_ALGORITHM: str

    MCP_HOST: str="127.0.0.1"
    MCP_PORT: int=8001
    MCP_PATH: str="/mcp"

    LLM_API_KEY: str
    LLM_BASE_URL: str = "https://maas.qianwenaiapi.com/compatible-mode/v1"
    LLM_MODEL_NAME: str="qwen3.8-flash"
    LLM_TEMPERATURE: float=0.3


    model_config=SettingsConfigDict(
        env_file=BASE_DIR/".env",
        env_file_encoding="utf-8",
        extra = "ignore"  # 加上这句，以后哪怕 .env 里再多出别的变量，也不会报错了
    )

settings = Settings()
