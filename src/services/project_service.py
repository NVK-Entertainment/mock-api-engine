# Repositories
from src.repositories.project_repository import ProjectRepository
# Schemas
from src.schemas.project_schema import (
    ProjectCreate, 
    ProjectUpdate,
    ProjectResponse,
    )
# Typing
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import (
    HTTPException, 
    status
    )
# Models
from src.models.project import Project
# Exceptions
from sqlalchemy.exc import IntegrityError


class ProjectService:
    """Project objects management service class

    session(AsyncSession): Session object to operate with
    project_repo(ProjectRepository): ProjectRepository object to procedure operations with database
    """
    def __init__(self, session: AsyncSession, project_repo: ProjectRepository):
        self.session = session
        self.project_repo = project_repo


    async def _persist_project(self, project_data: ProjectCreate) -> ProjectResponse:
        """Creates new Project object and flushes created data, but don't commit

        project_data(ProjectCreate): Data for Project object creation
        """
        project = await self.project_repo.create(project_data)
        await self.session.flush()
        return project


    async def stage_project(self, project_data: ProjectCreate) -> ProjectResponse:
        """Helper method, created to call protected self '_persist_project' method safely
        
        project_data(ProjectCreate): Data for Project object creation
        """
        return await self._persist_project(project_data)


    async def get_project_by_id(self, id: int) -> Project:
        """Returns concrete Project object by it's ID.

        Get concrete Project object by given ID

        Parameters:
        id (int): Project's id
    
        Returns:
        Project: Found by ID Project object
        """
        # Project object
        project = await self.project_repo.get_by_id(id)
        # Existance check
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project with that ID not found",
            )
        
        return project


    async def get_project_by_name(self, name: str) -> Project | None:
        """Return specific Project object by given name
        
        Parameters:
        name(str): Project's name to search by
        """
        # Project object found by given name
        project = await self.project_repo.get_by_name(name)
        
        return project


    async def get_all_projects(self) -> list[Project]:
        """Returns list of all Projects objects in database.

        Get all Project objects in database
    
        Returns:
        list[Project]: Project objects
        """
        # List of Project objects
        projects = await self.project_repo.get_all()

        return projects


    async def create_project(
        self,
        project_data: ProjectCreate,
    ) -> ProjectResponse:
        """Creates Project object with given data.

        Parameters:
        project_data (ProjectCreate): New project data
    
        Returns:
        Project: Created Project object
        """
        try:
            # New project object
            new_project = await self._persist_project(project_data)

            # Session commit and refresh new project's data
            await self.session.commit()

            return ProjectResponse(id=new_project.id, name=new_project.name, handles=[])
        except IntegrityError:
            # Rolling back failed transaction
            await self.session.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Project with this name already exists"
            )


    async def update_project(
        self,
        id: int,
        new_data: ProjectUpdate,
    ) -> Project:
        """Update specific Project object by it's ID.

        Update concrete Project object by it's ID with given data
        And returns it updated object

        Parameters:
        id (int): Project's id
        new_data (ProjectUpdate): Updated project's new data
    
        Returns:
        Project: Updated Project object
        """
        try:
            # Project object to change
            project = await self.get_project_by_id(id)
            changed_project = await self.project_repo.update(
                id=project.id, 
                project_data=new_data
            )

            # Session commit and refresh changed project's data
            await self.session.commit()

            return changed_project
        except IntegrityError:
            # Rolling back failed session transaction
            await self.session.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Project with this name already exists"
            )


    async def delete_project(self, id: int) -> None:
        """Delete specific Project object by it's ID.

        Parameters:
        id (int): Project's (object to delete) id
    
        Returns:
        None
        """

        # Project object to delete
        project = await self.get_project_by_id(id)
        await self.project_repo.delete(project)

        await self.session.commit()
