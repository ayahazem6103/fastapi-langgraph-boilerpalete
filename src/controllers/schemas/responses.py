from pydantic import BaseModel, ValidationInfo, field_validator
from typing import Any, TypedDict, Literal

class HTTPRespMsg(BaseModel):
    success: bool
    message: dict
    data: Any = None
    
    @field_validator("message")
    def check_fp(cls, v, info : ValidationInfo):
        ar_message = v.get("ar", "")
        en_message = v.get("en", "")
        if not ar_message or not en_message:
            raise ValueError("Both 'ar' and 'en' messages must be provided.")
        return v
    
    
    
class WSRespMsg(TypedDict):
    success: bool
    message: dict
    data: Any
    
    
class ChatRply(BaseModel):
    chat_id: str
    streaming: bool
    msg_reply: str | None
    msg_type: Literal["TEXT", "AUDIO"]