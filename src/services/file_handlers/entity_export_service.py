# Services
from src.services.endpoint_service import EndpointService
from src.services.project_service import ProjectService
# Schemas
from src.schemas.document_schemas.endpoint_document_schema import EndpointDocument
from src.schemas.document_schemas.file_document_schema import FileDocument
from src.schemas.document_schemas.project_document_schema import ProjectDocument
from src.models.helpers.export_entity_type import EntityType

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Response
from datetime import datetime, timezone
import json
from uuid import uuid4
from urllib.parse import quote


class EntityExportService:
    def __init__(
            self, 
            session: AsyncSession, 
            endpoint_service: EndpointService,
            project_service: ProjectService
        ):
        self.session = session
        self.endpoint_service = endpoint_service
        self.project_service = project_service

    # Export specific endpoint by it's id
    async def export_endpoint_by_id(self, id: int):
        # Endpoint entity to export
        endpoint = await self.endpoint_service.get_endpoint_by_id(id)
        # Export-ready data
        export_data = EndpointDocument(
            project_name = endpoint.project.name if endpoint.project else None,
            method = endpoint.method,
            path = endpoint.path,
            status_code = endpoint.status_code,
            scenario = endpoint.scenario,
            response_headers = endpoint.response_headers,
            response_body = endpoint.response_body,
            is_active = endpoint.is_active
        )
        # File ready entity
        document = FileDocument(
            version=1,
            type=EntityType.ENDPOINT,
            exported_at=datetime.now(timezone.utc),
            projects=(
                [ProjectDocument(name=endpoint.project.name)]
                if endpoint.project else []
            ),
            endpoints=[export_data]
        )
        # Reponse content
        content = json.dumps(
            document.model_dump(mode='json'),
            ensure_ascii=False,
            indent=2,
        )
        
        return Response(
            content=content,
            media_type="application/json",
            headers={
                "Content-Disposition": f'attachment; filename="endpoint/{str(uuid4())}.json"'
            },
        )

    # Export specific project by it's id
    async def export_project_by_id(self, id: int):
        # Project entity to export
        project = await self.project_service.get_project_by_id(id)
        # Export-ready data
        export_data = ProjectDocument(
            name = project.name,
        )
        # File ready entity
        document = FileDocument(
            version=1,
            type=EntityType.PROJECT,
            exported_at=datetime.now(timezone.utc),
            projects=([ProjectDocument(name=project.name)]),
            endpoints=[EndpointDocument(
                project_name=project.name, 
                method=endpoint.method,
                path=endpoint.path,
                status_code=endpoint.status_code,
                scenario=endpoint.scenario,
                response_headers=endpoint.response_headers,
                response_body=endpoint.response_body,
                is_active=endpoint.is_active,
            ) for endpoint in project.handles]
        )
        # Reponse content
        content = json.dumps(
            document.model_dump(mode='json'),
            ensure_ascii=False,
            indent=2,
        )

        ascii_fallback = f"project.{project.id}"
        filename = f"{project.name}.json"
        
        return Response(
            content=content,
            media_type="application/json",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{ascii_fallback}"; '
                    f"filename*=UTF-8''{quote(filename, safe='')}"
                )
            },
        )
