from typing import List
from fastapi import HTTPException

from src.schemas.admin import AdminListResponse
from src.services.abstract.admin_service import AdminService
from src.repositories.abstract.admin_repository import AdminRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.repositories.abstract.user_repository import UserRepository


class AdminServiceImpl(AdminService):
    def __init__(
        self,
        admin_repository: AdminRepository,
        university_repository: UniversityRepository,
        user_repository: UserRepository
    ):
        self._admin_repository = admin_repository
        self._university_repository = university_repository
        self._user_repository = user_repository

    async def _get_user_by_email(self, email: str):
        user = await self._user_repository.get_by_email(email)
        if not user:
            raise HTTPException(status_code=404, detail=f"User with email {email} not found")
        return user

    async def get_university_admins(self, university_slug: str) -> List[AdminListResponse]:
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")

        admins = await self._admin_repository.get_university_admins(university.id)

        return [
            AdminListResponse(
                id=a.id,
                name=a.name,
                email=a.email,
                role=a.role,
                disabled=a.disabled
            )
            for a in admins
        ]

    async def add_admin_by_email(self, university_slug: str, user_email: str) -> bool:
        user = await self._get_user_by_email(user_email)
        user_id = user.id

        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")

        is_already = await self._admin_repository.is_admin_of_university(university.id, user_id)
        if is_already:
            raise HTTPException(status_code=400, detail="User is already an admin of this university")

        await self._user_repository.update(user_id, {'role': 'admin'})

        return await self._admin_repository.add_to_university(university.id, user_id)

    async def remove_admin_by_email(self, university_slug: str, user_email: str) -> bool:
        user = await self._get_user_by_email(user_email)
        user_id = user.id

        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")

        result = await self._admin_repository.remove_from_university(university.id, user_id)

        if result:
            all_admins = await self._admin_repository.get_university_admins(university.id)
            user_remaining = [a for a in all_admins if a.id == user_id]

            if len(user_remaining) == 0:
                await self._user_repository.update(user_id, {'role': 'user'})

        return result

    async def toggle_admin_status_by_email(self, university_slug: str, user_email: str) -> dict:
        user = await self._get_user_by_email(user_email)
        user_id = user.id

        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")

        is_member = await self._admin_repository.is_admin_of_university(university.id, user_id)
        if not is_member:
            raise HTTPException(status_code=404, detail="Admin is not assigned to this university")

        new_status = not user.disabled
        await self._user_repository.update(user_id, {'disabled': new_status})

        return {
            "user_id": str(user_id),
            "user_email": user_email,
            "is_active": not new_status,
            "message": f"Admin {'activated' if not new_status else 'deactivated'} successfully"
        }