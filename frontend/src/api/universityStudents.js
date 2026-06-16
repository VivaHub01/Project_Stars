import api from './client';

const universityStudentsAPI = {
  // Получить статус привязки текущего пользователя
    getUserStatus: async (universitySlug) => {
    const response = await api.get(`/university/${universitySlug}/students/status`);
    return response.data;
    },

  // Получить статус привязки для конкретного университета
  getUserUniversityStatus: async (universitySlug) => {
    const response = await api.get(`/university/${universitySlug}/students/status`);
    return response.data;
  },

  // Подать заявку на прикрепление к университету
  applyToUniversity: async (universitySlug, applicationData) => {
    const response = await api.post(`/university/${universitySlug}/students/apply`, applicationData);
    return response.data;
  },

  // Получить список заявок университета (для супервайзера)
  getUniversityApplications: async (universitySlug, status = null) => {
    const params = {};
    if (status) params.status = status;
    const response = await api.get(`/university/${universitySlug}/students/applications`, { params });
    return response.data;
  },

  // Рассмотреть заявку (для супервайзера)
  reviewApplication: async (universitySlug, applicationId, reviewData) => {
    const response = await api.post(
      `/university/${universitySlug}/students/applications/${applicationId}/review`,
      reviewData
    );
    return response.data;
  },

  // Открепиться от университета
  detachFromUniversity: async () => {
    const response = await api.delete('/university/students/detach');
    return response.data;
  }
};

export default universityStudentsAPI;