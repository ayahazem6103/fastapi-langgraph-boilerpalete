import os
import json
import streamingjson
import logging
from pydantic import BaseModel, SecretStr
from langchain_core.tools import BaseTool
from langchain_core.messages import (
    AIMessage, SystemMessage, HumanMessage, ToolMessage, BaseMessage, AnyMessage, AIMessageChunk, ToolCall
)
from langchain_google_genai.chat_models import ChatGoogleGenerativeAIError
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from typing import AsyncGenerator, List, Optional, Type, cast, TypeVar
from ..LLMInterface import LLMInterface, Response
from ..LLMEnum import MessageSender
from  helpers.config import Settings, get_settings
from google.genai.errors import ClientError, APIError



T = TypeVar("T", bound=BaseModel)

class GoogleGeminiProvider(LLMInterface):
    
    def __init__(
        self, api_key: SecretStr, default_temperature: float = 0,
        default_max_input_tokens: int = 5000, default_max_output_tokens: int = 2000,
    ):
        self.api_key = api_key
        self.settings: Settings = get_settings()
        os.environ["GOOGLE_API_KEY"] = self.api_key.get_secret_value()
        self.default_temperature = default_temperature
        self.default_max_input_tokens = default_max_input_tokens
        self.default_max_output_tokens = default_max_output_tokens
        self.generation_model_id = None
        self.generation_model = None
        self.logger = logging.getLogger('uvicorn')
        
        
    def set_generation_model_id(self, model_id: str) -> bool:
        try:
            self.generation_model_id = model_id
            self.generation_model = ChatGoogleGenerativeAI(
                model=self.generation_model_id,
                google_api_key = self.api_key.get_secret_value(),
                max_output_tokens=self.default_max_output_tokens,
                temperature = self.default_temperature
            )
            return True
        except:
            return False
    
    
    def set_embedding_model_id(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size
        self.embedding_model = GoogleGenerativeAIEmbeddings(
            model=self.embedding_model_id
        )
    
    
    def construct_prompt(self, prompt: str, role: MessageSender) -> AnyMessage:
        ROLES_MAPPED = {
            MessageSender.USER: HumanMessage,
            MessageSender.SYSTEM: SystemMessage,
            MessageSender.AI: AIMessage,
            MessageSender.TOOL: ToolMessage
        }
        if ROLES_MAPPED.get(role):
            return ROLES_MAPPED[role](content=prompt)
        else:
            return HumanMessage(content=prompt, additional_kwargs={"role": role})
   
        
    def construct_input(
        self, input : str | List[AnyMessage] | AnyMessage,
        role: MessageSender = MessageSender.USER
    ) -> List[AnyMessage]:
        if isinstance(input, str):
            return [self.construct_prompt(input, role)]
        elif isinstance(input, BaseMessage):
            return [input]
        else:
            return input
        
    
    def process_text(self, text: str) -> str:
        return text[: self.default_max_input_tokens].strip()
    
    
    def bind_tools(self, tools: List[BaseTool]):
        if not self.generation_model:
            self.logger.error("generation model ID was not set")
            return False
        self.generation_model.bind_tools(tools)
        return True
    
    
    async def generate_text(
        self, input : str | List[AnyMessage] | AnyMessage,  role: MessageSender = MessageSender.USER, 
        history:List[AnyMessage]=[], max_output_tokens: Optional[int] = None,
        temperature:Optional[float] = None
    ) -> Optional[str] | Response:
        
        if not self.generation_model_id:
            self.logger.error("generation model id was not specified.\n")
            return None
        if not max_output_tokens:
            max_output_tokens = self.default_max_output_tokens
        if not temperature:
            temperature = self.default_temperature
        
        history.extend(
            self.construct_input(input, role)
        )
        
        if not self.generation_model:
            self.generation_model = ChatGoogleGenerativeAI(
                model=self.generation_model_id,
                google_api_key = self.api_key.get_secret_value(),
                
                temperature = temperature
            )
        try:
            ai_message = await self.generation_model.ainvoke(
                input=history,
                temperature = temperature,
                # max_output_tokens=max_output_tokens
            )
        except ClientError as e:
            self.logger.error(f"Gemini ClientError: {e}")
            return
        except APIError as e:
            self.logger.error(f"Gemini APIError: {e}")
            return
        except Exception as e:
            self.logger.error(f"Unexpected exception: {e}")
            return
        if not ai_message or not ai_message.content or len(ai_message.content) == 0:
            self.logger.error("error generating text response.\n")
            return None
        
        reasoning = None
        if hasattr(ai_message, "additional_kwargs") and ai_message.additional_kwargs.get("reasoning_content", None):
            reasoning = ai_message.additional_kwargs.get("reasoning_content")
            return {"content": str(ai_message.content), "reasoning_content": str(reasoning)}
        
        return cast(str, ai_message.content)
      
        
        
    async def stream_generate_text(
        self, input: str | AnyMessage | List[AnyMessage],
        role: MessageSender = MessageSender.USER,
        history: List[AnyMessage] = [], 
        max_output_tokens: int = 500,
        temperature: float = 0
    ) -> AsyncGenerator[tuple[str, str], None]: 
        if not self.generation_model_id:
            self.logger.error("generation model id was not specified.")
            return
        if not self.generation_model:
            self.generation_model = ChatGoogleGenerativeAI(
                model=self.generation_model_id,
                google_api_key = self.api_key.get_secret_value(),
                max_output_tokens=self.default_max_output_tokens,
                temperature = self.default_temperature
            )
        if temperature is None:
            temperature = self.default_temperature
        if max_output_tokens is None:
            max_output_tokens = self.default_max_output_tokens
        history.extend(
            self.construct_input(input, role)
        )
        self.generation_model.temperature = temperature
        
        try:
            async for token in self.generation_model.astream(  
                input=history
            ):
                if isinstance(token, str):
                    yield token, ""
                    continue
                content = str(token.content) if token.content else ""
                thinking = token.additional_kwargs.get("reasoning_content", "") if hasattr(token, 'additional_kwargs') else ""
                yield content, thinking
        except ClientError as e:
            self.logger.error(f"Gemini ClientError: {e}")
            return
        except APIError as e:
            self.logger.error(f"Gemini APIError: {e}")
            return
        except Exception as e:
            self.logger.error(f"Unexpected exception: {e}")
            return
        return
        
    
    async def generate_structured_output(
        self, input: str | List[AnyMessage] | AnyMessage, structure: Type[T], role: MessageSender = MessageSender.USER,
        history:List[AnyMessage]=[], max_output_tokens: int = 2000, temperature:float = 0
    ) -> Optional[T]:
        if not self.generation_model_id:
            self.logger.error("generation model id was not specified.\n")
            return None
        if not self.generation_model:
            self.generation_model = ChatGoogleGenerativeAI(
                model=self.generation_model_id,
                google_api_key = self.api_key.get_secret_value(),
                max_output_tokens=self.default_max_output_tokens,
                temperature = self.default_temperature
            )
        full_sys_prompt = f"""
        Respond to the following instruction and ensure the output matches this JSON schema:
        {structure.model_json_schema()}
        """
        sys_message = self.construct_prompt(full_sys_prompt.strip(), role=MessageSender.SYSTEM)
        user_input = self.construct_input(input, role)
        messages = [sys_message] + history + user_input
        
        llm = self.generation_model.with_structured_output(structure)
        try:
            response = await llm.ainvoke(messages)
        except ClientError as e:
            self.logger.error(f"Gemini ClientError: {e}")
            return
        except APIError as e:
            self.logger.error(f"Gemini APIError: {e}")
            return
        except Exception as e:
            self.logger.error(f"Unexpected exception: {e}")
            return
        try:
            response = cast(T, response)
            if response:
                ai_msg = self.construct_prompt(response.model_dump_json(), role=MessageSender.AI)
                history.append(ai_msg)
                return response
            else:
                self.logger.warning("No structured output returned.")
                return None
        except Exception as e:
            self.logger.exception(f"Error generating structured output: {e}")
            return None


    async def stream_generate_structured_output(
        self,
        input: str | List[AnyMessage] | AnyMessage,
        structure: Type[T],
        role: MessageSender = MessageSender.USER,
        history: List[AnyMessage] = [],
        max_output_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> AsyncGenerator[T | None]:

        if not self.generation_model_id:
            self.logger.error("generation model id was not specified.")
            return

        if not self.generation_model:
            self.generation_model: ChatGoogleGenerativeAI | None = ChatGoogleGenerativeAI(
                model=self.generation_model_id,
                max_output_tokens=self.default_max_output_tokens,
                temperature=self.default_temperature
            )
        if max_output_tokens is not None:
            self.generation_model.max_output_tokens = max_output_tokens
        if temperature is not None:
            self.generation_model.temperature = temperature
        self.json_generation_model = self.generation_model.with_structured_output(schema=structure)
        full_sys_prompt = f"""
        Respond to the following instruction and ensure the output matches this JSON schema:
        {structure.model_json_schema()}
        """
        sys_message = self.construct_prompt(full_sys_prompt.strip(), MessageSender.SYSTEM)
        user_input = self.construct_input(input, role)
        messages = [sys_message] + history + user_input
        
        lexer = streamingjson.Lexer()
        i = 0
        try:
            async for json_chunk in self.json_generation_model .astream(messages):
                self.logger.info(f"llm stream msgs{i}")
                i += 1
                if isinstance(json_chunk, structure):
                    yield json_chunk
                    continue
                if isinstance(json_chunk, AIMessageChunk):
                    json_chunk_text = json_chunk.content
                    if not isinstance(json_chunk_text, str):
                        json_chunk_text = json.dumps(json_chunk_text, ensure_ascii=False)
                    try:
                        lexer.append_string(json_chunk_text)
                        
                        partial_t = lexer.complete_json()
                        self.logger.info(partial_t)
                        if partial_t is not None:
                            yield cast(T, partial_t)
                            continue
                    except (ValueError, TypeError) as parse_error:
                        self.logger.warning(f"Partial JSON parse error: {parse_error}. Chunk text: {json_chunk_text}")
                        continue
        except ClientError as e:
            self.logger.error(f"Gemini ClientError: {e}")
            return
        except APIError as e:
            self.logger.error(f"Gemini APIError: {e}")
            return
        except Exception as e:
            self.logger.error(f"Unexpected exception: {e}")
            return
        return 
        
        
    
    async def generate_tool_calls(
        self, input: str | List[AnyMessage] | AnyMessage, tools : List[BaseTool],
        role: MessageSender = MessageSender.USER, history: List[AnyMessage] = []
    ) -> List[ToolCall]:
        if not self.generation_model_id:
            self.logger.error("generation model id was not specified.")
            return []

        if not self.generation_model:
            self.generation_model: ChatGoogleGenerativeAI | None = ChatGoogleGenerativeAI(
                model=self.generation_model_id,
                max_output_tokens=self.default_max_output_tokens,
                temperature=self.default_temperature
            )
            
        user_input_msg = self.construct_input(input, role)
        messages = history + user_input_msg
         
        llm = self.generation_model.bind_tools(tools)
        try:
            ai_response = await llm.ainvoke(messages)
            return ai_response.tool_calls
        except ClientError as e:
            self.logger.error(f"Gemini ClientError: {e}")
            return []
        except APIError as e:
            self.logger.error(f"Gemini APIError: {e}")
            return []
        except Exception as e:
            self.logger.error(f"Unexpected exception: {e}")
            return []
    
    
    async def embbede_text(self, text: str, document_type: str | None = None) -> None | list:
        if not self.embedding_model:
            if not self.embedding_model_id:
                return 
            self.embedding_model = GoogleGenerativeAIEmbeddings(
                model=self.embedding_model_id
            )
        response = await self.embedding_model.aembed_query(text)
        if not response or not len(response):
            return
        return response
    
    
    
    
    