# Typing dependecies
from pydantic import (
    BaseModel, 
    Field,
    ConfigDict,
    field_validator
)
# Schemas
from src.schemas.endpoint_schema import EndpointResponse


# GET schema
class ProjectResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    
    id: int
    name: str
    handles: list[EndpointResponse]

# POST schema
class ProjectCreate(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    name: str = Field(min_length=1, max_length=32)

# PUT/PATCH schema
class ProjectUpdate(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    name: str | None = Field(default=None, min_length=1, max_length=32)


@field_validator("name")
@classmethod
def reject_none(cls, value:str) -> str:
    if value is None:
        raise ValueError("Name can't be None")
    return value
