import api from './client';

export const acceleratorsAPI = {
    // Получение списка акселераторов (доступно всем авторизованным)
    getAccelerators: async (skip = 0, limit = 100, isActive = true) => {
        const response = await api.get('/accelerators/', {
            params: { skip, limit, is_active: isActive }
        });
        return response.data;
    },

    // Поиск акселераторов (доступно всем авторизованным)
    searchAccelerators: async (searchTerm, skip = 0, limit = 100, isActive = true) => {
        const response = await api.get('/accelerators/search', {
            params: { 
                search_term: searchTerm, 
                skip, 
                limit, 
                is_active: isActive 
            }
        });
        return response.data;
    },

    // Получение акселератора по ID (доступно всем авторизованным)
    getAccelerator: async (acceleratorId) => {
        const response = await api.get(`/accelerators/${acceleratorId}`);
        return response.data;
    },

    // Создание нового акселератора (только admin/superadmin)
    createAccelerator: async (acceleratorData) => {
        const response = await api.post('/accelerators/', acceleratorData);
        return response.data;
    },

    // Обновление акселератора (только admin/superadmin)
    updateAccelerator: async (acceleratorId, acceleratorData) => {
        const response = await api.put(`/accelerators/${acceleratorId}`, acceleratorData);
        return response.data;
    },

    // Удаление акселератора (только superadmin)
    deleteAccelerator: async (acceleratorId) => {
        const response = await api.delete(`/accelerators/${acceleratorId}`);
        return response.data;
    },

    // Переключение статуса акселератора (только admin/superadmin)
    toggleAcceleratorStatus: async (acceleratorId) => {
        const response = await api.patch(`/accelerators/${acceleratorId}/toggle-status`);
        return response.data;
    },

    // Загрузка фото акселератора (только admin/superadmin)
    uploadAcceleratorPhoto: async (acceleratorId, file) => {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await api.put(`/accelerators/${acceleratorId}/photo`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },

    // Получение URL фото акселератора (доступно всем)
    getAcceleratorPhotoUrl: (acceleratorId) => {
        return `${api.defaults.baseURL}/accelerators/${acceleratorId}/photo`;
    },

    // Получение фото акселератора как blob (доступно всем)
    getAcceleratorPhotoBlob: async (acceleratorId) => {
        try {
            const response = await api.get(`/accelerators/${acceleratorId}/photo`, {
                responseType: 'blob'
            });
            return URL.createObjectURL(response.data);
        } catch (error) {
            if (error.response?.status === 404) {
                return null;
            }
            console.error('Error loading accelerator photo blob:', error);
            throw error;
        }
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

    processAndUploadPhoto: async (file) => {
        const validation = acceleratorsAPI.validateImage(file);
        if (!validation.valid) {
            throw new Error(validation.error);
        }
        const dataUrl = await acceleratorsAPI.fileToDataUrl(file);
        return dataUrl;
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

    // Управление кэшем фото
    photoCache: new Map(),

    // Загрузка фото с кэшированием
    loadAcceleratorPhotoWithCache: async (acceleratorId, forceReload = false) => {
        const cacheKey = `accelerator_photo_${acceleratorId}`;
        
        if (!forceReload && acceleratorsAPI.photoCache.has(cacheKey)) {
            const cachedUrl = acceleratorsAPI.photoCache.get(cacheKey);
            try {
                const response = await fetch(cachedUrl, { method: 'HEAD' });
                if (response.ok) {
                    return cachedUrl;
                }
            } catch {
                acceleratorsAPI.photoCache.delete(cacheKey);
            }
        }

        const photoUrl = await acceleratorsAPI.getAcceleratorPhotoBlob(acceleratorId);

        if (photoUrl) {
            acceleratorsAPI.photoCache.set(cacheKey, photoUrl);
        }

        return photoUrl;
    },

    // Очистка кэша фото
    clearPhotoCache: (acceleratorId = null) => {
        if (acceleratorId) {
            const cacheKey = `accelerator_photo_${acceleratorId}`;
            const cachedUrl = acceleratorsAPI.photoCache.get(cacheKey);
            if (cachedUrl && cachedUrl.startsWith('blob:')) {
                URL.revokeObjectURL(cachedUrl);
            }
            acceleratorsAPI.photoCache.delete(cacheKey);
        } else {
            acceleratorsAPI.photoCache.forEach((url, key) => {
                if (url && url.startsWith('blob:')) {
                    URL.revokeObjectURL(url);
                }
            });
            acceleratorsAPI.photoCache.clear();
        }
    },

    // Загрузка и обработка фото
    processAndUploadPhoto: async (file) => {
        const validation = acceleratorsAPI.validateImage(file);
        if (!validation.valid) {
            throw new Error(validation.error);
        }

        const dataUrl = await acceleratorsAPI.fileToDataUrl(file);
        return dataUrl;
    }
};

export default acceleratorsAPI;