import re
from pydantic import SecretStr
from typing import Optional
from pydantic import BaseModel
from .LLMEnum import LLMEnum
from .providers import OpenAIProvider, GoogleGeminiProvider, OllamaCloudProvider
from .LLMInterface import LLMInterface

class LLMProviderConfig(BaseModel):
    api_key: SecretStr
    default_temperature: float
    default_max_input_tokens: int 
    default_max_output_tokens: int 

class LLMProviderFactory:
    def __init__(self, config: dict):
        self.config = LLMProviderConfig(**config)
        return
    
    def create(self, provider_name) -> LLMInterface:
        if provider_name==LLMEnum.OPEN_AI.value:
            return OpenAIProvider(
                api_key=self.config.api_key, 
                default_temperature=self.config.default_temperature,
                default_max_input_tokens=self.config.default_max_input_tokens,
                default_max_output_tokens=self.config.default_max_output_tokens
            )
            
        elif provider_name==LLMEnum.GOOGLE_GEMINI.value:
            return GoogleGeminiProvider(
                api_key=self.config.api_key, 
                default_temperature=self.config.default_temperature,
                default_max_input_tokens=self.config.default_max_input_tokens,
                default_max_output_tokens=self.config.default_max_output_tokens
            )
            
        elif provider_name==LLMEnum.OLLAMA_CLOUD.value:
            return OllamaCloudProvider(
                api_key=self.config.api_key, 
                default_temperature=self.config.default_temperature,
                default_max_input_tokens=self.config.default_max_input_tokens,
                default_max_output_tokens=self.config.default_max_output_tokens
            )
        return OllamaCloudProvider(
            api_key=self.config.api_key, 
            default_temperature=self.config.default_temperature,
            default_max_input_tokens=self.config.default_max_input_tokens,
            default_max_output_tokens=self.config.default_max_output_tokens
        )