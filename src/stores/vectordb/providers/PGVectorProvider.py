from ..VectorDBInterface import VectorDBInterface
from ..VectorDBEnums import DistanceMethodEnums
from loguru import logger
from typing import List, Optional, cast
import psycopg2
from psycopg2.extras import execute_batch
from typing import List, Optional
from abc import ABC, abstractmethod



class PGVectorProvider(VectorDBInterface):

    def __init__(self, dsn):
        self.dsn = dsn
        self.conn = None

    def connect(self):
        self.conn = psycopg2.connect(self.dsn)
        self.conn.autocommit = True
        return 

    def disconnect(self):
        if self.conn:
            self.conn.close()
            self.conn = None
        return

    def is_collection_existed(self, collection_name: str) -> bool:
        if not self.conn:
            logger.error("client was not init, aborting")
            return False
        
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = %s
                );
            """, (collection_name,))
            res = cur.fetchone()
            if res:
                return res[0]
            return False

    def list_all_collections(self) -> List:
        if not self.conn:
            logger.error("client was not init, aborting")
            return []
        
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public';
            """)
            return [row[0] for row in cur.fetchall()]

    def get_collection_info(self, collection_name: str) -> dict:
        if not self.conn:
            logger.error("client was not init, aborting")
            return {}
        
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = %s;
            """, (collection_name,))
            return {"columns": cur.fetchall()}

    def delete_collection(self, collection_name: str) -> bool:
        if not self.conn:
            logger.error("client was not init, aborting")
            return False
        
        with self.conn.cursor() as cur:
            cur.execute(f"DROP TABLE IF EXISTS {collection_name};")
        return True

    def create_collection(self, collection_name: str, embedding_size: int, do_reset: bool = False) -> bool:
        if do_reset and self.is_collection_existed(collection_name):
            self.delete_collection(collection_name)
            
        if not self.conn:
            logger.error("client was not init, aborting")
            return False
        
        with self.conn.cursor() as cur:
            cur.execute(f"""
                CREATE TABLE IF NOT EXISTS {collection_name} (
                    id SERIAL PRIMARY KEY,
                    content TEXT,
                    embedding vector({embedding_size})
                );
            """)
        return True

    def insert_one(
        self, collection_name: str, text: str, vector: list, 
        metadata: Optional[dict] = None, record_id: Optional[str] = None
    ) -> bool:
        if not self.conn:
            logger.error("client was not init, aborting")
            return False
        
        with self.conn.cursor() as cur:
            cur.execute(
                f"INSERT INTO {collection_name} (content, embedding) VALUES (%s, %s)",
                (text, vector)
            )
        return True

    def insert_many(
        self, collection_name: str, texts: list, vectors: list, 
        metadata: Optional[list] = None,
        record_ids: Optional[list] = None, batch_size: int = 50
    ) -> bool:
        if not self.conn:
            logger.error("client was not init, aborting")
            return False
        
        data = [(texts[i], vectors[i]) for i in range(len(texts))]
        with self.conn.cursor() as cur:
            execute_batch(
                cur,
                f"INSERT INTO {collection_name} (content, embedding) VALUES (%s, %s)",
                data,
                page_size=batch_size
            )
        return True

    def search_by_vector(self, collection_name: str, vector: list, limit: int) -> list:
        if not self.conn:
            logger.error("client was not init, aborting")
            return []
        
        with self.conn.cursor() as cur:
            cur.execute(
                f"SELECT id, content, embedding <-> %s AS distance "
                f"FROM {collection_name} "
                f"ORDER BY embedding <-> %s "
                f"LIMIT %s;",
                (vector, vector, limit)
            )
            return cur.fetchall()