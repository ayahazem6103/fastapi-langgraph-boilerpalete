from langchain_core.messages import HumanMessage, SystemMessage, AIMessage ,BaseMessage, ToolMessage, AnyMessage
from typing import AsyncGenerator, List, Optional, Type, cast, TypeVar
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from loguru import logger
from pydantic import SecretStr
from ..LLMInterface import LLMInterface, Response
from ..LLMEnum import MessageTypeEnum 
from pydantic import BaseModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

T = TypeVar("T", bound=BaseModel)

class OpenAIProvider(LLMInterface):
    
    def __init__(
        self, 
        api_key: SecretStr, 
        default_temperature: float = 0,
        default_max_input_tokens: int = 3000,
        default_max_output_tokens: int = 1000,
    ):
        self.api_key = api_key
        self.default_temperature = default_temperature
        self.default_max_input_tokens = default_max_input_tokens
        self.default_max_output_tokens = default_max_output_tokens
        
        self.chat_model_id = None
        self.chat_model = None
        
        self.embedding_model_id = None
        self.embedding_size = None
        self.embedding_model = None

        
    def set_chat_model_id(self, model_id: str) -> bool:
        try:
            self.chat_model_id = model_id
            self.chat_model = ChatOpenAI(
                model=self.chat_model_id,
                api_key=self.api_key,
                temperature=self.default_temperature,
                max_completion_tokens=self.default_max_output_tokens,
            )
            return True
        except:
            return False
    
    def set_embedding_model_id(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size
        self.embedding_model = OpenAIEmbeddings(
            model=self.embedding_model_id,
            api_key=self.api_key,
            
        )
        
    def process_text(self, text: str) -> str:
        return text[: self.default_max_input_tokens].strip()
    
    async def generate_text(
        self, 
        input_prompt: str, 
        role: str = MessageTypeEnum.USER.value,
        history: List[AnyMessage] = [],
        max_output_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> Optional[str] | Response:
                
        if not self.chat_model_id:
            logger.error("chat model id was not specified.\n")
            return None
        
        if not max_output_tokens:
            max_output_tokens = self.default_max_output_tokens
            
        if not temperature:
            temperature = self.default_temperature
        
        history.append(
            self.construct_prompt(input_prompt, role)
        )
        
        if not self.chat_model:
            self.chat_model = ChatOpenAI(
                model=self.chat_model_id,
                api_key=self.api_key,
                temperature=temperature,
                max_completion_tokens=max_output_tokens,
            )
            
        if hasattr(self.chat_model, 'reasoning'):
            self.chat_model.reasoning = {
                "effort": "medium", 
                "summary": "auto", 
            }
        ai_message = self.chat_model.invoke(
            input=history,
            temperature=temperature,
            max_tokens=max_output_tokens
        )
        
        if not ai_message or not ai_message.content or len(ai_message.content) == 0:
            logger.error("error generating text response.\n")
            return None
        
        if hasattr(ai_message, "additional_kwargs") and  ai_message.additional_kwargs.get("reasoning_content"):
            reasoning_content = str(ai_message.additional_kwargs.get("reasoning_content"))
            return {"content": str(ai_message.content), "reasoning_content": reasoning_content}
        
        return cast(str, ai_message.content)
        
    async def stream_generate_text(
        self, input_prompt: str, role: str = MessageTypeEnum.USER.value, 
        history: List[AnyMessage] = [], max_output_tokens: int = 2000, temperature: float = 0
    ) -> AsyncGenerator[tuple[str, str], None]: 
        if not self.chat_model_id:
            logger.error("chat model id was not specified.\n")
            return

        if not self.chat_model:
            self.set_chat_model_id(self.chat_model_id)
        assert self.chat_model is not None

        if temperature is None:
            temperature = self.default_temperature
        if max_output_tokens is None:
            max_output_tokens = self.default_max_output_tokens

        history.append(self.construct_prompt(input_prompt, role))
        
        self.chat_model.temperature = temperature
        
        yield "", ""
        
        for token in self.chat_model.stream(  
            history
        ):
            content = str(token.content) if token.content else ""
            thinking = token.additional_kwargs.get("reasoning_content", "") if hasattr(token, 'additional_kwargs') and isinstance(token.additional_kwargs, dict) else ""
            
            yield content, thinking  
            
        yield "", ""
        
    def construct_prompt(self, prompt: str, role: str) -> AnyMessage:
        if role == MessageTypeEnum.USER.value:
            return HumanMessage(content=prompt)
        
        if role == MessageTypeEnum.SYSTEM.value:
            return SystemMessage(content=prompt)
        
        if role == MessageTypeEnum.AI.value:
            return AIMessage(content=prompt)
        
        return HumanMessage(
            role = role, 
            content= prompt
        )

   
    async def with_structed_output(
        self,
        input_prompt: str | List[AnyMessage] | AnyMessage,
        structure: Type[T], role: str = MessageTypeEnum.USER.value,
        history:List[AnyMessage]=[], max_output_tokens: int = 2000, temperature:float = 0) -> Optional[T]:
        """
        Generate a structured response parsed into the provided Pydantic model using LangChain's structured output support.
        """

        if not self.chat_model_id:
            logger.error("chat model id was not specified.\n")
            return None

        if not self.chat_model:
            self.set_chat_model_id(self.chat_model_id)
        assert self.chat_model is not None

        full_sys_prompt = f"""
        Respond to the following instruction and ensure the output matches this JSON schema:
        {structure.model_json_schema()}
        """
        sys_message = self.construct_prompt(full_sys_prompt.strip(), role=MessageTypeEnum.SYSTEM.value)
        
        if isinstance(input_prompt, str):
            user_input_prompt = [self.construct_prompt(input_prompt, role)]
        elif isinstance(input_prompt, BaseMessage):
            user_input_prompt = [input_prompt]
        else:
            user_input_prompt = input_prompt
            
        messages = [sys_message] + history + user_input_prompt
        prompt = ChatPromptTemplate.from_messages(messages)


        chain = prompt | self.chat_model.with_structured_output(structure)

        try:
            response = await chain.ainvoke({})
            response = cast(T, response)

            if response:
                ai_msg = self.construct_prompt(response.model_dump_json(), role=MessageTypeEnum.AI.value)
                history.append(ai_msg)
                return response
            else:
                logger.warning("No structured output returned.")
                return None

        except Exception as e:
            logger.exception(f"Error generating structured output: {e}")
            return None

    
    
    async def embbede_text(self, text: str, document_type: str | None = None) -> None | list:
        if not self.embedding_model:
            if not self.embedding_model_id:
                return 
            self.embedding_model = OpenAIEmbeddings(
                model=self.embedding_model_id,
                api_key=self.api_key,
                
            )
            
        response = await self.embedding_model.aembed_query(text)
        if not response or not len(response):
            return
        
        return response
    