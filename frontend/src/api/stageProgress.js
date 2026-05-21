import api from './client';

const stageProgressAPI = {
    // Проверка этапа супервайзером
    supervisorReview: async (universitySlug, acceleratorSlug, progressId, reviewData) => {
        const response = await api.post(`/university/${universitySlug}/accelerator/${acceleratorSlug}/stage-progress/${progressId}/review`, reviewData);
        return response.data;
    },

    // Получение этапов ожидающих проверки
    getPendingReviews: async (universitySlug, acceleratorSlug) => {
        const response = await api.get(`/university/${universitySlug}/accelerator/${acceleratorSlug}/stage-progress/pending-reviews`);
        return response.data;
    }
};

export default stageProgressAPI;