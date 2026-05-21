import api from './client';

export const usersAPI = {
    // Получение списка всех пользователей (только для superadmin)
    getUsers: async (skip = 0, limit = 100) => {
        const response = await api.get('/users/', {
            params: { skip, limit }
        });
        return response.data;
    },

    // Поиск пользователей (своя роль и ниже)
    searchUsers: async (query) => {
        const response = await api.get('/users/search', {
            params: { q: query }
        });
        return response.data;
    },

    // Поиск пользователей (роль выше)
    searchUsersUp: async (query) => {
        const response = await api.get('/users/search/up', {
            params: { q: query }
        });
        return response.data;
    },
    
    // Поиск только пользователей с ролью user
    searchUsersOnly: async (query) => {
        const response = await api.get('/users/search/user-only', {
            params: { q: query }
        });
        return response.data;
    },

    // Получение профиля текущего пользователя
    getCurrentUser: async () => {
        const response = await api.get('/users/me');
        return response.data;
    },

    // Получение пользователя по ID
    getUser: async (userId) => {
        const response = await api.get(`/users/${userId}`);
        return response.data;
    },

    // Обновление профиля текущего пользователя
    updateCurrentUserProfile: async (profileData) => {
        const response = await api.put('/users/me', profileData);
        return response.data;
    },

    // Обновление фото текущего пользователя
    updateCurrentUserPhoto: async (file) => {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await api.put('/users/me/photo', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },

    // Удаление фото текущего пользователя
    deleteCurrentUserPhoto: async () => {
        const response = await api.delete('/users/me/photo');
        return response.data;
    },

    // Получение фото текущего пользователя как blob (для отображения)
    getCurrentUserPhotoBlob: async () => {
        try {
            const response = await api.get('/users/me/photo', {
                responseType: 'blob'
            });
            return URL.createObjectURL(response.data);
        } catch (error) {
            if (error.response?.status === 404) {
                return null;
            }
            console.error('Error loading photo blob:', error);
            throw error;
        }
    },

    // Получение фото пользователя по ID как blob
    getUserPhotoBlob: async (userId) => {
        try {
            const response = await api.get(`/users/${userId}/photo`, {
                responseType: 'blob'
            });
            return URL.createObjectURL(response.data);
        } catch (error) {
            if (error.response?.status === 404) {
                return null;
            }
            console.error('Error loading photo blob:', error);
            throw error;
        }
    },

    // Получение URL фото пользователя
    getUserPhotoUrl: (userId) => {
        return `${api.defaults.baseURL}/users/${userId}/photo`;
    },

    // Получение URL фото текущего пользователя
    getCurrentUserPhotoUrl: () => {
        return `${api.defaults.baseURL}/users/me/photo`;
    },

    // Вспомогательная функция для валидации изображения
    validateImage: (file) => {
        const validTypes = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp'];
        const maxSize = 5 * 1024 * 1024;

        if (!file) {
            return { valid: false, error: 'No file selected' };
        }

        if (!validTypes.includes(file.type)) {
            return { valid: false, error: 'Please select a valid image file (JPEG, PNG, WEBP)' };
        }

        if (file.size > maxSize) {
            return { valid: false, error: 'File size should be less than 5MB' };
        }

        return { valid: true, error: null };
    },

    // Вспомогательная функция для преобразования файла в data URL
    fileToDataUrl: (file) => {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = (event) => resolve(event.target.result);
            reader.onerror = (error) => reject(error);
            reader.readAsDataURL(file);
        });
    },

    // Управление кэшем blob URL (для предотвращения утечек памяти)
    photoCache: new Map(),

    // Загрузка фото с кэшированием
    loadUserPhotoWithCache: async (userId = 'me', forceReload = false) => {
        const cacheKey = `photo_${userId}`;
        
        if (!forceReload && usersAPI.photoCache.has(cacheKey)) {
            const cachedUrl = usersAPI.photoCache.get(cacheKey);
            try {
                const response = await fetch(cachedUrl, { method: 'HEAD' });
                if (response.ok) {
                    return cachedUrl;
                }
            } catch {
                usersAPI.photoCache.delete(cacheKey);
            }
        }

        let photoUrl;
        if (userId === 'me') {
            photoUrl = await usersAPI.getCurrentUserPhotoBlob();
        } else {
            photoUrl = await usersAPI.getUserPhotoBlob(userId);
        }

        if (photoUrl) {
            usersAPI.photoCache.set(cacheKey, photoUrl);
        }

        return photoUrl;
    },

    // Очистка кэша фото
    clearPhotoCache: (userId = null) => {
        if (userId) {
            const cacheKey = `photo_${userId}`;
            const cachedUrl = usersAPI.photoCache.get(cacheKey);
            if (cachedUrl && cachedUrl.startsWith('blob:')) {
                URL.revokeObjectURL(cachedUrl);
            }
            usersAPI.photoCache.delete(cacheKey);
        } else {
            usersAPI.photoCache.forEach((url, key) => {
                if (url && url.startsWith('blob:')) {
                    URL.revokeObjectURL(url);
                }
            });
            usersAPI.photoCache.clear();
        }
    },

    // Проверка прав доступа
    canAccessAdmin: () => {
        const token = localStorage.getItem('access_token');
        if (!token) return false;
        
        try {
            const payload = JSON.parse(atob(token.split('.')[1]));
            return payload.role === 'admin' || payload.role === 'superadmin';
        } catch {
            return false;
        }
    },

    canAccessSuperAdmin: () => {
        const token = localStorage.getItem('access_token');
        if (!token) return false;
        
        try {
            const payload = JSON.parse(atob(token.split('.')[1]));
            return payload.role === 'superadmin';
        } catch {
            return false;
        }
    },

    getUserFromToken: () => {
        const token = localStorage.getItem('access_token');
        if (!token) return null;
        
        try {
            const payload = JSON.parse(atob(token.split('.')[1]));
            return {
                id: payload.user_id,
                email: payload.email,
                role: payload.role,
            };
        } catch {
            return null;
        }
    }
};

export default usersAPI;