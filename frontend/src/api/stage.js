import api from './client';

const stageAPI = {
    // Создание этапа (admin/superadmin)
    createStage: async (universitySlug, acceleratorSlug, stageData) => {
        const response = await api.post(`/university/${universitySlug}/accelerator/${acceleratorSlug}/stages`, stageData);
        return response.data;
    },

    // Обновление этапа (admin/superadmin)
    updateStage: async (universitySlug, acceleratorSlug, stageId, stageData) => {
        const response = await api.put(`/university/${universitySlug}/accelerator/${acceleratorSlug}/stages/${stageId}`, stageData);
        return response.data;
    },

    // Удаление этапа (admin/superadmin)
    deleteStage: async (universitySlug, acceleratorSlug, stageId) => {
        const response = await api.delete(`/university/${universitySlug}/accelerator/${acceleratorSlug}/stages/${stageId}`);
        return response.data;
    }
};

export default stageAPI;