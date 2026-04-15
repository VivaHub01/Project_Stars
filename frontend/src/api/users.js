import api from './client';

export const usersAPI = {
    // Получение списка всех пользователей (только для superadmin)
    getUsers: async (skip = 0, limit = 100) => {
        const response = await api.get('/users/', {
            params: { skip, limit }
        });
        return response.data;
    },

    // Получение профиля текущего пользователя
    getCurrentUser: async () => {
        const response = await api.get('/users/me');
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
                // Фото не найдено - это не ошибка, просто возвращаем null
                return null;
            }
            // Другие ошибки логируем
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
        const maxSize = 5 * 1024 * 1024; // 5MB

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
        
        // Если есть в кэше и не требуется принудительная перезагрузка
        if (!forceReload && usersAPI.photoCache.has(cacheKey)) {
            const cachedUrl = usersAPI.photoCache.get(cacheKey);
            // Проверяем, не истек ли URL (не revoked)
            try {
                // Пытаемся загрузить маленький тестовый fetch для проверки
                const response = await fetch(cachedUrl, { method: 'HEAD' });
                if (response.ok) {
                    return cachedUrl;
                }
            } catch {
                // URL невалиден, удаляем из кэша
                usersAPI.photoCache.delete(cacheKey);
            }
        }

        // Загружаем новое фото
        let photoUrl;
        if (userId === 'me') {
            photoUrl = await usersAPI.getCurrentUserPhotoBlob();
        } else {
            photoUrl = await usersAPI.getUserPhotoBlob(userId);
        }

        // Сохраняем в кэш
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
            // Очищаем весь кэш
            usersAPI.photoCache.forEach((url, key) => {
                if (url && url.startsWith('blob:')) {
                    URL.revokeObjectURL(url);
                }
            });
            usersAPI.photoCache.clear();
        }
    },

    // Загрузка и обработка фото (объединяет валидацию, конвертацию и загрузку)
    processAndUploadPhoto: async (file) => {
        // Валидация
        const validation = usersAPI.validateImage(file);
        if (!validation.valid) {
            throw new Error(validation.error);
        }

        // Конвертируем в data URL (если нужно для превью)
        const dataUrl = await usersAPI.fileToDataUrl(file);
        
        // Здесь можно добавить дополнительную обработку, например, сжатие
        // const compressedFile = await usersAPI.compressImage(file);
        
        return dataUrl;
    },

    // Проверка прав доступа (вспомогательные функции)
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

    // Получение информации о текущем пользователе из токена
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