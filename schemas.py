from pydantic import BaseModel
from typing import Optional

class LeadCreate(BaseModel):
    external_id: str

class LeadOut(BaseModel):
    id: int
    external_id: str

class OperatorCreate(BaseModel):
    name: str
    is_active: bool = True
    load_limit: int = 5

class OperatorOut(BaseModel):
    id: int
    name: str
    is_active: bool
    load_limit: int

class SourceCreate(BaseModel):
    name: str

class SourceOut(BaseModel):
    id: int
    name: str

class SourceOperatorConfigCreate(BaseModel):
    source_id: int
    operator_id: int
    weight: float

class SourceOperatorConfigOut(BaseModel):
    id: int
    source_id: int
    operator_id: int
    weight: float

class ContactCreate(BaseModel):
    lead_external_id: str
    source_name: str
    details: str

class ContactOut(BaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int]
    details: str
