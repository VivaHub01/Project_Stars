import api from './client';

const acceleratorAPI = {
    // Получение списка акселераторов университета
    getAccelerators: async (universitySlug) => {
        const response = await api.get(`/university/${universitySlug}/accelerator/`);
        return response.data;
    },

    // Получение акселератора по slug
    getAccelerator: async (universitySlug, acceleratorSlug) => {
        const response = await api.get(`/university/${universitySlug}/accelerator/${acceleratorSlug}`);
        return response.data;
    },

    // Создание акселератора (admin/superadmin)
    createAccelerator: async (universitySlug, acceleratorData) => {
        const response = await api.post(`/university/${universitySlug}/accelerator/`, acceleratorData);
        return response.data;
    },

    // Обновление акселератора (admin/superadmin)
    updateAccelerator: async (universitySlug, acceleratorSlug, acceleratorData) => {
        const response = await api.put(`/university/${universitySlug}/accelerator/${acceleratorSlug}`, acceleratorData);
        return response.data;
    },

    // Удаление акселератора (admin/superadmin)
    deleteAccelerator: async (universitySlug, acceleratorSlug) => {
        const response = await api.delete(`/university/${universitySlug}/accelerator/${acceleratorSlug}`);
        return response.data;
    }
};

export default acceleratorAPI;