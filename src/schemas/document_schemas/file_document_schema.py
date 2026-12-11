from src.models.helpers.export_entity_type import EntityType
from pydantic import (
    BaseModel, 
    ConfigDict,
    Field,
    model_validator
)
from typing import Literal
from datetime import datetime
from src.schemas.document_schemas.endpoint_document_schema import EndpointDocument
from src.schemas.document_schemas.project_document_schema import ProjectDocument


# File(Json) exporting schema 
class FileDocument(BaseModel):
    model_config = ConfigDict(extra='forbid')

    version: Literal[1]
    type: EntityType
    exported_at: datetime | None = None
    projects: list[ProjectDocument] = Field(default_factory=list)
    endpoints: list[EndpointDocument] = Field(default_factory=list)

    @model_validator(mode='after')
    def _check_type(self):
        if self.type is EntityType.ENDPOINT and len(self.endpoints) != 1:
            raise ValueError("Type 'endpoint' require exactly one Endpoint entity")
        if self.type is EntityType.PROJECT:
            if len(self.projects) != 1:
                raise ValueError("Type 'project', require exactly one Project entity")
            for project in self.projects:
                for endpoint in self.endpoints:
                    if endpoint.project_name != project.name:
                        raise ValueError(f"File contain endpoints that isn't associated with this project:{endpoint}")
        return self