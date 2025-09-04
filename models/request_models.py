from typing import Optional

from pydantic import BaseModel


class TriggerRequiredFields(BaseModel):
    session_id: str
    correlation_id: str
    use_case: str
    chat_id: str


class StatusRequiredFields(BaseModel):
    session_id: str
    correlation_id: str
    use_case: str
    chat_id: str


class LoadConfigRequiredFields(BaseModel):
    correlation_id: str


class GraphStateHistoryRequiredFields(BaseModel):
    correlation_id: str
    session_id: str
    use_case: str
    version: Optional[str] = "latest"

