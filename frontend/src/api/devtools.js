import api from './client';

export const devtoolsAPI = {
    checkHealth: async () => {
        try {
            const response = await api.get('/dev/health');
            return response.data;
        } catch (error) {
            console.error('Health check error:', error);
            return { dev_tools_enabled: false };
        }
    },

    getAvailableRoles: async () => {
        const response = await api.get('/dev/roles');
        return response.data;
    },

    getMyRole: async () => {
        const response = await api.get('/dev/my-role');
        return response.data;
    },

    switchMyRole: async (newRole) => {
        const response = await api.post(`/dev/switch-my-role/${newRole}`);
        
        // Сохраняем новые токены из ответа
        if (response.data.access_token) {
            localStorage.setItem('access_token', response.data.access_token);
            console.log('New access token saved');
        }
        if (response.data.refresh_token) {
            localStorage.setItem('refresh_token', response.data.refresh_token);
            console.log('New refresh token saved');
        }
        
        return response.data;
    },

    isDevMode: () => {
        return import.meta.env.VITE_MODE === 'DEV';
    },

    isDevToolsAvailable: async () => {
        // Сначала проверяем фронтенд режим
        if (!devtoolsAPI.isDevMode()) {
            console.log('Frontend not in DEV mode');
            return false;
        }
        
        try {
            const health = await devtoolsAPI.checkHealth();
            console.log('Backend health check:', health);
            return health.dev_tools_enabled === true;
        } catch (error) {
            console.error('Backend health check failed:', error);
            return false;
        }
    }
};

export default devtoolsAPI;