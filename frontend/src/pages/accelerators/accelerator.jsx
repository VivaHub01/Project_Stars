import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import acceleratorAPI from '../../api/accelerator';
import stageAPI from '../../api/stage';
import questionAPI from '../../api/question';
import useRoleCheck from '../../hooks/useRoleCheck';
import '../../styles/pages/accelerators/accelerator.css';

const Accelerator = () => {
  const { slug, acceleratorSlug } = useParams();
  const navigate = useNavigate();
  const [accelerator, setAccelerator] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [isCreatingStage, setIsCreatingStage] = useState(false);
  const [editingStageId, setEditingStageId] = useState(null);
  const [editStageData, setEditStageData] = useState({
    name: '',
    description: '',
    requires_supervisor_review: false
  });
  const [newStage, setNewStage] = useState({
    name: '',
    description: '',
    requires_supervisor_review: false,
    is_active: true
  });
  const [isCreatingQuestion, setIsCreatingQuestion] = useState(false);
  const [editingQuestionId, setEditingQuestionId] = useState(null);
  const [editQuestionData, setEditQuestionData] = useState({
    text: '',
    description: '',
    question_type: 'text',
    is_required: true,
    options: [],
    optionsInput: '',
    validation_rules: null
  });
  const [selectedStageForQuestion, setSelectedStageForQuestion] = useState(null);
  const [newQuestion, setNewQuestion] = useState({
    text: '',
    description: '',
    question_type: 'text',
    is_required: true,
    options: [],
    optionsInput: '',
    validation_rules: null
  });
  const [dragStageId, setDragStageId] = useState(null);
  const [dragOverStageId, setDragOverStageId] = useState(null);
  const [dragQuestionId, setDragQuestionId] = useState(null);
  const [dragOverQuestionId, setDragOverQuestionId] = useState(null);

  const { isAdmin, isSuperAdmin, isLoading: roleLoading } = useRoleCheck();
  const canEdit = isAdmin || isSuperAdmin;

  useEffect(() => {
    if (slug && acceleratorSlug) {
      fetchAccelerator();
    }
  }, [slug, acceleratorSlug]);

  const fetchAccelerator = async () => {
    try {
      setLoading(true);
      const data = await acceleratorAPI.getAccelerator(slug, acceleratorSlug);
      setAccelerator(data);
    } catch (err) {
      console.error('Error fetching accelerator:', err);
      setError('Accelerator not found');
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
      setNewQuestion(prev => ({
        ...prev,
        optionsInput: value,
        options: optionsArray
      }));
    } else {
      setEditQuestionData(prev => ({
        ...prev,
        optionsInput: value,
        options: optionsArray
      }));
    }
  };

  // Stage handlers
  const handleCreateStageClick = () => {
    setIsCreatingStage(true);
    setEditingStageId(null);
    setNewStage({
      name: '',
      description: '',
      requires_supervisor_review: false,
      is_active: true
    });
  };

  const handleCancelCreateStage = () => {
    setIsCreatingStage(false);
  };

  const handleStageInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setNewStage(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleCreateStage = async () => {
    try {
      if (!newStage.name.trim()) {
        setError('Stage name is required');
        return;
      }

      const stagesCount = accelerator?.stages?.length || 0;

      await stageAPI.createStage(slug, acceleratorSlug, {
        ...newStage,
        name: newStage.name.trim(),
        description: newStage.description.trim() || null,
        order: stagesCount + 1
      });

      setSuccess('Stage created successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerator();
      setIsCreatingStage(false);
      setError(null);
    } catch (err) {
      console.error('Error creating stage:', err);
      setError(err.response?.data?.detail || 'Failed to create stage');
    }
  };

  const handleEditStageClick = (stage) => {
    setEditingStageId(stage.id);
    setIsCreatingStage(false);
    setEditStageData({
      name: stage.name,
      description: stage.description || '',
      requires_supervisor_review: stage.requires_supervisor_review
    });
  };

  const handleCancelEditStage = () => {
    setEditingStageId(null);
  };

  const handleEditStageInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setEditStageData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleUpdateStage = async () => {
    try {
      if (!editStageData.name.trim()) {
        setError('Stage name is required');
        return;
      }

      await stageAPI.updateStage(slug, acceleratorSlug, editingStageId, {
        name: editStageData.name.trim(),
        description: editStageData.description.trim() || null,
        requires_supervisor_review: editStageData.requires_supervisor_review
      });

      setSuccess('Stage updated successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerator();
      setEditingStageId(null);
      setError(null);
    } catch (err) {
      console.error('Error updating stage:', err);
      setError(err.response?.data?.detail || 'Failed to update stage');
    }
  };

  const handleDeleteStage = async (stageId) => {
    if (!window.confirm('Are you sure you want to delete this stage?')) return;

    try {
      await stageAPI.deleteStage(slug, acceleratorSlug, stageId);
      setSuccess('Stage deleted successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerator();
    } catch (err) {
      console.error('Error deleting stage:', err);
      setError('Failed to delete stage');
    }
  };

  const handleToggleStageReview = async (stage) => {
    try {
      await stageAPI.updateStage(slug, acceleratorSlug, stage.id, {
        requires_supervisor_review: !stage.requires_supervisor_review
      });
      
      setAccelerator(prev => ({
        ...prev,
        stages: prev.stages.map(s => 
          s.id === stage.id 
            ? { ...s, requires_supervisor_review: !s.requires_supervisor_review }
            : s
        )
      }));
      
      setSuccess(`Stage review ${!stage.requires_supervisor_review ? 'enabled' : 'disabled'} successfully!`);
      setTimeout(() => setSuccess(null), 3000);
    } catch (err) {
      console.error('Error toggling stage review:', err);
      setError('Failed to update stage');
    }
  };

  // Question handlers
  const handleAddQuestionClick = (stage) => {
    setSelectedStageForQuestion(stage);
    setIsCreatingQuestion(true);
    setEditingQuestionId(null);
    setNewQuestion({
      text: '',
      description: '',
      question_type: 'text',
      is_required: true,
      options: [],
      optionsInput: '',
      validation_rules: null
    });
  };

  const handleCancelCreateQuestion = () => {
    setIsCreatingQuestion(false);
    setSelectedStageForQuestion(null);
  };

  const handleQuestionInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    
    if (name === 'question_type' && !showOptionsInput(value)) {
      setNewQuestion(prev => ({
        ...prev,
        [name]: value,
        options: [],
        optionsInput: ''
      }));
    } else {
      setNewQuestion(prev => ({
        ...prev,
        [name]: type === 'checkbox' ? checked : value
      }));
    }
  };

  const handleCreateQuestion = async () => {
    try {
      if (!newQuestion.text.trim()) {
        setError('Question text is required');
        return;
      }

      const questionsCount = selectedStageForQuestion?.questions?.length || 0;

      const questionPayload = {
        text: newQuestion.text.trim(),
        description: newQuestion.description.trim() || null,
        question_type: newQuestion.question_type,
        is_required: newQuestion.is_required,
        order: questionsCount + 1
      };

      if (showOptionsInput(newQuestion.question_type) && newQuestion.options.length > 0) {
        questionPayload.options = newQuestion.options;
      }

      await questionAPI.addQuestion(
        slug,
        acceleratorSlug,
        selectedStageForQuestion.id,
        questionPayload
      );

      setSuccess('Question added successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerator();
      setIsCreatingQuestion(false);
      setSelectedStageForQuestion(null);
      setError(null);
    } catch (err) {
      console.error('Error adding question:', err);
      setError(err.response?.data?.detail || 'Failed to add question');
    }
  };

  const handleEditQuestionClick = (question) => {
    setEditingQuestionId(question.id);
    setIsCreatingQuestion(false);
    const optionsArray = question.options || [];
    setEditQuestionData({
      text: question.text,
      description: question.description || '',
      question_type: question.question_type,
      is_required: question.is_required,
      options: optionsArray,
      optionsInput: optionsArray.join(', '),
      validation_rules: question.validation_rules || null
    });
  };

  const handleCancelEditQuestion = () => {
    setEditingQuestionId(null);
  };

  const handleEditQuestionInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    
    if (name === 'question_type' && !showOptionsInput(value)) {
      setEditQuestionData(prev => ({
        ...prev,
        [name]: value,
        options: [],
        optionsInput: ''
      }));
    } else {
      setEditQuestionData(prev => ({
        ...prev,
        [name]: type === 'checkbox' ? checked : value
      }));
    }
  };

  const handleUpdateQuestion = async () => {
    try {
      if (!editQuestionData.text.trim()) {
        setError('Question text is required');
        return;
      }

      const questionPayload = {
        text: editQuestionData.text.trim(),
        description: editQuestionData.description.trim() || null,
        question_type: editQuestionData.question_type,
        is_required: editQuestionData.is_required
      };

      if (showOptionsInput(editQuestionData.question_type)) {
        questionPayload.options = editQuestionData.options;
      } else {
        questionPayload.options = null;
      }

      await questionAPI.updateQuestion(slug, acceleratorSlug, editingQuestionId, questionPayload);

      setSuccess('Question updated successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerator();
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
      await questionAPI.deleteQuestion(slug, acceleratorSlug, questionId);
      setSuccess('Question deleted successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerator();
    } catch (err) {
      console.error('Error deleting question:', err);
      setError('Failed to delete question');
    }
  };

  // Stage Drag and Drop
  const handleStageDragStart = (e, stageId) => {
    if (!canEdit) return;
    setDragStageId(stageId);
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/plain', stageId);
    setTimeout(() => {
      e.target.style.opacity = '0.5';
    }, 0);
  };

  const handleStageDragEnd = (e) => {
    e.target.style.opacity = '1';
    setDragStageId(null);
    setDragOverStageId(null);
  };

  const handleStageDragOver = (e, stageId) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
    if (dragStageId && dragStageId !== stageId) {
      setDragOverStageId(stageId);
    }
  };

  const handleStageDragLeave = (e) => {
    setDragOverStageId(null);
  };

  const handleStageDrop = async (e, targetStageId) => {
    e.preventDefault();
    e.stopPropagation();
    
    if (!dragStageId || dragStageId === targetStageId) {
      setDragStageId(null);
      setDragOverStageId(null);
      return;
    }

    const draggedStage = accelerator.stages.find(s => s.id === dragStageId);
    const targetStage = accelerator.stages.find(s => s.id === targetStageId);

    if (!draggedStage || !targetStage) return;

    const updatedStages = [...accelerator.stages];
    const draggedIndex = updatedStages.findIndex(s => s.id === dragStageId);
    const targetIndex = updatedStages.findIndex(s => s.id === targetStageId);
    
    updatedStages.splice(draggedIndex, 1);
    updatedStages.splice(targetIndex, 0, draggedStage);
    
    const reorderedStages = updatedStages.map((stage, index) => ({
      ...stage,
      order: index + 1
    }));

    setAccelerator(prev => ({
      ...prev,
      stages: reorderedStages
    }));

    setDragStageId(null);
    setDragOverStageId(null);

    try {
      await stageAPI.updateStage(slug, acceleratorSlug, dragStageId, {
        order: targetStage.order
      });
      
      setSuccess('Stage order updated successfully!');
      setTimeout(() => setSuccess(null), 2000);
    } catch (err) {
      console.error('Error updating stage order:', err);
      setError('Failed to update stage order');
      await fetchAccelerator();
    }
  };

  // Question Drag and Drop
  const handleQuestionDragStart = (e, questionId) => {
    if (!canEdit) return;
    setDragQuestionId(questionId);
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/plain', questionId);
    setTimeout(() => {
      e.target.style.opacity = '0.5';
    }, 0);
  };

  const handleQuestionDragEnd = (e) => {
    e.target.style.opacity = '1';
    setDragQuestionId(null);
    setDragOverQuestionId(null);
  };

  const handleQuestionDragOver = (e, questionId) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
    if (dragQuestionId && dragQuestionId !== questionId) {
      setDragOverQuestionId(questionId);
    }
  };

  const handleQuestionDragLeave = (e) => {
    setDragOverQuestionId(null);
  };

  const handleQuestionDrop = async (e, targetQuestionId, stageId) => {
    e.preventDefault();
    e.stopPropagation();
    
    if (!dragQuestionId || dragQuestionId === targetQuestionId) {
      setDragQuestionId(null);
      setDragOverQuestionId(null);
      return;
    }

    const stage = accelerator.stages.find(s => s.id === stageId);
    if (!stage) return;

    const draggedQuestion = stage.questions.find(q => q.id === dragQuestionId);
    const targetQuestion = stage.questions.find(q => q.id === targetQuestionId);

    if (!draggedQuestion || !targetQuestion) return;

    const updatedQuestions = [...stage.questions];
    const draggedIndex = updatedQuestions.findIndex(q => q.id === dragQuestionId);
    const targetIndex = updatedQuestions.findIndex(q => q.id === targetQuestionId);
    
    updatedQuestions.splice(draggedIndex, 1);
    updatedQuestions.splice(targetIndex, 0, draggedQuestion);
    
    const reorderedQuestions = updatedQuestions.map((q, index) => ({
      ...q,
      order: index + 1
    }));

    setAccelerator(prev => ({
      ...prev,
      stages: prev.stages.map(s => 
        s.id === stageId ? { ...s, questions: reorderedQuestions } : s
      )
    }));

    setDragQuestionId(null);
    setDragOverQuestionId(null);

    try {
      await questionAPI.updateQuestion(slug, acceleratorSlug, dragQuestionId, {
        order: targetQuestion.order
      });
      
      setSuccess('Question order updated successfully!');
      setTimeout(() => setSuccess(null), 2000);
    } catch (err) {
      console.error('Error updating question order:', err);
      setError('Failed to update question order');
      await fetchAccelerator();
    }
  };

  if (loading || roleLoading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Loading accelerator...</p>
      </div>
    );
  }

  if (error && !accelerator) {
    return (
      <div className="profile-error-message">
        <span className="material-icons-sharp">error</span>
        <p>{error || 'Accelerator not found'}</p>
        <button onClick={() => navigate(-1)} className="close-error">
          <span className="material-icons-sharp">arrow_back</span>
          Back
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

      <div className="accelerator-nav">
        <button 
          className="accelerator-nav-btn"
          onClick={() => navigate(`/university/${slug}/accelerator/${acceleratorSlug}/application`)}
        >
          <span className="material-icons-sharp">description</span>
          Application Form
        </button>
        <button className="accelerator-nav-btn active">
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

      {accelerator?.description && (
        <div className="accelerator-container">
          <div className="accelerator-description">
            <strong>Description:</strong>
            <p>{accelerator.description}</p>
          </div>
        </div>
      )}

      <div className="accelerator-container">
        <div className="stages-section">
          <div className="stages-header">
            <h2>Stages</h2>
            {canEdit && (
              <button className="profile-edit-btn" onClick={handleCreateStageClick}>
                <span className="material-icons-sharp">add</span>
                Add Stage
              </button>
            )}
          </div>

          {isCreatingStage && (
            <div className="stage-create-form">
              <h3>New Stage</h3>
              <input
                type="text"
                name="name"
                placeholder="Stage Name *"
                value={newStage.name}
                onChange={handleStageInputChange}
                className="university-edit-input"
              />
              <textarea
                name="description"
                placeholder="Description"
                value={newStage.description}
                onChange={handleStageInputChange}
                className="university-edit-textarea"
                rows="2"
              />
              <div className="stage-options">
                <div className="stage-option-item">
                  <span>Supervisor Review:</span>
                  <button 
                    className={`status-toggle-btn ${newStage.requires_supervisor_review ? 'active' : 'inactive'}`}
                    onClick={() => setNewStage(prev => ({
                      ...prev,
                      requires_supervisor_review: !prev.requires_supervisor_review
                    }))}
                    type="button"
                  >
                    <span className="material-icons-sharp">
                      {newStage.requires_supervisor_review ? 'toggle_on' : 'toggle_off'}
                    </span>
                    {newStage.requires_supervisor_review ? 'Enabled' : 'Disabled'}
                  </button>
                </div>
              </div>
              <div className="accelerator-form-actions">
                <button className="profile-cancel-btn" onClick={handleCancelCreateStage}>
                  Cancel
                </button>
                <button className="profile-save-btn" onClick={handleCreateStage}>
                  Create
                </button>
              </div>
            </div>
          )}

          {accelerator?.stages?.length > 0 ? (
            <div className="stages-list">
              {accelerator.stages.map(stage => (
                editingStageId === stage.id ? (
                  <div key={stage.id} className="accelerator-stage-card edit-mode">
                    <div className="stage-edit-form">
                      <h4>Edit Stage</h4>
                      <input
                        type="text"
                        name="name"
                        placeholder="Stage Name *"
                        value={editStageData.name}
                        onChange={handleEditStageInputChange}
                        className="university-edit-input"
                      />
                      <textarea
                        name="description"
                        placeholder="Description"
                        value={editStageData.description}
                        onChange={handleEditStageInputChange}
                        className="university-edit-textarea"
                        rows="2"
                      />
                      <div className="stage-options">
                        <div className="stage-option-item">
                          <span>Supervisor Review:</span>
                          <button 
                            className={`status-toggle-btn ${editStageData.requires_supervisor_review ? 'active' : 'inactive'}`}
                            onClick={() => setEditStageData(prev => ({
                              ...prev,
                              requires_supervisor_review: !prev.requires_supervisor_review
                            }))}
                            type="button"
                          >
                            <span className="material-icons-sharp">
                              {editStageData.requires_supervisor_review ? 'toggle_on' : 'toggle_off'}
                            </span>
                            {editStageData.requires_supervisor_review ? 'Enabled' : 'Disabled'}
                          </button>
                        </div>
                      </div>
                      <div className="accelerator-form-actions">
                        <button className="profile-cancel-btn" onClick={handleCancelEditStage}>
                          Cancel
                        </button>
                        <button className="profile-save-btn" onClick={handleUpdateStage}>
                          Save
                        </button>
                      </div>
                    </div>
                  </div>
                ) : (
                  <div 
                    key={stage.id} 
                    className={`accelerator-stage-card ${dragOverStageId === stage.id ? 'drag-over' : ''} ${canEdit ? 'draggable' : ''}`}
                    draggable={canEdit}
                    onDragStart={(e) => handleStageDragStart(e, stage.id)}
                    onDragEnd={handleStageDragEnd}
                    onDragOver={(e) => handleStageDragOver(e, stage.id)}
                    onDragLeave={handleStageDragLeave}
                    onDrop={(e) => handleStageDrop(e, stage.id)}
                  >
                    <div className="stage-card-header">
                      <div className="stage-card-info">
                        {canEdit && (
                          <span className="drag-handle" title="Drag to reorder">
                            <span className="material-icons-sharp">drag_indicator</span>
                          </span>
                        )}
                        <span className="stage-order-badge">{stage.order}</span>
                        <div>
                          <h3>{stage.name}</h3>
                          <div className="stage-card-meta">
                            {canEdit ? (
                              <button 
                                className={`status-toggle-btn ${stage.requires_supervisor_review ? 'active' : 'inactive'}`}
                                onClick={(e) => {
                                  e.stopPropagation();
                                  handleToggleStageReview(stage);
                                }}
                                type="button"
                              >
                                <span className="material-icons-sharp">
                                  {stage.requires_supervisor_review ? 'toggle_on' : 'toggle_off'}
                                </span>
                                {stage.requires_supervisor_review ? 'Review Enabled' : 'Review Disabled'}
                              </button>
                            ) : (
                              stage.requires_supervisor_review && (
                                <span className="stage-review-badge">Review Required</span>
                              )
                            )}
                          </div>
                        </div>
                      </div>
                      <div className="stage-card-actions">
                        {canEdit && (
                          <>
                            <button 
                              className="stage-action-btn"
                              onClick={() => handleAddQuestionClick(stage)}
                              title="Add Question"
                            >
                              <span className="material-icons-sharp">add</span>
                            </button>
                            <button 
                              className="stage-action-btn"
                              onClick={() => handleEditStageClick(stage)}
                              title="Edit Stage"
                            >
                              <span className="material-icons-sharp">edit</span>
                            </button>
                            <button 
                              className="stage-action-btn delete"
                              onClick={() => handleDeleteStage(stage.id)}
                              title="Delete Stage"
                            >
                              <span className="material-icons-sharp">delete</span>
                            </button>
                          </>
                        )}
                      </div>
                    </div>
                    
                    {stage.description && (
                      <p className="stage-description">{stage.description}</p>
                    )}
                    
                    {isCreatingQuestion && selectedStageForQuestion?.id === stage.id && (
                      <div className="question-create-form">
                        <h5>New Question</h5>
                        <input
                          type="text"
                          name="text"
                          placeholder="Question Text *"
                          value={newQuestion.text}
                          onChange={handleQuestionInputChange}
                          className="university-edit-input"
                        />
                        <textarea
                          name="description"
                          placeholder="Description"
                          value={newQuestion.description}
                          onChange={handleQuestionInputChange}
                          className="university-edit-textarea"
                          rows="2"
                        />
                        <select
                          name="question_type"
                          value={newQuestion.question_type}
                          onChange={handleQuestionInputChange}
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
                            name="optionsInput"
                            placeholder="Options (comma separated)"
                            value={newQuestion.optionsInput}
                            onChange={(e) => handleOptionsInputChange(e, 'new')}
                            className="university-edit-input"
                          />
                        )}

                        <div className="stage-options">
                          <div className="stage-option-item">
                            <span>Required:</span>
                            <button 
                              className={`status-toggle-btn ${newQuestion.is_required ? 'active' : 'inactive'}`}
                              onClick={() => setNewQuestion(prev => ({
                                ...prev,
                                is_required: !prev.is_required
                              }))}
                              type="button"
                            >
                              <span className="material-icons-sharp">
                                {newQuestion.is_required ? 'toggle_on' : 'toggle_off'}
                              </span>
                              {newQuestion.is_required ? 'Required' : 'Optional'}
                            </button>
                          </div>
                        </div>

                        <div className="accelerator-form-actions">
                          <button className="profile-cancel-btn" onClick={handleCancelCreateQuestion}>
                            Cancel
                          </button>
                          <button className="profile-save-btn" onClick={handleCreateQuestion}>
                            Add
                          </button>
                        </div>
                      </div>
                    )}
                    
                    {stage.questions?.length > 0 && (
                      <div className="questions-section">
                        <h5>Questions</h5>
                        <div className="questions-list">
                          {stage.questions.map(question => (
                            editingQuestionId === question.id ? (
                              <div key={question.id} className="accelerator-question-card edit-mode">
                                <div className="question-edit-form">
                                  <input
                                    type="text"
                                    name="text"
                                    placeholder="Question Text *"
                                    value={editQuestionData.text}
                                    onChange={handleEditQuestionInputChange}
                                    className="university-edit-input"
                                  />
                                  <textarea
                                    name="description"
                                    placeholder="Description"
                                    value={editQuestionData.description}
                                    onChange={handleEditQuestionInputChange}
                                    className="university-edit-textarea"
                                    rows="2"
                                  />
                                  <select
                                    name="question_type"
                                    value={editQuestionData.question_type}
                                    onChange={handleEditQuestionInputChange}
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
                                      name="optionsInput"
                                      placeholder="Options (comma separated)"
                                      value={editQuestionData.optionsInput}
                                      onChange={(e) => handleOptionsInputChange(e, 'edit')}
                                      className="university-edit-input"
                                    />
                                  )}

                                  <div className="stage-options">
                                    <div className="stage-option-item">
                                      <span>Required:</span>
                                      <button 
                                        className={`status-toggle-btn ${editQuestionData.is_required ? 'active' : 'inactive'}`}
                                        onClick={() => setEditQuestionData(prev => ({
                                          ...prev,
                                          is_required: !prev.is_required
                                        }))}
                                        type="button"
                                      >
                                        <span className="material-icons-sharp">
                                          {editQuestionData.is_required ? 'toggle_on' : 'toggle_off'}
                                        </span>
                                        {editQuestionData.is_required ? 'Required' : 'Optional'}
                                      </button>
                                    </div>
                                  </div>

                                  <div className="accelerator-form-actions">
                                    <button className="profile-cancel-btn" onClick={handleCancelEditQuestion}>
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
                                className={`accelerator-question-card ${dragOverQuestionId === question.id ? 'drag-over' : ''} ${canEdit ? 'draggable' : ''}`}
                                draggable={canEdit}
                                onDragStart={(e) => handleQuestionDragStart(e, question.id)}
                                onDragEnd={handleQuestionDragEnd}
                                onDragOver={(e) => handleQuestionDragOver(e, question.id)}
                                onDragLeave={handleQuestionDragLeave}
                                onDrop={(e) => handleQuestionDrop(e, question.id, stage.id)}
                              >
                                <div className="question-card-info">
                                  {canEdit && (
                                    <span className="drag-handle" title="Drag to reorder">
                                      <span className="material-icons-sharp">drag_indicator</span>
                                    </span>
                                  )}
                                  <span className="question-order-badge">{question.order}</span>
                                  <div>
                                    <span className="question-text">{question.text}</span>
                                    <div className="question-card-meta">
                                      <span className="question-type-badge">{question.question_type}</span>
                                      {question.is_required && (
                                        <span className="question-required-badge">Required</span>
                                      )}
                                      {question.options && question.options.length > 0 && (
                                        <span className="question-options-badge">
                                          {question.options.length} options
                                        </span>
                                      )}
                                    </div>
                                  </div>
                                </div>
                                {canEdit && (
                                  <div className="question-card-actions">
                                    <button 
                                      className="stage-action-btn"
                                      onClick={() => handleEditQuestionClick(question)}
                                      title="Edit Question"
                                    >
                                      <span className="material-icons-sharp">edit</span>
                                    </button>
                                    <button 
                                      className="question-delete-btn"
                                      onClick={() => handleDeleteQuestion(question.id)}
                                      title="Delete Question"
                                    >
                                      <span className="material-icons-sharp">close</span>
                                    </button>
                                  </div>
                                )}
                              </div>
                            )
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )
              ))}
            </div>
          ) : (
            <div className="accelerator-empty">
              <span className="material-icons-sharp">layers</span>
              <p>No stages yet</p>
            </div>
          )}
        </div>
      </div>
    </>
  );
};

export default Accelerator;