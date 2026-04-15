import api from './client';

export const authAPI = {
    register: async (userData) => {
        const response = await api.post('/auth/register', userData);
        return response.data;
    },

    login: async (credentials) => {
        const formData = new FormData();
        formData.append('username', credentials.email);
        formData.append('password', credentials.password);

        const response = await api.post('/auth/login', formData);

        if (response.data.access_token && response.data.refresh_token) {
            localStorage.setItem('access_token', response.data.access_token);
            localStorage.setItem('refresh_token', response.data.refresh_token);
        }

        return response.data;
    },

    logout: () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
    },

    verifyEmail: async (token) => {
        const response = await api.post('/auth/verify-email', { token });
        return response.data;
    },

    refreshToken: async (refreshToken) => {
        const response = await api.post('/auth/refresh-token', { 
            refresh_token: refreshToken 
        });

        if (response.data.access_token && response.data.refresh_token) {
            localStorage.setItem('access_token', response.data.access_token);
            localStorage.setItem('refresh_token', response.data.refresh_token);
        }
        
        return response.data;
    },

    requestPasswordReset: async (email) => {
        const response = await api.post('/auth/password-reset', { email });
        return response.data;
    },

    confirmPasswordReset: async (token, newPassword) => {
        const response = await api.post('/auth/password-reset-confirm', {
            token,
            new_password: newPassword
        });
        return response.data;
    },

    isAuthenticated: () => {
        return !!localStorage.getItem('access_token');
    },

    getAccessToken: () => {
        return localStorage.getItem('access_token');
    },

    getRefreshToken: () => {
        return localStorage.getItem('refresh_token');
    }
};

export default authAPI;