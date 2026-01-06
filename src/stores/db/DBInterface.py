from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

class DBInterface(ABC):
    def __init__(self) -> None:
        super().__init__()
        
    @abstractmethod
    def connect(self):
        pass

    @abstractmethod
    def disconnect(self):
        pass

    @abstractmethod
    def is_collection_existed(self, collection_name: str) -> bool:
        pass

    @abstractmethod
    def list_all_collections(self) -> List:
        pass

    @abstractmethod
    def get_collection_info(self, collection_name: str) -> dict | None:
        pass

    @abstractmethod
    def delete_collection(self, collection_name: str) -> None | bool:
        pass

    @abstractmethod
    def create_collection(
        self,
        collection_name: str,
        fields: List[str],
        fields_dtypes: Dict[str, str],
        fields_default_values: Dict[str, Any],
        identifier: Optional[str] = None,
        do_reset: bool = False
    ) -> None:
        pass

    @abstractmethod
    def insert_one(self, collection_name: str, document: Dict[str, Any]) -> str:
        pass

    @abstractmethod
    def insert_many(self, collection_name: str, documents: List[Dict[str, Any]]) -> List[str]:
        #make async
        pass

    @abstractmethod
    def get_one(self, collection_name: str, doc_id: str) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_many(self, collection_name: str, doc_ids: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        #make async
        pass
    
    @abstractmethod
    def find_one(self, collection_name: str, search_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def find_many(self, collection_name: str, search_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        #make async
        pass
    
    @abstractmethod
    def update_one(self, collection_name: str, doc_id: str, update_data: dict[str, Any]) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def update_many(self, collection_name: str, docs_id: List[str], update_data: dict[str, Any]) -> List[Dict[str, Any]]:
        #make async
        pass
    
    
    