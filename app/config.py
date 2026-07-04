from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Personal Task Assistant"
    app_host: str = "0.0.0.0"
    app_port: int = 8080
    app_timezone: str = "Asia/Bangkok"

    database_url: str
    redis_url: str = "redis://redis:6379/0"
    integration_shared_secret: str = "change-me"

    llm_provider: str = "openai"
    openai_api_key: str | None = None
    openai_model: str = "gpt-5-mini"
    ollama_base_url: str = "http://ollama:11434/v1"
    ollama_model: str = "llama3.2"

    morning_brief_hour: int = 8
    evening_summary_hour: int = 17

    line_channel_secret: str | None = None
    line_channel_access_token: str | None = None
    line_default_to: str | None = None


settings = Settings()
