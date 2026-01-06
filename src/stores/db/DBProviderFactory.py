from .DBEnum import DBProvidersEnum
from .providers import SQLiteProvider, PostgreSQLProvider, MongoDBProvider
from .DBInterface import DBInterface
from typing import Optional

class DBProviderFactory:
    def __init__(self):
        pass
    
    def create(self, provider_name: str) -> Optional[DBInterface]:
        if provider_name == DBProvidersEnum.SQLITE.value:
            return SQLiteProvider()
        
        if provider_name == DBProvidersEnum.POSTGRESQL.value:
            # Return PostgreSQLDB instance (to be implemented)
            return PostgreSQLProvider()
        
        if provider_name == DBProvidersEnum.MONGODB.value:
            # Return MongoDBDB instance (to be implemented)
            return MongoDBProvider()
        
        return 