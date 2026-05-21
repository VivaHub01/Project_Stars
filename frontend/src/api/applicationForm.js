import api from './client';

const applicationFormAPI = {
  getApplicationForm: async (universitySlug, acceleratorSlug) => {
    const response = await api.get(
      `/university/${universitySlug}/accelerator/${acceleratorSlug}/application-form/`
    );
    return response.data;
  },

  addFormQuestion: async (universitySlug, acceleratorSlug, questionData) => {
    const response = await api.post(
      `/university/${universitySlug}/accelerator/${acceleratorSlug}/application-form/questions/`,
      questionData
    );
    return response.data;
  },

  updateFormQuestion: async (universitySlug, acceleratorSlug, questionId, updateData) => {
    const response = await api.put(
      `/university/${universitySlug}/accelerator/${acceleratorSlug}/application-form/questions/${questionId}/`,
      updateData
    );
    return response.data;
  },

  deleteFormQuestion: async (universitySlug, acceleratorSlug, questionId) => {
    const response = await api.delete(
      `/university/${universitySlug}/accelerator/${acceleratorSlug}/application-form/questions/${questionId}/`
    );
    return response.data;
  }
};

export default applicationFormAPI;