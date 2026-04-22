import api from './client';

export const acceleratorsAPI = {
    getAccelerators: async (skip = 0, limit = 100, isActive = null) => {
        const params = { skip, limit };
        if (isActive !== null) {
            params.is_active = isActive;
        }
        const response = await api.get('/accelerators/', { params });
        return response.data;
    },

    searchAccelerators: async (searchTerm, skip = 0, limit = 100, isActive = null) => {
        const params = { skip, limit };
        if (searchTerm) {
            params.search_term = searchTerm;
        }
        if (isActive !== null) {
            params.is_active = isActive;
        }
        const response = await api.get('/accelerators/search', { params });
        return response.data;
    },

    getAcceleratorsBySlug: async (region, abbreviation, university) => {
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}`;
        const response = await api.get(url);
        return response.data;
    },

    getAcceleratorBySlugAndLocalId: async (region, abbreviation, university, localId) => {
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}`;
        const response = await api.get(url);
        return response.data;
    },

    createAccelerator: async (acceleratorData) => {
        const response = await api.post('/accelerators/', acceleratorData);
        return response.data;
    },

    updateAcceleratorBySlugAndLocalId: async (region, abbreviation, university, localId, acceleratorData) => {
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}`;
        const response = await api.put(url, acceleratorData);
        return response.data;
    },

    deleteAcceleratorBySlugAndLocalId: async (region, abbreviation, university, localId) => {
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}`;
        const response = await api.delete(url);
        return response.data;
    },

    toggleAcceleratorStatusBySlugAndLocalId: async (region, abbreviation, university, localId) => {
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}/toggle-status`;
        const response = await api.patch(url);
        return response.data;
    },

    getAcceleratorPhotoBlobBySlugAndLocalId: async (region, abbreviation, university, localId) => {
        try {
            const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}/photo`;
            const response = await api.get(url, { responseType: 'blob' });
            return URL.createObjectURL(response.data);
        } catch (error) {
            if (error.response?.status === 404) return null;
            throw error;
        }
    },

    uploadAcceleratorPhotoBySlugAndLocalId: async (region, abbreviation, university, localId, file) => {
        const formData = new FormData();
        formData.append('file', file);
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}/photo`;
        const response = await api.put(url, formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        });
        return response.data;
    },

    deleteAcceleratorPhotoBySlugAndLocalId: async (region, abbreviation, university, localId) => {
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}/photo`;
        const response = await api.delete(url);
        return response.data;
    },

    getAcceleratorLogoBlobBySlugAndLocalId: async (region, abbreviation, university, localId) => {
        try {
            const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}/logo`;
            const response = await api.get(url, { responseType: 'blob' });
            return URL.createObjectURL(response.data);
        } catch (error) {
            if (error.response?.status === 404) return null;
            throw error;
        }
    },

    uploadAcceleratorLogoBySlugAndLocalId: async (region, abbreviation, university, localId, file) => {
        const formData = new FormData();
        formData.append('file', file);
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}/logo`;
        const response = await api.put(url, formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        });
        return response.data;
    },

    deleteAcceleratorLogoBySlugAndLocalId: async (region, abbreviation, university, localId) => {
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}/logo`;
        const response = await api.delete(url);
        return response.data;
    },

    getAcceleratorAdminsBySlugAndLocalId: async (region, abbreviation, university, localId) => {
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}/admins`;
        const response = await api.get(url);
        return response.data;
    },

    addAcceleratorAdminBySlugAndLocalId: async (region, abbreviation, university, localId, userId) => {
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}/admins/${userId}`;
        const response = await api.post(url);
        return response.data;
    },

    removeAcceleratorAdminBySlugAndLocalId: async (region, abbreviation, university, localId, userId) => {
        const url = `/accelerators/${encodeURIComponent(region)}/${encodeURIComponent(abbreviation)}/${encodeURIComponent(university)}/${localId}/admins/${userId}`;
        const response = await api.delete(url);
        return response.data;
    },

    validateImage: (file) => {
        const validTypes = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp'];
        const maxSize = 5 * 1024 * 1024;
        if (!file) return { valid: false, error: 'No file selected' };
        if (!validTypes.includes(file.type)) return { valid: false, error: 'Please select a valid image file (JPEG, PNG, WEBP)' };
        if (file.size > maxSize) return { valid: false, error: 'File size should be less than 5MB' };
        return { valid: true, error: null };
    },

    fileToDataUrl: (file) => {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = (event) => resolve(event.target.result);
            reader.onerror = (error) => reject(error);
            reader.readAsDataURL(file);
        });
    },

    processAndUploadPhoto: async (file) => {
        const validation = acceleratorsAPI.validateImage(file);
        if (!validation.valid) throw new Error(validation.error);
        return await acceleratorsAPI.fileToDataUrl(file);
    },

    photoCache: new Map(),

    loadAcceleratorPhotoWithCache: async (region, abbreviation, university, localId, forceReload = false) => {
        const cacheKey = `accelerator_photo_${region}_${abbreviation}_${university}_${localId}`;
        if (!forceReload && acceleratorsAPI.photoCache.has(cacheKey)) {
            const cachedUrl = acceleratorsAPI.photoCache.get(cacheKey);
            try {
                const response = await fetch(cachedUrl, { method: 'HEAD' });
                if (response.ok) return cachedUrl;
            } catch { acceleratorsAPI.photoCache.delete(cacheKey); }
        }
        const photoUrl = await acceleratorsAPI.getAcceleratorPhotoBlobBySlugAndLocalId(region, abbreviation, university, localId);
        if (photoUrl) acceleratorsAPI.photoCache.set(cacheKey, photoUrl);
        return photoUrl;
    },

    clearPhotoCache: (region = null, abbreviation = null, university = null, localId = null) => {
        if (region && abbreviation && university && localId) {
            const cacheKey = `accelerator_photo_${region}_${abbreviation}_${university}_${localId}`;
            const cachedUrl = acceleratorsAPI.photoCache.get(cacheKey);
            if (cachedUrl?.startsWith('blob:')) URL.revokeObjectURL(cachedUrl);
            acceleratorsAPI.photoCache.delete(cacheKey);
        } else {
            acceleratorsAPI.photoCache.forEach((url) => {
                if (url?.startsWith('blob:')) URL.revokeObjectURL(url);
            });
            acceleratorsAPI.photoCache.clear();
        }
    }
};

export default acceleratorsAPI;