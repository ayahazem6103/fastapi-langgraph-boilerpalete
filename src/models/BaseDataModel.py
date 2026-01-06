from pydantic import BaseModel
from stores.db import DBInterface
from helpers.config import get_settings
from helpers.utils import extract_pydantic_model_info_local_db
from typing import Optional, Type, cast

class BaseDataModel:
    def __init__(self, db: DBInterface):
        self.app_settings = get_settings
        self.db = db
        self.schema: Type[BaseModel]
        self.collection_name:str
        self.identifier: Optional[str] = None
        
    async def create_collection(self, do_reset: bool = False):
        
        _ = extract_pydantic_model_info_local_db(self.schema)
        fields : list = cast(list, _["fields"])
        fields_dtypes : dict = cast(dict, _["fields_dtypes"])
        fields_default_values : dict = cast(dict, _["fields_default_values"])

        self.db.create_collection(
            self.collection_name, 
            fields, fields_dtypes, fields_default_values,
            identifier=self.identifier, do_reset=do_reset
        )