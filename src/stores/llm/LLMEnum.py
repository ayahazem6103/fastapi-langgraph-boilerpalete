from enum import Enum

class LLMEnum(Enum):
    GOOGLE_GEMINI = "google_gemini"
    OPEN_AI = "openai"
    OLLAMA_CLOUD = "ollama_cloud"
    # MOONSHOT_KIMI = "moonshot_kimi"
    
class OllamaCloudEnums(Enum):
    URL = "https://ollama.com"
    
    
class MessageTypeEnum(Enum):
    USER = "USER"
    AI = "AI"
    SYSTEM = "SYSTEM"
    TOOL = "TOOL"


class OpenAIModelEnums(Enum):
    pass


class GoogleGeminiModelEnums(Enum):
    GEMINI_2_5_FLASH = "gemini-2.5-flash"
    GEMINI_2_5_FLASH_LITE = "gemini-2.5-flash-lite"
    GEMINI_2_5_FLASH_LITE_PREVIEW = "gemini-2.5-flash-lite-preview-09-2025"
    GEMINI_2_0_FLASH = "gemini-2.0-flash"
    GEMINI_2_0_FLASH_LITE = "gemini-2.0-flash-lite"
    GEMINI_EMBEDDING_001 = "gemini-embedding-001"


class OllamaCloudModelEnums(Enum):
    KIMI_K2_THINKING_CLOUD = "kimi-k2-thinking:cloud"
    GPT_OSS_20B_CLOUD = "gpt-oss:20b-cloud"
    GPT_OSS_120B_CLOUD = "gpt-oss:120b-cloud"
    DEEPSEEK_V3_1_671B_CLOUD = "deepseek-v3.1:671b-cloud"
    QWEN3_CODER_480B_CLOUD = "qwen3-coder:480b-cloud"

    