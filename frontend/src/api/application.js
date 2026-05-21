import api from './client';

const applicationAPI = {
    // Подача заявки на акселератор
    submitApplication: async (universitySlug, acceleratorSlug, applicationData) => {
        const response = await api.post(`/university/${universitySlug}/accelerator/${acceleratorSlug}/apply`, applicationData);
        return response.data;
    },

    // Проверка заявки супервайзером
    reviewApplication: async (universitySlug, acceleratorSlug, applicationId, reviewData) => {
        const response = await api.post(`/university/${universitySlug}/accelerator/${acceleratorSlug}/applications/${applicationId}/review`, reviewData);
        return response.data;
    },

    // Получение деталей заявки
    getApplication: async (universitySlug, acceleratorSlug, applicationId) => {
        const response = await api.get(`/university/${universitySlug}/accelerator/${acceleratorSlug}/applications/${applicationId}`);
        return response.data;
    },

    // Получение моих заявок
    getMyApplications: async (universitySlug, acceleratorSlug) => {
        const response = await api.get(`/university/${universitySlug}/accelerator/${acceleratorSlug}/applications`);
        return response.data;
    },

    // Получение всех заявок (admin/superadmin)
    getAllApplications: async (universitySlug, acceleratorSlug) => {
        const response = await api.get(`/university/${universitySlug}/accelerator/${acceleratorSlug}/applications/all`);
        return response.data;
    },

    // Отправка ответов на этап
    submitStageAnswers: async (universitySlug, acceleratorSlug, applicationId, answersData) => {
        const response = await api.post(`/university/${universitySlug}/accelerator/${acceleratorSlug}/applications/${applicationId}/submit-stage`, answersData);
        return response.data;
    },

    // Обновление статуса заявки (admin/superadmin)
    updateApplicationStatus: async (universitySlug, acceleratorSlug, applicationId, status) => {
        const response = await api.put(`/university/${universitySlug}/accelerator/${acceleratorSlug}/applications/${applicationId}/status?status_name=${status}`);
        return response.data;
    }
};

export default applicationAPI;