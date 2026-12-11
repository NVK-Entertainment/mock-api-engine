# FastAPI depends
from fastapi import (
    UploadFile, 
    HTTPException,
    status,
)
# Annotation
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError
# Services
from src.services.endpoint_service import EndpointService
from src.services.project_service import ProjectService
# Schemas
from src.schemas.document_schemas.endpoint_document_schema import EndpointDocument
from src.schemas.document_schemas.file_document_schema import FileDocument
from src.schemas.document_schemas.import_report_schema import ImportReport
from src.schemas.project_schema import ProjectCreate
from src.schemas.endpoint_schema import EndpointCreate
from src.schemas.document_schemas.project_document_schema import ProjectDocument


class EntityImportService:
    def __init__(
            self,
            session: AsyncSession,
            endpoint_service: EndpointService,
            project_service: ProjectService,
        ):
        self.session = session
        self.endpoint_service = endpoint_service
        self.project_service = project_service

    # Upload importing file
    async def _load_file(self, file: UploadFile) -> FileDocument:
        # Read file
        raw = await file.read()
        try:    
            # Validate file
            validated_data = FileDocument.model_validate_json(raw)
            return validated_data
        except ValidationError:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Invalid import file: expected a valid JSON document."
            )

    async def _ensure_project(self, name: str, cache: dict, report: ImportReport) -> int:
        if name in cache:
            return cache[name]
        project = await self.project_service.get_project_by_name(name)
        if project is None:
            project = await self.project_service.stage_project(
                ProjectCreate(name=name)
            )
            report.created_projects.append(ProjectDocument(name=project.name))
        cache[name] = project.id
        return project.id

    async def _resolve_project_id(self, name: str | None, cache: dict, report: ImportReport) -> int | None:
        if name is None:
            return None
        if name not in cache:
            await self._ensure_project(name, cache, report)
        return cache[name]

    async def _check_endpoint_existance(self, endpoint: EndpointDocument, project_id: int) -> bool:
        return await self.endpoint_service.find_endpoint_by_params(
            method=endpoint.method,
            path=endpoint.path,
            scenario=endpoint.scenario,
            project_id=project_id,
            only_active=False,
        ) is not None

    async def _create_endpoint(self, endpoint_data: EndpointDocument, project_id: int | None) -> None:
        await self.endpoint_service.stage_endpoint(
            EndpointCreate(
                project_id=project_id,
                method=endpoint_data.method,
                path=endpoint_data.path,
                status_code=endpoint_data.status_code,
                response_headers=endpoint_data.response_headers,
                response_body=endpoint_data.response_body,
                scenario=endpoint_data.scenario,
                is_active=endpoint_data.is_active,
            )
        )

    async def _import_document(self, document: FileDocument) -> ImportReport:
        report = ImportReport()
        project_ids: dict[str, int] = {}

        for project in document.projects:
            await self._ensure_project(project.name, project_ids, report)
        for endpoint in document.endpoints:
            project_id = await self._resolve_project_id(endpoint.project_name, project_ids, report)
            if await self._check_endpoint_existance(endpoint, project_id):
                report.skipped_endpoints.append(endpoint)
                continue
            await self._create_endpoint(endpoint, project_id)
            report.created_endpoints.append(endpoint)
        return report

    async def import_file(self, file: UploadFile) -> ImportReport:
        """Importing entities contained in loaded file and return report

        Call '_load_file' method to load importing file and validate it's type
        Call '_import_document' method to process contained entities
        Tries to commit()
            in case of failure rollback() whole entire session
        """
        # Loaded file
        document = await self._load_file(file)
        try:
            # Creating report
            report = await self._import_document(document)
            await self.session.commit()
            return report
        except IntegrityError:
            await self.session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Some conflict occured while importing this file"
            )
