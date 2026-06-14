from abc import ABC, abstractmethod
from typing import List

class StageAnswerRepository(ABC):
    @abstractmethod
    async def create_answer(self, data: dict):
        pass
    
    @abstractmethod
    async def update_answer(self, answer_id: int, update_data: dict):
        pass
    
    @abstractmethod
    async def get_answers_by_application(self, application_id: int) -> List:
        pass
    
    @abstractmethod
    async def get_answers_by_project(self, project_id: int) -> List:
        pass
    
    @abstractmethod
    async def get_answer_by_id(self, answer_id: int):
        pass
    
    @abstractmethod
    async def get_answer_by_question(self, application_id: int, question_id: int):
        pass