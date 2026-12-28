from datetime import datetime, timezone
from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    file_path: str
    content_type: str
    page_count: int
    status: str = "processed"
    uploaded_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
