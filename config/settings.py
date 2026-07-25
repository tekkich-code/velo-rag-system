from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Настройки приложения, загружаемые из переменных окружения."""
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    API_ID: int
    API_HASH: str
    PHONE_NUMBER: str
    TARGET_CHANNELS: str = "poehali" # По умолчанию строка с одним или несколькими каналами
    MESSAGE_LIMIT: int = 20
    BOT_TOKEN: str # Новая переменная для токена бота
    GROQ_API_KEY: str
    DATABASE_URL: str
    TELEGRAM_SESSION: str
settings = Settings()
