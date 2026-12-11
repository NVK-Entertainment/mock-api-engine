# Validation
from pydantic import (
    BaseModel,
    Field,
    ConfigDict
)
# Annotation
from datetime import (
    datetime,
    UTC,
) 
# Schemas
from src.schemas.document_schemas.endpoint_document_schema import EndpointDocument
from src.schemas.document_schemas.project_document_schema import ProjectDocument


# Schema for import failure report generating
class ImportReport(BaseModel):
    model_config = ConfigDict(extra='forbid')

    created_at: datetime | None = Field(default_factory=lambda: datetime.now(UTC))    
    created_projects: list[ProjectDocument] = Field(default_factory=list)
    created_endpoints: list[EndpointDocument] = Field(default_factory=list)
    skipped_projects: list[ProjectDocument] = Field(default_factory=list)
    skipped_endpoints: list[EndpointDocument] = Field(default_factory=list)
