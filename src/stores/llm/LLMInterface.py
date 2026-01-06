from abc import ABC, abstractmethod
from typing import Dict, List, Optional, AsyncGenerator, TypeVar, Type, TypedDict
from pydantic import BaseModel
from langchain_core.messages import BaseMessage, AnyMessage
from .LLMEnum import MessageTypeEnum

T = TypeVar("T", bound=BaseModel)

class Response(TypedDict):
    content: str
    reasoning_content: str
    
    
class LLMInterface(ABC):
    
    @abstractmethod
    def set_chat_model_id(self, model_id: str) -> Optional[bool]:
        pass
    
    @abstractmethod
    def set_embedding_model_id(self, model_id: str, embedding_size: int):
        pass

    @abstractmethod
    async def generate_text(
        self, input_prompt: str, role: str = MessageTypeEnum.USER.value, history:List[AnyMessage]=[], 
        max_output_tokens: int = 2000, temperature:float = 0) -> Optional[str] | Response:
        pass
    
    @abstractmethod
    

    async def stream_generate_text(
        self, input_prompt: str, role: str = MessageTypeEnum.USER.value, history:List[AnyMessage]=[],
        max_output_tokens: int = 2000, temperature:float = 0
    ) -> AsyncGenerator[tuple[str, str], None]:
        yield "", ""


    @abstractmethod
    def construct_prompt(self, prompt:str, role: str) -> AnyMessage:
        pass
    
    @abstractmethod
    async def with_structed_output(
        self, input_prompt: str | List[AnyMessage] | AnyMessage, structure: Type[T], role: str = MessageTypeEnum.USER.value,
        history:List[AnyMessage]=[], max_output_tokens: int = 2000, temperature:float = 0) -> Optional[T]:
        pass
    
    @abstractmethod
    async def embbede_text(self, text: str, document_type: Optional[str] = None) -> None | list:
        pass