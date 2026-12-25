from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ProfileCreate(BaseModel):
    engine: str
    host: str
    port: int
    username: str
    password: str
    database: Optional[str] = None
    keyspace: Optional[str] = None


class Profile(BaseModel):
    profile_id: str
    engine: str
    host: str
    port: int
    username: str
    database: Optional[str] = None
    keyspace: Optional[str] = None


class MappingSQL(BaseModel):
    table_name: str
    timestamp_column: str
    message_column: str
    severity_column: Optional[str] = None
    metadata_columns: List[str] = Field(default_factory=list)


class MappingMongo(BaseModel):
    database: str
    collection: str
    timestamp_path: str
    message_path: str
    severity_path: Optional[str] = None
    metadata_paths: List[str] = Field(default_factory=list)


class MappingCassandra(BaseModel):
    keyspace: str
    table: str
    timestamp_column: str
    message_column: str
    severity_column: Optional[str] = None
    metadata_columns: List[str] = Field(default_factory=list)


class LogsRequest(BaseModel):
    limit: int = 1000
    start_ts: Optional[str] = None
    end_ts: Optional[str] = None
    severity: Optional[str] = None
    filters: Dict[str, Any] = Field(default_factory=dict)
