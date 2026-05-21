import api from './client';

const messagesAPI = {
    getMyMessages: async (skip = 0, limit = 50) => {
        const response = await api.get('/messages', { params: { skip, limit } });
        return response.data;
    },

    getUnreadCount: async () => {
        const response = await api.get('/messages/unread-count');
        return response.data;
    },

    markAsRead: async (messageId) => {
        const response = await api.put(`/messages/${messageId}/read`);
        return response.data;
    },

    markAllAsRead: async () => {
        const response = await api.put('/messages/read-all');
        return response.data;
    },

    sendMessage: async (data) => {
        const response = await api.post('/messages', data);
        return response.data;
    }
};

export default messagesAPI;