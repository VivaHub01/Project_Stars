import api from './client';

export const universitiesAPI = {
    // Получение списка всех университетов
    getUniversities: async (skip = 0, limit = 100, isActive = null) => {
        const params = { skip, limit };
        if (isActive !== null) params.is_active = isActive;
        
        const response = await api.get('/university/', { params });
        return response.data;
    },

    // Получение университетов по региону
    getUniversitiesByRegion: async (region, skip = 0, limit = 100) => {
        const response = await api.get(`/university/region/${region}`, {
            params: { skip, limit }
        });
        return response.data;
    },

    // Получение университета по slug
    getUniversity: async (slug) => {
        const response = await api.get(`/university/${slug}`);
        return response.data;
    },

    // Получение детальной информации об университете
    getUniversityDetail: async (slug) => {
        const response = await api.get(`/university/${slug}/detail`);
        return response.data;
    },

    // Получение админов университета
    getUniversityAdmins: async (slug) => {
        const response = await api.get(`/university/${slug}/admins`);
        return response.data;
    },

    // Получение супервайзеров университета
    getUniversitySupervisors: async (slug) => {
        const response = await api.get(`/university/${slug}/supervisors`);
        return response.data;
    },

    // Создание нового университета (только admin/superadmin)
    createUniversity: async (universityData) => {
        const response = await api.post('/university/', universityData);
        return response.data;
    },

    // Обновление университета (только admin/superadmin)
    updateUniversity: async (slug, universityData) => {
        const response = await api.put(`/university/${slug}`, universityData);
        return response.data;
    },

    // Удаление университета (только superadmin)
    deleteUniversity: async (slug) => {
        const response = await api.delete(`/university/${slug}`);
        return response.data;
    },

    // Получение фото университета как blob
    getUniversityPhotoBlob: async (slug) => {
        try {
            const response = await api.get(`/university/${slug}/photo`, {
                responseType: 'blob'
            });
            return URL.createObjectURL(response.data);
        } catch (error) {
            if (error.response?.status === 404) {
                return null;
            }
            console.error('Error loading university photo:', error);
            throw error;
        }
    },

    // Получение URL фото университета
    getUniversityPhotoUrl: (slug) => {
        return `${api.defaults.baseURL}/university/${slug}/photo`;
    },

    // Загрузка фото университета (только admin/superadmin)
    uploadUniversityPhoto: async (slug, file) => {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await api.put(`/university/${slug}/photo`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },

    // Удаление фото университета (только admin/superadmin)
    deleteUniversityPhoto: async (slug) => {
        const response = await api.delete(`/university/${slug}/photo`);
        return response.data;
    },

    // Получение логотипа университета как blob
    getUniversityLogoBlob: async (slug) => {
        try {
            const response = await api.get(`/university/${slug}/logo`, {
                responseType: 'blob'
            });
            return URL.createObjectURL(response.data);
        } catch (error) {
            if (error.response?.status === 404) {
                return null;
            }
            console.error('Error loading university logo:', error);
            throw error;
        }
    },

    // Получение URL логотипа университета
    getUniversityLogoUrl: (slug) => {
        return `${api.defaults.baseURL}/university/${slug}/logo`;
    },

    // Загрузка логотипа университета (только admin/superadmin)
    uploadUniversityLogo: async (slug, file) => {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await api.put(`/university/${slug}/logo`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },

    // Удаление логотипа университета (только admin/superadmin)
    deleteUniversityLogo: async (slug) => {
        const response = await api.delete(`/university/${slug}/logo`);
        return response.data;
    },

    // Добавление супервайзера к университету (только admin/superadmin)
    addSupervisor: async (slug, userEmail) => {
        const response = await api.post(`/university/${slug}/supervisors/${userEmail}`);
        return response.data;
    },

    // Удаление супервайзера из университета (только admin/superadmin)
    removeSupervisor: async (slug, supervisorId) => {
        const response = await api.delete(`/university/${slug}/supervisors/${supervisorId}`);
        return response.data;
    },

    toggleSupervisorStatus: async (slug, userEmail) => {
        const response = await api.put(`/university/${slug}/supervisors/${userEmail}/toggle-status`);
        return response.data;
    },

    // Добавление админа к университету (только superadmin)
    addAdmin: async (slug, userId) => {
        const response = await api.post(`/university/${slug}/admins/${userId}`);
        return response.data;
    },

    // Удаление админа из университета (только superadmin)
    removeAdmin: async (slug, userId) => {
        const response = await api.delete(`/university/${slug}/admins/${userId}`);
        return response.data;
    },

    // Вспомогательная функция для валидации изображений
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

    // Кэш для blob URL
    photoCache: new Map(),
    logoCache: new Map(),

    // Загрузка фото с кэшированием
    loadUniversityPhotoWithCache: async (slug, forceReload = false) => {
        const cacheKey = `photo_${slug}`;
        
        if (!forceReload && universitiesAPI.photoCache.has(cacheKey)) {
            const cachedUrl = universitiesAPI.photoCache.get(cacheKey);
            try {
                const response = await fetch(cachedUrl, { method: 'HEAD' });
                if (response.ok) {
                    return cachedUrl;
                }
            } catch {
                universitiesAPI.photoCache.delete(cacheKey);
            }
        }

        const photoUrl = await universitiesAPI.getUniversityPhotoBlob(slug);
        if (photoUrl) {
            universitiesAPI.photoCache.set(cacheKey, photoUrl);
        }
        return photoUrl;
    },

    // Загрузка логотипа с кэшированием
    loadUniversityLogoWithCache: async (slug, forceReload = false) => {
        const cacheKey = `logo_${slug}`;
        
        if (!forceReload && universitiesAPI.logoCache.has(cacheKey)) {
            const cachedUrl = universitiesAPI.logoCache.get(cacheKey);
            try {
                const response = await fetch(cachedUrl, { method: 'HEAD' });
                if (response.ok) {
                    return cachedUrl;
                }
            } catch {
                universitiesAPI.logoCache.delete(cacheKey);
            }
        }

        const logoUrl = await universitiesAPI.getUniversityLogoBlob(slug);
        if (logoUrl) {
            universitiesAPI.logoCache.set(cacheKey, logoUrl);
        }
        return logoUrl;
    },

    // Очистка кэша
    clearCache: (slug = null) => {
        if (slug) {
            // Очистка кэша фото
            const photoKey = `photo_${slug}`;
            const cachedPhoto = universitiesAPI.photoCache.get(photoKey);
            if (cachedPhoto?.startsWith('blob:')) {
                URL.revokeObjectURL(cachedPhoto);
            }
            universitiesAPI.photoCache.delete(photoKey);

            // Очистка кэша логотипа
            const logoKey = `logo_${slug}`;
            const cachedLogo = universitiesAPI.logoCache.get(logoKey);
            if (cachedLogo?.startsWith('blob:')) {
                URL.revokeObjectURL(cachedLogo);
            }
            universitiesAPI.logoCache.delete(logoKey);
        } else {
            // Очистка всего кэша
            universitiesAPI.photoCache.forEach(url => {
                if (url?.startsWith('blob:')) URL.revokeObjectURL(url);
            });
            universitiesAPI.photoCache.clear();
            
            universitiesAPI.logoCache.forEach(url => {
                if (url?.startsWith('blob:')) URL.revokeObjectURL(url);
            });
            universitiesAPI.logoCache.clear();
        }
    },

    // Загрузка и обработка изображения
    processAndUploadImage: async (file, slug, type = 'photo') => {
        const validation = universitiesAPI.validateImage(file);
        if (!validation.valid) {
            throw new Error(validation.error);
        }

        let response;
        if (type === 'photo') {
            response = await universitiesAPI.uploadUniversityPhoto(slug, file);
            // Очищаем кэш для обновления
            universitiesAPI.clearCache(slug);
        } else if (type === 'logo') {
            response = await universitiesAPI.uploadUniversityLogo(slug, file);
            // Очищаем кэш для обновления
            universitiesAPI.clearCache(slug);
        } else {
            throw new Error('Invalid image type');
        }

        return response;
    },

    // Получение статистики университета (заглушка, можно расширить)
    getUniversityStats: async (slug) => {
        try {
            const [detail, admins, supervisors] = await Promise.all([
                universitiesAPI.getUniversityDetail(slug),
                universitiesAPI.getUniversityAdmins(slug),
                universitiesAPI.getUniversitySupervisors(slug)
            ]);

            return {
                ...detail,
                adminsCount: admins?.admins?.length || 0,
                supervisorsCount: supervisors?.supervisors?.length || 0,
                admins: admins?.admins || [],
                supervisors: supervisors?.supervisors || []
            };
        } catch (error) {
            console.error('Error loading university stats:', error);
            throw error;
        }
    }
};

export default universitiesAPI;