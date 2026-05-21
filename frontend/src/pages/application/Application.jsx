import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import acceleratorAPI from '../../api/accelerator';
import applicationFormAPI from '../../api/applicationForm';
import useRoleCheck from '../../hooks/useRoleCheck';
import '../../styles/pages/application/application.css';

const Application = () => {
  const { slug, acceleratorSlug } = useParams();
  const navigate = useNavigate();
  const [accelerator, setAccelerator] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [applicationForm, setApplicationForm] = useState({ questions: [] });
  const [isCreating, setIsCreating] = useState(false);
  const [editingQuestionId, setEditingQuestionId] = useState(null);
  const [dragFormQuestionId, setDragFormQuestionId] = useState(null);
  const [dragOverFormQuestionId, setDragOverFormQuestionId] = useState(null);
  const [newQuestion, setNewQuestion] = useState({
    text: '',
    description: '',
    question_type: 'text',
    is_required: true,
    options: [],
    optionsInput: '',
    order: 1
  });
  const [editQuestionData, setEditQuestionData] = useState({
    text: '',
    description: '',
    question_type: 'text',
    is_required: true,
    options: [],
    optionsInput: '',
    order: 1
  });

  const { isAdmin, isSuperAdmin, isLoading: roleLoading } = useRoleCheck();
  const canEdit = isAdmin || isSuperAdmin;

  useEffect(() => {
    if (slug && acceleratorSlug) {
      fetchData();
    }
  }, [slug, acceleratorSlug]);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // Получаем данные акселератора
      const accelData = await acceleratorAPI.getAccelerator(slug, acceleratorSlug);
      setAccelerator(accelData);
      
      // Получаем форму заявки (бэкенд автоматически создаст её, если не существует)
      try {
        const formData = await applicationFormAPI.getApplicationForm(slug, acceleratorSlug);
        setApplicationForm(formData);
      } catch (formErr) {
        console.error('Error fetching application form:', formErr);
        // Если ошибка, показываем пустую форму
        setApplicationForm({ id: null, accelerator_id: null, questions: [] });
        setError('Failed to load application form. Please try again.');
      }
    } catch (err) {
      console.error('Error fetching data:', err);
      setError('Failed to load accelerator data');
      setApplicationForm({ id: null, accelerator_id: null, questions: [] });
    } finally {
      setLoading(false);
    }
  };

  const showOptionsInput = (questionType) => {
    return questionType === 'select' || questionType === 'multiselect';
  };

  const handleOptionsInputChange = (e, type) => {
    const value = e.target.value;
    const optionsArray = value.split(',').map(opt => opt.trim()).filter(opt => opt);
    
    if (type === 'new') {
      setNewQuestion(prev => ({ ...prev, optionsInput: value, options: optionsArray }));
    } else {
      setEditQuestionData(prev => ({ ...prev, optionsInput: value, options: optionsArray }));
    }
  };

  const handleAddQuestion = () => {
    setIsCreating(true);
    setEditingQuestionId(null);
    setNewQuestion({
      text: '',
      description: '',
      question_type: 'text',
      is_required: true,
      options: [],
      optionsInput: '',
      order: (applicationForm?.questions?.length || 0) + 1
    });
  };

  const handleCancelCreate = () => {
    setIsCreating(false);
  };

  const handleCreateQuestion = async () => {
    try {
      if (!newQuestion.text.trim()) {
        setError('Question text is required');
        return;
      }

      const payload = {
        text: newQuestion.text.trim(),
        description: newQuestion.description.trim() || null,
        question_type: newQuestion.question_type,
        is_required: newQuestion.is_required,
        order: newQuestion.order
      };

      if (showOptionsInput(newQuestion.question_type) && newQuestion.options.length > 0) {
        payload.options = newQuestion.options;
      }

      await applicationFormAPI.addFormQuestion(slug, acceleratorSlug, payload);
      setSuccess('Question added successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchData();
      setIsCreating(false);
      setError(null);
    } catch (err) {
      console.error('Error adding question:', err);
      setError(err.response?.data?.detail || 'Failed to add question');
    }
  };

  const handleEditQuestion = (question) => {
    setEditingQuestionId(question.id);
    setIsCreating(false);
    const optionsArray = question.options || [];
    setEditQuestionData({
      text: question.text,
      description: question.description || '',
      question_type: question.question_type,
      is_required: question.is_required,
      options: optionsArray,
      optionsInput: optionsArray.join(', '),
      order: question.order
    });
  };

  const handleCancelEdit = () => {
    setEditingQuestionId(null);
  };

  const handleUpdateQuestion = async () => {
    try {
      const payload = {
        text: editQuestionData.text.trim(),
        description: editQuestionData.description.trim() || null,
        question_type: editQuestionData.question_type,
        is_required: editQuestionData.is_required
      };

      if (showOptionsInput(editQuestionData.question_type)) {
        payload.options = editQuestionData.options;
      }

      await applicationFormAPI.updateFormQuestion(slug, acceleratorSlug, editingQuestionId, payload);
      setSuccess('Question updated successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchData();
      setEditingQuestionId(null);
      setError(null);
    } catch (err) {
      console.error('Error updating question:', err);
      setError(err.response?.data?.detail || 'Failed to update question');
    }
  };

  const handleDeleteQuestion = async (questionId) => {
    if (!window.confirm('Are you sure you want to delete this question?')) return;
    
    try {
      await applicationFormAPI.deleteFormQuestion(slug, acceleratorSlug, questionId);
      setSuccess('Question deleted successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchData();
    } catch (err) {
      console.error('Error deleting question:', err);
      setError('Failed to delete question');
    }
  };

  // Drag and Drop для вопросов анкеты
  const handleFormQuestionDragStart = (e, questionId) => {
    if (!canEdit) return;
    setDragFormQuestionId(questionId);
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/plain', questionId);
    setTimeout(() => { e.target.style.opacity = '0.5'; }, 0);
  };

  const handleFormQuestionDragEnd = (e) => {
    e.target.style.opacity = '1';
    setDragFormQuestionId(null);
    setDragOverFormQuestionId(null);
  };

  const handleFormQuestionDragOver = (e, questionId) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
    if (dragFormQuestionId && dragFormQuestionId !== questionId) {
      setDragOverFormQuestionId(questionId);
    }
  };

  const handleFormQuestionDragLeave = () => {
    setDragOverFormQuestionId(null);
  };

  const handleFormQuestionDrop = async (e, targetQuestionId) => {
    e.preventDefault();
    e.stopPropagation();
    
    if (!dragFormQuestionId || dragFormQuestionId === targetQuestionId) {
      setDragFormQuestionId(null);
      setDragOverFormQuestionId(null);
      return;
    }

    const draggedQuestion = applicationForm.questions.find(q => q.id === dragFormQuestionId);
    const targetQuestion = applicationForm.questions.find(q => q.id === targetQuestionId);
    if (!draggedQuestion || !targetQuestion) return;

    const updatedQuestions = [...applicationForm.questions];
    const draggedIndex = updatedQuestions.findIndex(q => q.id === dragFormQuestionId);
    const targetIndex = updatedQuestions.findIndex(q => q.id === targetQuestionId);
    
    updatedQuestions.splice(draggedIndex, 1);
    updatedQuestions.splice(targetIndex, 0, draggedQuestion);
    
    const reorderedQuestions = updatedQuestions.map((q, index) => ({
      ...q,
      order: index + 1
    }));

    setApplicationForm(prev => ({ ...prev, questions: reorderedQuestions }));
    setDragFormQuestionId(null);
    setDragOverFormQuestionId(null);

    try {
      await applicationFormAPI.updateFormQuestion(slug, acceleratorSlug, dragFormQuestionId, { 
        order: targetQuestion.order 
      });
      setSuccess('Question order updated!');
      setTimeout(() => setSuccess(null), 2000);
    } catch (err) {
      console.error('Error updating question order:', err);
      setError('Failed to update question order');
      await fetchData();
    }
  };

  // Toggle Required status
  const handleToggleRequired = async (question) => {
    try {
      await applicationFormAPI.updateFormQuestion(slug, acceleratorSlug, question.id, {
        is_required: !question.is_required
      });
      
      setApplicationForm(prev => ({
        ...prev,
        questions: prev.questions.map(q => 
          q.id === question.id ? { ...q, is_required: !q.is_required } : q
        )
      }));
      
      setSuccess(`Question is now ${!question.is_required ? 'required' : 'optional'}!`);
      setTimeout(() => setSuccess(null), 2000);
    } catch (err) {
      console.error('Error toggling required:', err);
      setError('Failed to update question');
    }
  };

  if (loading || roleLoading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Loading application form...</p>
      </div>
    );
  }

  if (error && !accelerator) {
    return (
      <div className="profile-error-message">
        <span className="material-icons-sharp">error</span>
        <p>{error || 'Accelerator not found'}</p>
        <button onClick={() => navigate(`/university/${slug}`)} className="close-error">
          <span className="material-icons-sharp">arrow_back</span>
          Back to University
        </button>
      </div>
    );
  }

  return (
    <>
      {success && (
        <div className="profile-success-message">
          <span className="material-icons-sharp">check_circle</span>
          <p>{success}</p>
        </div>
      )}

      {error && (
        <div className="profile-error-message">
          <span className="material-icons-sharp">error</span>
          <p>{error}</p>
          <button onClick={() => setError(null)} className="close-error">
            <span className="material-icons-sharp">close</span>
          </button>
        </div>
      )}

      {/* Навигация */}
      <div className="accelerator-nav">
        <button className="accelerator-nav-btn active">
          <span className="material-icons-sharp">description</span>
          Application Form
        </button>
        <button 
          className="accelerator-nav-btn"
          onClick={() => navigate(`/university/${slug}/accelerator/${acceleratorSlug}`)}
        >
          <span className="material-icons-sharp">layers</span>
          Stages & Questions
        </button>
      </div>

      <div className="accelerator-page-header">
        <button onClick={() => navigate(`/university/${slug}`)} className="profile-cancel-btn">
          <span className="material-icons-sharp">arrow_back</span>
          Back to University
        </button>
        <h1>{accelerator?.name}</h1>
      </div>

      <div className="app-form-container">
        <div className="app-form-header">
          <div>
            <h2>Application Form</h2>
            <p className="app-form-subtitle">
              Configure the questions users will answer when applying to this accelerator.
            </p>
          </div>
          {canEdit && (
            <button className="profile-edit-btn" onClick={handleAddQuestion}>
              <span className="material-icons-sharp">add</span>
              Add Question
            </button>
          )}
        </div>

        <div className="info-banner">
          <span className="material-icons-sharp">person_search</span>
          <span>Users will also need to select a supervisor when applying.</span>
        </div>

        {isCreating && (
          <div className="app-form-create">
            <h3>New Question</h3>
            <input
              type="text"
              placeholder="Question Text *"
              value={newQuestion.text}
              onChange={(e) => setNewQuestion(prev => ({ ...prev, text: e.target.value }))}
              className="university-edit-input"
            />
            <textarea
              placeholder="Description"
              value={newQuestion.description}
              onChange={(e) => setNewQuestion(prev => ({ ...prev, description: e.target.value }))}
              className="university-edit-textarea"
              rows="2"
            />
            <select
              value={newQuestion.question_type}
              onChange={(e) => setNewQuestion(prev => ({ ...prev, question_type: e.target.value }))}
              className="university-edit-input"
            >
              <option value="text">Text</option>
              <option value="textarea">Textarea</option>
              <option value="integer">Integer</option>
              <option value="float">Float</option>
              <option value="boolean">Boolean</option>
              <option value="select">Select</option>
              <option value="multiselect">Multiselect</option>
              <option value="date">Date</option>
              <option value="file">File</option>
              <option value="url">URL</option>
            </select>

            {showOptionsInput(newQuestion.question_type) && (
              <input
                type="text"
                placeholder="Options (comma separated)"
                value={newQuestion.optionsInput}
                onChange={(e) => handleOptionsInputChange(e, 'new')}
                className="university-edit-input"
              />
            )}

            <div className="app-form-toggle">
              <span>Required:</span>
              <button 
                className={`status-toggle-btn ${newQuestion.is_required ? 'active' : 'inactive'}`}
                onClick={() => setNewQuestion(prev => ({ ...prev, is_required: !prev.is_required }))}
                type="button"
              >
                <span className="material-icons-sharp">
                  {newQuestion.is_required ? 'toggle_on' : 'toggle_off'}
                </span>
                {newQuestion.is_required ? 'Required' : 'Optional'}
              </button>
            </div>

            <div className="app-form-actions">
              <button className="profile-cancel-btn" onClick={handleCancelCreate}>
                Cancel
              </button>
              <button className="profile-save-btn" onClick={handleCreateQuestion}>
                Add
              </button>
            </div>
          </div>
        )}

        {applicationForm?.questions?.length > 0 ? (
          <div className="app-form-questions">
            {applicationForm.questions.map(question => (
              editingQuestionId === question.id ? (
                <div key={question.id} className="app-form-question-card edit-mode">
                  <div className="app-form-edit">
                    <h4>Edit Question</h4>
                    <input
                      type="text"
                      placeholder="Question Text *"
                      value={editQuestionData.text}
                      onChange={(e) => setEditQuestionData(prev => ({ ...prev, text: e.target.value }))}
                      className="university-edit-input"
                    />
                    <textarea
                      placeholder="Description"
                      value={editQuestionData.description}
                      onChange={(e) => setEditQuestionData(prev => ({ ...prev, description: e.target.value }))}
                      className="university-edit-textarea"
                      rows="2"
                    />
                    <select
                      value={editQuestionData.question_type}
                      onChange={(e) => setEditQuestionData(prev => ({ ...prev, question_type: e.target.value }))}
                      className="university-edit-input"
                    >
                      <option value="text">Text</option>
                      <option value="textarea">Textarea</option>
                      <option value="integer">Integer</option>
                      <option value="float">Float</option>
                      <option value="boolean">Boolean</option>
                      <option value="select">Select</option>
                      <option value="multiselect">Multiselect</option>
                      <option value="date">Date</option>
                      <option value="file">File</option>
                      <option value="url">URL</option>
                    </select>

                    {showOptionsInput(editQuestionData.question_type) && (
                      <input
                        type="text"
                        placeholder="Options (comma separated)"
                        value={editQuestionData.optionsInput}
                        onChange={(e) => handleOptionsInputChange(e, 'edit')}
                        className="university-edit-input"
                      />
                    )}

                    <div className="app-form-toggle">
                      <span>Required:</span>
                      <button 
                        className={`status-toggle-btn ${editQuestionData.is_required ? 'active' : 'inactive'}`}
                        onClick={() => setEditQuestionData(prev => ({ ...prev, is_required: !prev.is_required }))}
                        type="button"
                      >
                        <span className="material-icons-sharp">
                          {editQuestionData.is_required ? 'toggle_on' : 'toggle_off'}
                        </span>
                        {editQuestionData.is_required ? 'Required' : 'Optional'}
                      </button>
                    </div>

                    <div className="app-form-actions">
                      <button className="profile-cancel-btn" onClick={handleCancelEdit}>
                        Cancel
                      </button>
                      <button className="profile-save-btn" onClick={handleUpdateQuestion}>
                        Save
                      </button>
                    </div>
                  </div>
                </div>
              ) : (
                <div 
                  key={question.id} 
                  className={`app-form-question-card ${dragOverFormQuestionId === question.id ? 'drag-over' : ''} ${canEdit ? 'draggable' : ''}`}
                  draggable={canEdit}
                  onDragStart={(e) => handleFormQuestionDragStart(e, question.id)}
                  onDragEnd={handleFormQuestionDragEnd}
                  onDragOver={(e) => handleFormQuestionDragOver(e, question.id)}
                  onDragLeave={handleFormQuestionDragLeave}
                  onDrop={(e) => handleFormQuestionDrop(e, question.id)}
                >
                  <div className="app-form-question-info">
                    {canEdit && (
                      <span className="drag-handle" title="Drag to reorder">
                        <span className="material-icons-sharp">drag_indicator</span>
                      </span>
                    )}
                    <span className="question-order-badge">{question.order}</span>
                    <div>
                      <span className="app-form-question-text">{question.text}</span>
                      <div className="app-form-question-meta">
                        <span className="question-type-badge">{question.question_type}</span>
                        {canEdit ? (
                          <button 
                            className={`status-toggle-btn ${question.is_required ? 'active' : 'inactive'}`}
                            onClick={(e) => { e.stopPropagation(); handleToggleRequired(question); }}
                            type="button"
                          >
                            <span className="material-icons-sharp">
                              {question.is_required ? 'toggle_on' : 'toggle_off'}
                            </span>
                            {question.is_required ? 'Required' : 'Optional'}
                          </button>
                        ) : (
                          question.is_required && <span className="question-required-badge">Required</span>
                        )}
                        {question.options?.length > 0 && (
                          <span className="question-options-badge">{question.options.length} options</span>
                        )}
                      </div>
                    </div>
                  </div>
                  {canEdit && (
                    <div className="app-form-question-actions">
                      <button className="stage-action-btn" onClick={() => handleEditQuestion(question)} title="Edit">
                        <span className="material-icons-sharp">edit</span>
                      </button>
                      <button className="stage-action-btn delete" onClick={() => handleDeleteQuestion(question.id)} title="Delete">
                        <span className="material-icons-sharp">delete</span>
                      </button>
                    </div>
                  )}
                </div>
              )
            ))}
          </div>
        ) : (
          !isCreating && (
            <div className="app-form-empty">
              <span className="material-icons-sharp">help_outline</span>
              <p>No application questions yet. Add questions that users will answer when applying.</p>
            </div>
          )
        )}
      </div>
    </>
  );
};

export default Application;