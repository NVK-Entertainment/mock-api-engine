# Validation
from pydantic import (
    BaseModel,
    Field,
    ConfigDict
)
# Annotation
from datetime import (
    datetime,
) 
# Schemas
from src.schemas.document_schemas.endpoint_document_schema import EndpointDocument
from src.schemas.document_schemas.project_document_schema import ProjectDocument


# Schema for import failure report generating
class ImportFileReport(BaseModel):
    model_config = ConfigDict(extra='forbid')

    created_at: datetime | None = Field(default=None)
    skipped_projects: list[ProjectDocument]
    skipped_endpoints: list[EndpointDocument]
