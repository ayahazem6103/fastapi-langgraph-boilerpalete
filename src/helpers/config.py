from pydantic_settings import BaseSettings
from pydantic import SecretStr
from typing import List

class Settings(BaseSettings):
    EXAMPLE_ARG0: str = ""
    EXAMPLE_ARG1: SecretStr = SecretStr("")
    EXAMPLE_ARG3: int = 0
    EXAMPLE_ARG4: str = ""
    CORS_ORIGINS: str = ""
    
    class Config:
        env_file = ".env"

    
def get_settings() -> Settings:
    return Settings()