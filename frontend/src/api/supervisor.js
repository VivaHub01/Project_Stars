import api from './client';

const supervisorAPI = {
    getSupervisors: async (universitySlug) => {
        const response = await api.get(`/university/${universitySlug}/supervisors/`);
        return response.data;
    },

    addSupervisor: async (universitySlug, userEmail, university, region) => {
        const response = await api.post(
            `/university/${universitySlug}/supervisors/${userEmail}`,
            null,
            {
                params: {
                    university: university,
                    region: region
                }
            }
        );
        return response.data;
    },

    toggleSupervisorStatus: async (universitySlug, userEmail) => {
        const response = await api.put(`/university/${universitySlug}/supervisors/${userEmail}/toggle-status`);
        return response.data;
    },

    removeSupervisor: async (universitySlug, userEmail) => {
        const response = await api.delete(`/university/${universitySlug}/supervisors/${userEmail}`);
        return response.data;
    }
};

export default supervisorAPI;