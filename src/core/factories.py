# Services
from src.services.endpoint_service import EndpointService
from src.services.project_service import ProjectService
from src.services.file_handlers.entity_export_service import EntityExportService
from src.services.file_handlers.entity_import_service import EntityImportService
# Repositories
from src.repositories.endpoint_repository import EndpointRepository
from src.repositories.project_repository import ProjectRepository
# Annotation
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
# Session DI
from fastapi import Depends
from src.database.db import get_session


def get_endpoint_service(session: Annotated[AsyncSession, Depends(get_session)]) -> EndpointService:
    """ Endpoint service factory
        
        Get session instance and create EndpointRepository instance
        within one session

        Parameters:
        session (Session): Database connection session instance

        Returns:  
        EndpointService: EndpointService instance within one session 
    """
    # Endpoint repo instance
    endpoint_repo = EndpointRepository(session)
    project_service = ProjectService(session)
    
    return EndpointService(
        session=session,
        endpoint_repo=endpoint_repo,
        project_service=project_service
    )

def get_project_service(session: Annotated[AsyncSession, Depends(get_session)]) -> ProjectService:
    """ Project service factory
        
        Get session instance and create ProjectRepository instance
        within one session

        Parameters:
        session (Session): Database connection session instance

        Returns:  
        ProjectService: ProjectService instance within one session 
    """
    # Endpoint repo instance
    project_repo = ProjectRepository(session)
    
    return ProjectService(
        session=session,
        project_repo=project_repo,
    )

def get_entity_export_service(session: Annotated[AsyncSession, Depends(get_session)]) -> EntityExportService:
    """ Entity export service factory
    
        Parameters:
        session (Session): Database connection session instance

        Returns:  
        EntityExportService: EntityExportService instance within one session
    """
    endpoint_service = EndpointService(session)
    project_service = ProjectService(session)

    return EntityExportService(
        session=session,
        endpoint_service=endpoint_service,
        project_service=project_service
    )

def get_entity_import_service(session: Annotated[AsyncSession, Depends(get_session)]) -> EntityImportService:
    """ Entity import service factory
    
        Parameters:
        session (Session): Database connection session instance

        Returns:  
        EntityImportService: EntityImportService instance within one session
    """
    project_service = ProjectService(session)
    project_repo = ProjectRepository(session)
    endpoint_service = EndpointService(session)
    endpoint_repo = EndpointRepository(session)

    return EntityImportService(
        session=session,
        endpoint_service=endpoint_service,
        endpoint_repo=endpoint_repo,
        project_service=project_service,
        project_repo=project_repo,
    )
