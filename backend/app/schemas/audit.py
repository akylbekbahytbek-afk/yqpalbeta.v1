from datetime import datetime

from pydantic import BaseModel


class AuditLogOut(BaseModel):
    id: int
    user_id: int | None
    action: str
    entity_type: str
    entity_id: int | None
    ip: str | None = None
    meta_json: str | None = None
    timestamp: datetime

    model_config = {"from_attributes": True}
