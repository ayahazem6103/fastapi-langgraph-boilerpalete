import sqlite3
from typing import Any, Dict, List, Optional
from ..DBInterface import DBInterface
from helpers.config import get_settings

class SQLiteProvider(DBInterface):
    def __init__(self):
        super().__init__()
        self.app_settings = get_settings()
        self.db_path = self.app_settings.SQLITE_DB_PATH
        self.conn: Optional[sqlite3.Connection] = None

    def connect(self):
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row

    def disconnect(self):
        if self.conn:
            self.conn.close()
            self.conn = None

    def is_collection_existed(self, collection_name: str) -> bool:
        assert self.conn, "DB not connected"
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (collection_name,)
        )
        exists = cursor.fetchone() is not None
        return exists

    def list_all_collections(self) -> List[str]:
        assert self.conn, "DB not connected"
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        rows = cursor.fetchall()
        return [row["name"] for row in rows]

    def get_collection_info(self, collection_name: str) -> Optional[Dict[str, Any]]:
        """Return schema info: columns, types, defaults, pk, etc."""
        if not self.is_collection_existed(collection_name):
            return None
        assert self.conn
        
        cursor = self.conn.cursor()
        cursor.execute(f"PRAGMA table_info('{collection_name}')")
        rows = cursor.fetchall()
        info = {
            "columns": [
                {
                    "cid": row["cid"],
                    "name": row["name"],
                    "type": row["type"],
                    "notnull": bool(row["notnull"]),
                    "default": row["dflt_value"],
                    "pk": bool(row["pk"]),
                }
                for row in rows
            ]
        }
        return info

    def delete_collection(self, collection_name: str) -> bool:
        assert self.conn, "DB not connected"
        if not self.is_collection_existed(collection_name):
            return False
        cursor = self.conn.cursor()
        cursor.execute(f"DROP TABLE IF EXISTS '{collection_name}'")
        self.conn.commit()
        return True

    def create_collection(
        self,
        collection_name: str,
        fields: List[str],
        fields_dtypes: Dict[str, str],
        fields_default_values: Dict[str, Any],
        identifier: Optional[str] = None,
        do_reset: bool = False
    ) -> None:
        assert self.conn, "DB not connected"
        cursor = self.conn.cursor()

        if self.is_collection_existed(collection_name):
            if do_reset:
                self.delete_collection(collection_name)
            else:
                raise ValueError(f"Collection {collection_name} already exists")

        column_defs = []

        if identifier is None:
            column_defs.append("id INTEGER PRIMARY KEY AUTOINCREMENT")
        else:
            dtype = fields_dtypes.get(identifier, "INTEGER")
            column_defs.append(f"{identifier} {dtype} PRIMARY KEY")

        for field in fields:
            if field == identifier:
                continue
            dtype = fields_dtypes.get(field, "TEXT")
            default = fields_default_values.get(field)
            if default is not None:
                if isinstance(default, str):
                    default_val = f"'{default}'"
                else:
                    default_val = str(default)
                column_defs.append(f"{field} {dtype} DEFAULT {default_val}")
            else:
                column_defs.append(f"{field} {dtype}")

        columns_sql = ", ".join(column_defs)
        sql = f"CREATE TABLE '{collection_name}' ({columns_sql})"
        cursor.execute(sql)
        self.conn.commit()

    def insert_one(self, collection_name: str, document: Dict[str, Any]) -> str:
        assert self.conn, "DB not connected"
        cursor = self.conn.cursor()

        keys = list(document.keys())
        vals = [document[k] for k in keys]

        placeholders = ", ".join("?" for _ in keys)
        cols = ", ".join(keys)
        sql = f"INSERT INTO '{collection_name}' ({cols}) VALUES ({placeholders})"
        cursor.execute(sql, vals)
        self.conn.commit()

        last_id = cursor.lastrowid
        return str(last_id)

    def insert_many(self, collection_name: str, documents: List[Dict[str, Any]]) -> List[str]:
        assert self.conn, "DB not connected"
        cursor = self.conn.cursor()

        ids = []
        for doc in documents:
            keys = list(doc.keys())
            vals = [doc[k] for k in keys]
            placeholders = ", ".join("?" for _ in keys)
            cols = ", ".join(keys)
            sql = f"INSERT INTO '{collection_name}' ({cols}) VALUES ({placeholders})"
            cursor.execute(sql, vals)
            ids.append(str(cursor.lastrowid))

        self.conn.commit()
        return ids

    def find_one(self, collection_name: str, doc_id: str) -> Optional[Dict[str, Any]]:
        assert self.conn, "DB not connected"
        cursor = self.conn.cursor()

        info = self.get_collection_info(collection_name)
        if info is None:
            return None

        pk_cols = [col["name"] for col in info["columns"] if col["pk"]]
        if not pk_cols:
            raise ValueError("No primary key in table")
        pk = pk_cols[0]

        sql = f"SELECT * FROM '{collection_name}' WHERE {pk} = ?"
        cursor.execute(sql, (doc_id,))
        row = cursor.fetchone()
        if row is None:
            return None
        return dict(row)

    def find_many(self, collection_name: str, search_data: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        assert self.conn, "DB not connected"
        cursor = self.conn.cursor()

        if search_data:
            keys = list(search_data.keys())
            vals = [search_data[k] for k in keys]
            where_clause = " AND ".join(f"{k} = ?" for k in keys)
            sql = f"SELECT * FROM '{collection_name}' WHERE {where_clause}"
            cursor.execute(sql, vals)
        else:
            sql = f"SELECT * FROM '{collection_name}'"
            cursor.execute(sql)

        rows = cursor.fetchall()
        return [dict(r) for r in rows]

    def update_one(self, collection_name: str, doc_id: str, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        assert self.conn, "DB not connected"
        cursor = self.conn.cursor()

        info = self.get_collection_info(collection_name)
        if info is None:
            return None

        pk_cols = [col["name"] for col in info["columns"] if col["pk"]]
        if not pk_cols:
            raise ValueError("No primary key in table")
        pk = pk_cols[0]

        set_clause = ", ".join(f"{k} = ?" for k in update_data.keys())
        vals = list(update_data.values())
        vals.append(doc_id)

        sql = f"UPDATE '{collection_name}' SET {set_clause} WHERE {pk} = ?"
        cursor.execute(sql, vals)
        self.conn.commit()

        return self.find_one(collection_name, doc_id)

    def update_many(self, collection_name: str, docs_id: List[str], update_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        updated = []
        for doc_id in docs_id:
            res = self.update_one(collection_name, doc_id, update_data)
            if res:
                updated.append(res)
        return updated
