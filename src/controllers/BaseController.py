import os
import uuid
import random
import string
from loguru import logger
from typing import Any, Dict, Optional, Type, TypeVar, AsyncGenerator
from pydantic import BaseModel, ValidationError
from helpers.config import get_settings
from fastapi import status, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.encoders import jsonable_encoder
from enums import ResponseEnum
from .schemas import HTTPRespMsg, HTTPRespMsg


T = TypeVar("T", bound=BaseModel)

class BaseController():
    def __init__(self):
        self.settings = get_settings()
        
    def generate_uuid(self):
        return str(uuid.uuid4())
    
    
    def generate_random_string(self, length: int=12):
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
    
    
    async def parse_body_as_json(self, request: Request, schema: Type[T]):
        """
        Parse request body as json and cast to Pydantic schema.
        Returns (True, ResponseEnum.SUCCESS, parsed_model) on success,
        or (False, error_enum, None) on failure.
        """
        try:
            body = await request.json()
        except Exception:
            return False, ResponseEnum.INVALID_JSON.value, None
        try:
            parsed = schema.model_validate(body)
            return True, ResponseEnum.SUCCESS.value, parsed
        except ValidationError as e:
            error_details = e.errors()
            return False,  ResponseEnum.INVALID_SCHEMA.with_details(error_details), None
            


    async def parse_body_as_form(self, request: Request, schema: Type[T]):
        """
        Parse request body as form data and cast to Pydantic schema.
        Returns (True, ResponseEnum.SUCCESS, parsed_model) on success,
        or (False, error_enum, None) on failure.
        """
        try:
            form_data = await request.form()
            data = dict(form_data)
        except Exception as e:
            logger.error(e)
            return False, ResponseEnum.INVALID_FORM_DATA, None

        try:
            parsed = schema.model_validate(data)
            return True, ResponseEnum.SUCCESS, parsed
        except ValidationError as e:
            error_details = e.errors()
            return False, ResponseEnum.INVALID_SCHEMA.with_details(error_details), None
        
        
    async def parse_websocket_msgs_as_json(
        self,
        websocket: WebSocket,
        msg_schema: Type[T],
    ) :
        try:
            while True:
                try:
                    body = await websocket.receive_json()
                except Exception:
                    yield False, ResponseEnum.INVALID_JSON.value, None
                    continue   

                try:
                    parsed = msg_schema.model_validate(body)
                    yield True, ResponseEnum.SUCCESS.value, parsed
                except ValidationError as e:
                    error_details = e.errors()
                    yield False, ResponseEnum.INVALID_SCHEMA.with_details(error_details), None
                    continue

        except WebSocketDisconnect:
            logger.info("Client disconnected")
            return
    
    
    def response_400_bad_request(self, response_msg:  Dict[str, Any]):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=jsonable_encoder(HTTPRespMsg(success=False, message=response_msg).model_dump())
        )
        
        
    def response_302_redirect(self, url: str):
        return RedirectResponse(
            url=url,
            status_code=status.HTTP_302_FOUND
        )
        
    def response_200_ok(self, response_msg:  Dict[str, Any], data: Optional[Any] = None):
        resp = HTTPRespMsg(success=True, message=response_msg)
        if data is not None:
            resp.data = data
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=jsonable_encoder(resp.model_dump())
        )
        
    def response_201_created(self, response_msg:  Dict[str, Any], data: Optional[Any] = None):
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content=jsonable_encoder(HTTPRespMsg(success=True, message=response_msg, data=data).model_dump())
        )
        
    def response_401_unauthorized(self, response_msg:  Dict[str, Any]):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content=HTTPRespMsg(success=False, message=response_msg).model_dump()
        )
        

  