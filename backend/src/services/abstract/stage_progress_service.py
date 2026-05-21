from abc import ABC, abstractmethod
import uuid

from src.schemas.stage_progress import SupervisorReviewCreate


class StageProgressService(ABC):
    @abstractmethod
    async def supervisor_review(self, university_slug: str, accelerator_slug: str, progress_id: int, supervisor_id: uuid.UUID, data: SupervisorReviewCreate):
        pass

    @abstractmethod
    async def get_pending_reviews(self, university_slug: str, accelerator_slug: str, supervisor_id: uuid.UUID):
        pass