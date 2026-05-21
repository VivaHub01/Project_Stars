import json
from typing import Dict, Any, List


class QuestionData:
    @staticmethod
    def serialize_question_data(data: Dict[str, Any]) -> Dict[str, Any]:
        result = data.copy()
        
        if 'options' in result and result['options'] is not None:
            if isinstance(result['options'], list):
                result['options'] = json.dumps(result['options'])
        
        if 'validation_rules' in result and result['validation_rules'] is not None:
            if isinstance(result['validation_rules'], dict):
                result['validation_rules'] = json.dumps(result['validation_rules'])
        
        return result

    @staticmethod
    def deserialize_question_data(question) -> Dict[str, Any]:
        return {
            'id': question.id,
            'stage_id': question.stage_id,
            'text': question.text,
            'description': question.description,
            'question_type': question.question_type,
            'order': question.order,
            'is_required': question.is_required,
            'options': json.loads(question.options) if question.options else None,
            'validation_rules': json.loads(question.validation_rules) if question.validation_rules else None,
            'created_at': question.created_at,
            'updated_at': question.updated_at
        }

    @staticmethod
    def deserialize_form_question_data(question) -> Dict[str, Any]:
        return {
            'id': question.id,
            'form_id': question.form_id,
            'text': question.text,
            'description': question.description,
            'question_type': question.question_type,
            'order': question.order,
            'is_required': question.is_required,
            'options': json.loads(question.options) if question.options else None,
            'validation_rules': json.loads(question.validation_rules) if question.validation_rules else None,
            'created_at': question.created_at,
            'updated_at': question.updated_at
        }

    @staticmethod
    def deserialize_questions_list(questions) -> List[Dict[str, Any]]:
        return [QuestionData.deserialize_question_data(q) for q in questions]