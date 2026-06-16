import api from './client';

const analyticsAPI = {
  // Получение общей статистики
  getOverview: async () => {
    const response = await api.get('/analytics/overview');
    return response.data;
  },

  // Получение статистики по проектам
  getProjectStats: async () => {
    const response = await api.get('/analytics/projects');
    return response.data;
  },

  // Получение статистики по событиям
  getEventStats: async () => {
    const response = await api.get('/analytics/events');
    return response.data;
  },

  // Получение статистики по университетам
  getUniversityStats: async () => {
    const response = await api.get('/analytics/universities');
    return response.data;
  },

  // Получение статистики по пользователям
  getUserStats: async () => {
    const response = await api.get('/analytics/users');
    return response.data;
  },

  // Получение данных для графика активности
  getActivityChart: async (period = 'month') => {
    const response = await api.get('/analytics/activity', { params: { period } });
    return response.data;
  },

  // Получение списков объектов
  getProjectsList: async (status = null) => {
    const params = {};
    if (status) params.status = status;
    const response = await api.get('/analytics/projects/list', { params });
    return response.data;
  },

  getEventsList: async (status = null) => {
    const params = {};
    if (status) params.status = status;
    const response = await api.get('/analytics/events/list', { params });
    return response.data;
  },

  getUniversitiesList: async (isActive = null) => {
    const params = {};
    if (isActive !== null) params.is_active = isActive;
    const response = await api.get('/analytics/universities/list', { params });
    return response.data;
  },

  getUsersList: async (role = null) => {
    const params = {};
    if (role) params.role = role;
    const response = await api.get('/analytics/users/list', { params });
    return response.data;
  }
};

export default analyticsAPI;