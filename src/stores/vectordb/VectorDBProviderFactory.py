from typing import Optional
from .providers import QdrantDBProvider
from .VectorDBEnums import VectorDBEnums
from .VectorDBInterface import VectorDBInterface
from controllers.BaseController import BaseController
from pydantic import BaseModel

class VectorDBProviderConfig(BaseModel):
    VECTOR_DB_PATH: str
    VECTOR_DB_DISTANCE_METHOD: str


class VectorDBProviderFactory:
    def __init__(self, config: dict):
        self.config = VectorDBProviderConfig(**config)
        self.base_controller = BaseController()

    def create(self, provider: str) -> Optional[VectorDBInterface]:
        if provider == VectorDBEnums.QDRANT.value:
            db_path = self.base_controller.get_database_path(db_name=self.config.VECTOR_DB_PATH)

            return QdrantDBProvider(
                db_path=db_path,
                distance_method=self.config.VECTOR_DB_DISTANCE_METHOD,
            )
        
        return None
