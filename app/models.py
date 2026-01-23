from datetime import datetime
from uuid import UUID
from typing import Dict, Any
from pydantic import BaseModel, Field

class UserActivityEvent(BaseModel):
    user_id: UUID
    timestamp: datetime
    event_type: str
    payload: Dict[str, Any]

class ProcessedUserActivityEvent(UserActivityEvent):
    processed_at: datetime = Field(default_factory=datetime.utcnow)
    normalized_event_type: str
