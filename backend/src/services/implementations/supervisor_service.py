from typing import List
from fastapi import HTTPException

from src.schemas.supervisor import SupervisorListResponse
from src.services.abstract.supervisor_service import SupervisorService
from src.repositories.abstract.supervisor_repository import SupervisorRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.repositories.abstract.user_repository import UserRepository


class SupervisorServiceImpl(SupervisorService):
    def __init__(
        self,
        supervisor_repository: SupervisorRepository,
        university_repository: UniversityRepository,
        user_repository: UserRepository
    ):
        self._supervisor_repository = supervisor_repository
        self._university_repository = university_repository
        self._user_repository = user_repository

    async def _get_user_by_email(self, email: str):
        user = await self._user_repository.get_by_email(email)
        if not user:
            raise HTTPException(status_code=404, detail=f"User with email {email} not found")
        return user

    async def get_university_supervisors(self, university_slug: str) -> List[SupervisorListResponse]:
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")

        supervisors = await self._supervisor_repository.get_university_supervisors(university.id)

        return [
            SupervisorListResponse(
                user_id=s.user_id,
                name=s.user.name if s.user else None,
                email=s.user.email if s.user else None,
                is_active=s.is_active
            )
            for s in supervisors
        ]

    async def add_supervisor_by_email(self, university_slug: str, user_email: str) -> bool:
        user = await self._get_user_by_email(user_email)
        user_id = user.id
        
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")
        
        is_already = await self._supervisor_repository.is_supervisor_of_university(university.id, user_id)
        if is_already:
            raise HTTPException(status_code=400, detail="User is already a supervisor of this university")
        
        supervisor = await self._supervisor_repository.get_by_user_id(user_id)
        if not supervisor:
            await self._supervisor_repository.create(user_id)
        
        await self._user_repository.update(user_id, {'role': 'supervisor'})
        
        return await self._supervisor_repository.add_to_university(
            university.id, user_id, university.name, university.region
        )

    async def remove_supervisor_by_email(self, university_slug: str, user_email: str) -> bool:
        user = await self._get_user_by_email(user_email)
        user_id = user.id

        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")

        result = await self._supervisor_repository.remove_from_university(university.id, user_id)

        if result:
            all_supervisors = await self._supervisor_repository.get_university_supervisors(university.id)
            user_remaining = [s for s in all_supervisors if s.user_id == user_id]

            if len(user_remaining) == 0:
                await self._user_repository.update(user_id, {'role': 'user'})
                await self._supervisor_repository.delete(user_id)

        return result

    async def toggle_supervisor_status_by_email(self, university_slug: str, user_email: str) -> dict:
        user = await self._get_user_by_email(user_email)
        user_id = user.id

        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")

        supervisor = await self._supervisor_repository.get_by_user_id(user_id)
        if not supervisor:
            raise HTTPException(status_code=404, detail="Supervisor not found")

        is_member = await self._supervisor_repository.is_supervisor_of_university(university.id, user_id)
        if not is_member:
            raise HTTPException(status_code=404, detail="Supervisor is not assigned to this university")

        new_status = not supervisor.is_active
        await self._supervisor_repository.update(user_id, {'is_active': new_status})

        return {
            "user_id": str(user_id),
            "user_email": user_email,
            "is_active": new_status,
            "message": f"Supervisor {'activated' if new_status else 'deactivated'} successfully"
        }