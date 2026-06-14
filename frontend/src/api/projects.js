import api from './client';

const projectsAPI = {
    getAllProjects: async () => {
        const response = await api.get('/projects/');
        return response.data;
    },

    getProject: async (projectId) => {
        const response = await api.get(`/projects/${projectId}`);
        return response.data;
    },

    updateProject: async (projectId, data) => {
        const response = await api.put(`/projects/${projectId}`, data);
        return response.data;
    },

    updateProjectStatus: async (projectId, status) => {
        const response = await api.put(`/projects/${projectId}/status?status=${status}`);
        return response.data;
    },

    submitStageAnswers: async (projectId, answersData) => {
        const response = await api.post(`/projects/${projectId}/submit-stage`, answersData);
        return response.data;
    },

    addTeamMember: async (projectId, data) => {
        const response = await api.post(`/projects/${projectId}/team`, data);
        return response.data;
    },

    removeTeamMember: async (projectId, userEmail) => {
        const response = await api.delete(`/projects/${projectId}/team/${userEmail}`);
        return response.data;
    },

    getTeamMembers: async (projectId) => {
        const response = await api.get(`/projects/${projectId}/team`);
        return response.data;
    },

    reviewStage: async (projectId, data) => {
    const response = await api.post(`/projects/${projectId}/review-stage`, data);
    return response.data;
    },
};

export default projectsAPI;