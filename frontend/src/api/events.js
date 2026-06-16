import api from './client';

const eventsAPI = {
  // Получение событий университета
  getUniversityEvents: async (universitySlug, skip = 0, limit = 100) => {
    const response = await api.get(`/events/university/${universitySlug}`, {
      params: { skip, limit }
    });
    return response.data;
  },

  // Получение всех событий (без фильтрации по университету)
  getAllEvents: async (skip = 0, limit = 100) => {
    const response = await api.get('/events', {
      params: { skip, limit }
    });
    return response.data;
  },

  // Получение предстоящих событий
  getUpcomingEvents: async (universitySlug, skip = 0, limit = 100) => {
    const response = await api.get(`/events/university/${universitySlug}/upcoming`, {
      params: { skip, limit }
    });
    return response.data;
  },

  // Получение событий по дате (для календаря)
  getEventsByDateRange: async (universitySlug, startDate, endDate) => {
    const response = await api.get(`/events/university/${universitySlug}/calendar`, {
      params: { 
        start_date: startDate.toISOString(),
        end_date: endDate.toISOString()
      }
    });
    return response.data;
  },

  // Получение события по ID
  getEvent: async (eventId) => {
    const response = await api.get(`/events/${eventId}`);
    return response.data;
  },

  // Создание события (supervisor/admin)
  createEvent: async (universitySlug, eventData) => {
    const response = await api.post(`/events/university/${universitySlug}`, eventData);
    return response.data;
  },

  // Обновление события (supervisor/admin)
  updateEvent: async (eventId, eventData) => {
    const response = await api.put(`/events/${eventId}`, eventData);
    return response.data;
  },

  // Удаление события (supervisor/admin)
  deleteEvent: async (eventId) => {
    const response = await api.delete(`/events/${eventId}`);
    return response.data;
  },

  // Регистрация на событие
  registerForEvent: async (eventId) => {
    const response = await api.post(`/events/${eventId}/register`);
    return response.data;
  },

  // Отмена регистрации
  unregisterFromEvent: async (eventId) => {
    const response = await api.post(`/events/${eventId}/unregister`);
    return response.data;
  },

  // Получение участников события
  getEventParticipants: async (eventId, skip = 0, limit = 100) => {
    const response = await api.get(`/events/${eventId}/participants`, {
      params: { skip, limit }
    });
    return response.data;
  },

  // Загрузка изображения события
  uploadEventImage: async (eventId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.put(`/events/${eventId}/image`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
    return response.data;
  },

  // Получение URL изображения события
  getEventImageUrl: (eventId) => {
    return `${api.defaults.baseURL}/events/${eventId}/image`;
  },

  // Получение изображения события как blob
  getEventImageBlob: async (eventId) => {
    try {
      const response = await api.get(`/events/${eventId}/image`, {
        responseType: 'blob'
      });
      return URL.createObjectURL(response.data);
    } catch (error) {
      if (error.response?.status === 404) {
        return null;
      }
      console.error('Error loading event image:', error);
      throw error;
    }
  },

  // Загрузка изображения с кэшированием
  loadEventImageWithCache: async (eventId, forceReload = false) => {
    const cacheKey = `event_image_${eventId}`;
    
    if (!forceReload && eventsAPI.imageCache.has(cacheKey)) {
      const cachedUrl = eventsAPI.imageCache.get(cacheKey);
      try {
        const response = await fetch(cachedUrl, { method: 'HEAD' });
        if (response.ok) {
          return cachedUrl;
        }
      } catch {
        eventsAPI.imageCache.delete(cacheKey);
      }
    }

    const imageUrl = await eventsAPI.getEventImageBlob(eventId);
    if (imageUrl) {
      eventsAPI.imageCache.set(cacheKey, imageUrl);
    }
    return imageUrl;
  },

  // Очистка кэша изображений
  clearCache: (eventId = null) => {
    if (eventId) {
      const cacheKey = `event_image_${eventId}`;
      const cachedUrl = eventsAPI.imageCache.get(cacheKey);
      if (cachedUrl && cachedUrl.startsWith('blob:')) {
        URL.revokeObjectURL(cachedUrl);
      }
      eventsAPI.imageCache.delete(cacheKey);
    } else {
      eventsAPI.imageCache.forEach((url, key) => {
        if (url && url.startsWith('blob:')) {
          URL.revokeObjectURL(url);
        }
      });
      eventsAPI.imageCache.clear();
    }
  },

  // Кэш для изображений
  imageCache: new Map()
};

export default eventsAPI;