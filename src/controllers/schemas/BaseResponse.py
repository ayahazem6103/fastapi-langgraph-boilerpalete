from pydantic import BaseModel, ValidationInfo, field_validator
from typing import Any

class BaseResponse(BaseModel):
    success: bool
    message: dict
    result: Any = None
    
    @field_validator("message")
    def check_fp(cls, v, info : ValidationInfo):
        ar_message = v.get("ar", "")
        en_message = v.get("en", "")
        if not ar_message or not en_message:
            raise ValueError("Both 'ar' and 'en' messages must be provided.")
        return v
    