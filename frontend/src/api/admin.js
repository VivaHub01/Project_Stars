import api from './client';

const adminAPI = {
    getAdmins: async (universitySlug) => {
        const response = await api.get(`/university/${universitySlug}/admins/`);
        return response.data;
    },

    addAdmin: async (universitySlug, userEmail) => {
        const response = await api.post(`/university/${universitySlug}/admins/${userEmail}`);
        return response.data;
    },

    toggleAdminStatus: async (universitySlug, userEmail) => {
        const response = await api.put(`/university/${universitySlug}/admins/${userEmail}/toggle-status`);
        return response.data;
    },

    removeAdmin: async (universitySlug, userEmail) => {
        const response = await api.delete(`/university/${universitySlug}/admins/${userEmail}`);
        return response.data;
    }
};

export default adminAPI;