# FastAPI dependencies
from fastapi import (
    APIRouter, 
    Depends, 
    status,
    UploadFile
)
# Annotation
from typing import Annotated
from src.schemas.document_schemas.import_report_schema import ImportReport
# Services
from src.services.file_handlers.entity_export_service import EntityExportService
from src.services.file_handlers.entity_import_service import EntityImportService
# DI
from src.core.factories import get_entity_export_service
from src.core.factories import get_entity_import_service


# File router
router = APIRouter(prefix='/api/v1/management')


# === Export ===
@router.get(
    "/endpoints/{endpoint_id}/export",
    status_code=status.HTTP_200_OK,
)
async def export_endpoint(
    endpoint_id: int, 
    service: Annotated[EntityExportService, Depends(get_entity_export_service)]
    ):
    return await service.export_endpoint_by_id(endpoint_id)

@router.get(
    "/projects/{project_id}/export",
    status_code=status.HTTP_200_OK,
)
async def export_project(
    project_id: int,
    service: Annotated[EntityExportService, Depends(get_entity_export_service)]
):
    return await service.export_project_by_id(project_id)

# === Import ===
@router.post(
    "/file/import",
    status_code=status.HTTP_201_CREATED,
    response_model=ImportReport
)
async def import_file(
    service: Annotated[EntityImportService, Depends(get_entity_import_service)],
    file: UploadFile,
):
    return await service.import_file(file)
