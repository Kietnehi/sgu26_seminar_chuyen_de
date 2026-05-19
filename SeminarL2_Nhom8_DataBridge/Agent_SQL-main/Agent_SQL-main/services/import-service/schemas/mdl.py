from pydantic import BaseModel, Field
from typing import List, Optional

class Column(BaseModel):
    name: str
    type: str
    expression: Optional[str] = None
    relationship: Optional[str] = None
    is_calculated: bool = False

class Model(BaseModel):
    name: str
    table_reference: str
    columns: List[Column]
    primary_key: Optional[str] = None

class Relationship(BaseModel):
    name: str
    models: List[str]  # e.g., ["TableA", "TableB"]
    join_type: str     # e.g., "many_to_one", "one_to_many", "one_to_one"
    condition: str     # e.g., "TableA.id = TableB.a_id"

class MDLManifest(BaseModel):
    catalog: str = "my_catalog"
    schema_name: str = Field(alias="schema", default="public")
    data_source: str   # e.g., POSTGRES, MYSQL, MONGODB
    models: List[Model]
    relationships: List[Relationship]
    
    class Config:
        populate_by_name = True
