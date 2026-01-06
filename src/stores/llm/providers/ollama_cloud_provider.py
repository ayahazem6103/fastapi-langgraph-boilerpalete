import logging
import asyncio
from typing import Optional, cast, AsyncGenerator, Any, List, Dict, TypeVar, Type
from pathlib import Path
from loguru import logger
from pydantic import SecretStr, BaseModel
from langchain_core.messages import AIMessage, SystemMessage, HumanMessage, ToolMessage, BaseMessage, AnyMessage
from langchain_ollama.embeddings import OllamaEmbeddings
from langchain_ollama.chat_models import ChatOllama  # if needed
from ..LLMInterface import LLMInterface, Response
from ..LLMEnum import OllamaCloudEnums, MessageTypeEnum
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

T = TypeVar("T", bound=BaseModel)

class OllamaCloudProvider(LLMInterface):
    """
    A provider class for cloud‑hosted Ollama models via `langchain‑ollama==1.0.0`.
    """

    def __init__(
        self,
        api_key: SecretStr,
        api_url: Optional[str] = None,
        default_temperature: float = 0,
        default_max_input_tokens: int = 3000,
        default_max_output_tokens: int = 1000,
    ):
        self.api_key = api_key
        # Determine endpoint URL
        self.api_url = api_url if api_url else OllamaCloudEnums.URL.value
        self.default_temperature = default_temperature
        self.default_max_input_tokens = default_max_input_tokens
        self.default_max_output_tokens = default_max_output_tokens

        self.chat_model_id: Optional[str] = None
        self.chat_model: Optional[ChatOllama] = None
        
        self.chat_model = ChatOllama(
            model="",
            base_url=self.api_url,
            client_kwargs={"headers": {"Authorization": "Bearer " + api_key.get_secret_value()}},
        )

    def set_chat_model_id(self, model_id: str) -> bool:
        """
        Set the model identifier for the chat/LLM to be used.
        """
        try:
            self.chat_model_id = model_id
            if not self.chat_model:
                self.chat_model = ChatOllama(
                    model=model_id,
                    base_url=self.api_url,
                    client_kwargs={"headers": {"Authorization": "Bearer " + self.api_key.get_secret_value()}},
                )
            else:
                self.chat_model.model = model_id
                
            return True
        except:
            logger.error(f"could not set model-id to {model_id}")
            return False
            
    def set_embedding_model_id(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size
        self.embedding_model = OllamaEmbeddings(
            model=self.embedding_model_id,
            base_url = self.api_url,
            client_kwargs={"headers": {"Authorization": "Bearer " + self.api_key.get_secret_value()}},
            
        )

    def process_text(self, text: str) -> str:
        """
        Truncate or clean input text to respect max_input_tokens limit.
        """
        return text[: self.default_max_input_tokens].strip()

    async def generate_text(
        self,
        input_prompt: str,
        role: str = MessageTypeEnum.USER.value, 
        history: list = [],
        max_output_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> Optional[str] | Response:
        """
        Generate a text completion from the model using a single turn (non‑streaming).
        """
        if not self.chat_model_id:
            logger.error("chat model id was not specified.\n")
            return None

        if not self.chat_model:
            self.set_chat_model_id(self.chat_model_id)
        assert self.chat_model is not None
        
        if max_output_tokens is None:
            max_output_tokens = self.default_max_output_tokens

        if temperature is None:
            temperature = self.default_temperature

        
        history.append(self.construct_prompt(input_prompt, role))
        self.chat_model.temperature = temperature
        if hasattr(self.chat_model, 'reasoning'):
            self.chat_model.reasoning = True

        ai_message: AIMessage = await self.chat_model.ainvoke(
            history,
            options={"reasoning": True}
        )
        if not ai_message:
            logger.error("No completion returned from Ollama cloud model.\n")
            return None

        content, reasoning_content = "", ""
        if isinstance(ai_message.content, str):
            content = ai_message.content
        elif isinstance(ai_message.content, list):
            content_list = cast(List, ai_message.content)
            content = "".join(content_list)
        history.append({"role": "assistant", "content": content})
        
        
        if hasattr(ai_message, "additional_kwargs") and  ai_message.additional_kwargs.get("reasoning_content"):
            reasoning_content = str(ai_message.additional_kwargs.get("reasoning_content"))
            return {"content": content, "reasoning_content": reasoning_content}
        return content
    
    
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

    async def stream_generate_text( 
        self,
        input_prompt: str,
        role: str = MessageTypeEnum.USER.value, 
        history: list = [],
        max_output_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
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
        full_content = ""
        full_thinking = ""
        yield "", ""  # Initial yield with both values
        
        self.chat_model.temperature = temperature
        self.chat_model.reasoning = True

        async for chunk in self.chat_model.astream(
            history,
            stop=None,
            reasoning=True,
        ):
            if chunk:
                current_content = ""
                current_thinking = ""
                
                if isinstance(chunk.content, str):
                    current_content = chunk.content
                    full_content += current_content
                elif isinstance(chunk.content, list):
                    content_list = cast(List, chunk.content)
                    current_content = "".join(content_list)
                    full_content += current_content
                
                if (isinstance(chunk.additional_kwargs, dict) and 
                    chunk.additional_kwargs.get("reasoning_content") and 
                    isinstance(chunk.additional_kwargs.get("reasoning_content"), str)):
                    current_thinking = chunk.additional_kwargs.get("reasoning_content", "")
                    full_thinking += current_thinking
                yield current_content, current_thinking
        
        yield f"", f""
            

    async def with_structed_output(
        self,
        input_prompt: str | List[AnyMessage] | AnyMessage,
        structure: Type[T],
        role: str = MessageTypeEnum.USER.value,
        history: List[AnyMessage] = [],
        max_output_tokens: int = 2000,
        temperature: float = 0.0,
    ) -> Optional[T]:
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
            self.embedding_model = OllamaEmbeddings(
                model=self.embedding_model_id,
                base_url=self.api_url,
                client_kwargs={"header": {"Authorization": "Bearer " + self.api_key.get_secret_value()}}
            )
            
        response = await self.embedding_model.aembed_query(text)
        if not response or not len(response):
            return
        
        return response
    
