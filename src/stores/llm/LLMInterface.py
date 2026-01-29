from langchain_core.tools import BaseTool
from langchain_core.messages import AnyMessage, ToolCall
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, AsyncGenerator, TypeVar, Type, TypedDict
from pydantic import BaseModel
from .LLMEnum import MessageSender

T = TypeVar("T", bound=BaseModel)

class Response(TypedDict):
    content: str
    reasoning_content: str
    
    
class LLMInterface(ABC):
    @abstractmethod
    def set_generation_model_id(self, model_id: str) -> Optional[bool]:
        pass
    
    @abstractmethod
    def set_embedding_model_id(self, model_id: str, embedding_size: int):
        pass
    
    @abstractmethod
    def construct_prompt(self, prompt:str, role: MessageSender) -> AnyMessage:
        pass
    
    @abstractmethod
    def bind_tools(self, tools: List[BaseTool]) -> bool:
        pass

    @abstractmethod
    async def generate_text(
        self, input: str | List[AnyMessage] | AnyMessage, role: MessageSender = MessageSender.USER, history:List[AnyMessage]=[], 
        max_output_tokens: int = 2000, temperature:float = 0) -> Optional[str] | Response:
        pass
    
    @abstractmethod
    async def stream_generate_text(
        self, input: str | List[AnyMessage] | AnyMessage, role: MessageSender = MessageSender.USER, history:List[AnyMessage]=[],
        max_output_tokens: int = 2000, temperature:float = 0
    ) -> AsyncGenerator[Any]:
        yield 


    @abstractmethod
    async def generate_structured_output(
        self, input: str | List[AnyMessage] | AnyMessage, structure: Type[T], role: MessageSender = MessageSender.USER,
        history:List[AnyMessage]=[], max_output_tokens: int = 2000, temperature:float = 0) -> Optional[T]:
        pass
    
    @abstractmethod
    async def stream_generate_structured_output(
        self, input: str | List[AnyMessage] | AnyMessage, structure: Type[T], role: MessageSender = MessageSender.USER,
        history:List[AnyMessage]=[], max_output_tokens: int = 2000, temperature:float = 0) -> AsyncGenerator[Any | None]:
        yield None
    
    @abstractmethod
    async def embbede_text(self, text: str, document_type: Optional[str] = None) -> None | list:
        pass
    
    
    @abstractmethod
    async def generate_tool_calls(
        self, input: str | List[AnyMessage] | AnyMessage, tools : List[BaseTool],
        role: MessageSender = MessageSender.USER, history: List[AnyMessage] = []
    ) -> List[ToolCall]:
        pass