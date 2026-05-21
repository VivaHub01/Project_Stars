import api from './client';

const questionAPI = {
    // Добавление вопроса к этапу (admin/superadmin)
    addQuestion: async (universitySlug, acceleratorSlug, stageId, questionData) => {
        const response = await api.post(`/university/${universitySlug}/accelerator/${acceleratorSlug}/stages/${stageId}/questions`, questionData);
        return response.data;
    },

    // Обновление вопроса (admin/superadmin)
    updateQuestion: async (universitySlug, acceleratorSlug, questionId, questionData) => {
        const response = await api.put(`/university/${universitySlug}/accelerator/${acceleratorSlug}/questions/${questionId}`, questionData);
        return response.data;
    },

    // Удаление вопроса (admin/superadmin)
    deleteQuestion: async (universitySlug, acceleratorSlug, questionId) => {
        const response = await api.delete(`/university/${universitySlug}/accelerator/${acceleratorSlug}/questions/${questionId}`);
        return response.data;
    }
};

export default questionAPI;