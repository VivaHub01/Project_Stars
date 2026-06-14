import api from './client';

const eventsAPI = {
  getUniversityEvents: async (universitySlug, skip = 0, limit = 100) => {
    const response = await api.get(`/events/university/${universitySlug}`, {
      params: { skip, limit }
    });
    return response.data;
  },

  getUpcomingEvents: async (universitySlug, skip = 0, limit = 100) => {
    const response = await api.get(`/events/university/${universitySlug}/upcoming`, {
      params: { skip, limit }
    });
    return response.data;
  },

  getEventsByDateRange: async (universitySlug, startDate, endDate) => {
    const response = await api.get(`/events/university/${universitySlug}/calendar`, {
      params: { 
        start_date: startDate.toISOString(),
        end_date: endDate.toISOString()
      }
    });
    return response.data;
  },

  getEvent: async (eventId) => {
    const response = await api.get(`/events/${eventId}`);
    return response.data;
  },

  createEvent: async (universitySlug, eventData) => {
    const response = await api.post(`/events/university/${universitySlug}`, eventData);
    return response.data;
  },

  updateEvent: async (eventId, eventData) => {
    const response = await api.put(`/events/${eventId}`, eventData);
    return response.data;
  },

  deleteEvent: async (eventId) => {
    const response = await api.delete(`/events/${eventId}`);
    return response.data;
  },

  registerForEvent: async (eventId) => {
    const response = await api.post(`/events/${eventId}/register`);
    return response.data;
  },

  unregisterFromEvent: async (eventId) => {
    const response = await api.post(`/events/${eventId}/unregister`);
    return response.data;
  },

  getEventParticipants: async (eventId, skip = 0, limit = 100) => {
    const response = await api.get(`/events/${eventId}/participants`, {
      params: { skip, limit }
    });
    return response.data;
  },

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

  getEventImageUrl: (eventId) => {
    return `${api.defaults.baseURL}/events/${eventId}/image`;
  },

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

  imageCache: new Map()
};

export default eventsAPI;