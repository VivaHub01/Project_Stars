from fastapi import Depends, HTTPException, status

from src.dependencies.services import get_dev_service
from src.services.abstract.dev_service import DevService
from src.core.config import settings

async def get_dev_tools(
    dev_service: DevService = Depends(get_dev_service),
) -> DevService:
    if settings.MODE != 'DEV':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Development tools are only available in DEV mode"
        )
    return dev_service