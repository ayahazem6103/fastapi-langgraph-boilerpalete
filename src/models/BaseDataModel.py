from pydantic import BaseModel
from stores.db import DBInterface
from helpers.config import get_settings
from typing import Optional, Type, cast

class BaseDataModel:
    def __init__(self, db: DBInterface):
        self.app_settings = get_settings
        self.db = db
       
        
 