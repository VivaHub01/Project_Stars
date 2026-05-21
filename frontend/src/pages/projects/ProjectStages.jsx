import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import projectsAPI from '../../api/projects';
import '../../styles/pages/projects/project-stages.css';

const ProjectStages = () => {
    const { projectId } = useParams();
    const navigate = useNavigate();
    const [project, setProject] = useState(null);
    const [stages, setStages] = useState([]);
    const [currentStage, setCurrentStage] = useState(null);
    const [answers, setAnswers] = useState({});
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);
    const [submitting, setSubmitting] = useState(false);

    const fetchProject = useCallback(async () => {
        try {
            setLoading(true);
            const data = await projectsAPI.getProject(projectId);
            setProject(data);
            
            if (data.accelerator && data.accelerator.length > 0) {
                const stagesData = data.accelerator.map(stage => ({
                    id: stage.id,
                    name: stage.name,
                    status: stage.status || 'pending',
                    order: stage.order,
                    description: stage.description,
                    requires_supervisor_review: stage.requires_supervisor_review,
                    questions: stage.questions || [],
                    answers: stage.answers || []
                }));
                setStages(stagesData);
                
                const current = stagesData.find(s => s.status === 'in_progress') 
                    || stagesData.find(s => s.status === 'pending')
                    || stagesData[0];
                setCurrentStage(current);
                
                if (data.stage_answers) {
                    const answersMap = {};
                    data.stage_answers.forEach(answer => {
                        answersMap[answer.question_id] = answer.value || '';
                    });
                    setAnswers(answersMap);
                }
            } else if (data.stage_progress && data.stage_progress.length > 0) {
                const stagesData = data.stage_progress.map(sp => ({
                    id: sp.stage_id,
                    name: sp.stage_name || `Stage ${sp.stage_id}`,
                    status: sp.status,
                    order: sp.stage_id,
                    description: null,
                    requires_supervisor_review: false,
                    questions: sp.questions || [],
                    answers: sp.answers || []
                }));
                setStages(stagesData);
                
                const current = stagesData.find(s => s.status === 'in_progress') 
                    || stagesData.find(s => s.status === 'pending')
                    || stagesData[0];
                setCurrentStage(current);
            }
        } catch (err) {
            console.error('Error fetching project:', err);
            setError('Failed to load project');
        } finally {
            setLoading(false);
        }
    }, [projectId]);

    useEffect(() => {
        fetchProject();
    }, [fetchProject]);

    const handleAnswerChange = (questionId, value) => {
        setAnswers(prev => ({
            ...prev,
            [questionId]: value
        }));
    };

    const handleSelectStage = (stage) => {
        setCurrentStage(stage);
    };

    const handleSubmitStage = async () => {
        try {
            setSubmitting(true);
            setError(null);
            
            const stageAnswers = Object.entries(answers)
                .filter(([_, value]) => value !== '')
                .map(([questionId, value]) => ({
                    question_id: parseInt(questionId),
                    value: value || null
                }));
            
            await projectsAPI.submitStageAnswers(projectId, { answers: stageAnswers });
            
            setAnswers({});
            setSuccess('Stage submitted successfully!');
            setTimeout(() => setSuccess(null), 3000);
            await fetchProject();
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to submit stage');
            setTimeout(() => setError(null), 5000);
        } finally {
            setSubmitting(false);
        }
    };

    const getStageStatusIcon = (status) => {
        const icons = {
            pending: 'radio_button_unchecked',
            in_progress: 'play_circle',
            awaiting_review: 'hourglass_empty',
            approved: 'check_circle',
            completed: 'check_circle',
            rejected: 'cancel'
        };
        return icons[status] || 'help';
    };

    const getStageStatusClass = (status) => {
        const classes = {
            pending: 'pending',
            in_progress: 'active',
            awaiting_review: 'review',
            approved: 'completed',
            completed: 'completed',
            rejected: 'rejected'
        };
        return classes[status] || 'pending';
    };

    const canEditStage = currentStage?.status === 'in_progress' || currentStage?.status === 'pending';

    const getSavedAnswer = (questionId) => {
        if (!currentStage?.answers) return null;
        return currentStage.answers.find(a => a.question_id === questionId);
    };

    if (loading) {
        return (
            <div className="profile-loading">
                <div className="loading-spinner"></div>
                <p>Loading stages...</p>
            </div>
        );
    }

    if (!project) {
        return (
            <div className="profile-error-message">
                <span className="material-icons-sharp">error</span>
                <p>Project not found</p>
                <button onClick={() => navigate('/projects')} className="close-error">
                    <span className="material-icons-sharp">arrow_back</span>
                    Back
                </button>
            </div>
        );
    }

    return (
        <div className="project-page-container">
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

            <div className="project-page-header">
                <button className="back-btn" onClick={() => navigate(`/projects/${projectId}`)}>
                    <span className="material-icons-sharp">arrow_back</span>
                </button>
                <div className="project-page-header-info">
                    <h2>{project.name} — Stages</h2>
                    <span className={`status-badge ${project.status === 'active' ? 'active' : 'inactive'}`}>
                        {project.status}
                    </span>
                </div>
            </div>

            <div className="stages-layout">
                <div className="stages-sidebar">
                    <h3>Stages</h3>
                    {stages.length > 0 ? (
                        <div className="stages-sidebar-list">
                            {stages.map((stage, index) => (
                                <div 
                                    key={stage.id} 
                                    className={`stage-sidebar-item ${getStageStatusClass(stage.status)} ${currentStage?.id === stage.id ? 'selected' : ''}`}
                                    onClick={() => handleSelectStage(stage)}
                                >
                                    <div className="stage-sidebar-icon">
                                        <span className="material-icons-sharp">
                                            {getStageStatusIcon(stage.status)}
                                        </span>
                                    </div>
                                    <div className="stage-sidebar-info">
                                        <span className="stage-sidebar-number">Stage {index + 1}</span>
                                        <span className="stage-sidebar-name">{stage.name}</span>
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div className="stages-empty">
                            <span className="material-icons-sharp">flag</span>
                            <p>No stages</p>
                        </div>
                    )}
                </div>

                <div className="stages-content">
                    {currentStage ? (
                        <>
                            <div className="stage-content-card">
                                <div className="stage-content-header">
                                    <h3>{currentStage.name}</h3>
                                    <span className={`stage-status-badge ${getStageStatusClass(currentStage.status)}`}>
                                        {currentStage.status.replace('_', ' ')}
                                    </span>
                                    {currentStage.requires_supervisor_review && (
                                        <span className="stage-review-badge">
                                            <span className="material-icons-sharp">rate_review</span>
                                            Requires review
                                        </span>
                                    )}
                                </div>

                                {currentStage.description && (
                                    <p className="stage-description-text">{currentStage.description}</p>
                                )}

                                {currentStage.questions && currentStage.questions.length > 0 ? (
                                    <div className="stage-questions-list">
                                        {currentStage.questions.map((question, index) => {
                                            const savedAnswer = getSavedAnswer(question.id);
                                            
                                            return (
                                                <div key={question.id} className="question-card">
                                                    <div className="question-header">
                                                        <span className="question-number">{index + 1}</span>
                                                        <span className="question-text">{question.text}</span>
                                                        {question.is_required && (
                                                            <span className="question-required">*</span>
                                                        )}
                                                    </div>
                                                    {question.description && (
                                                        <p className="question-description">{question.description}</p>
                                                    )}
                                                    <div className="question-input-area">
                                                        {canEditStage ? (
                                                            <>
                                                                {question.question_type === 'textarea' ? (
                                                                    <textarea
                                                                        className="form-textarea"
                                                                        placeholder="Enter your answer..."
                                                                        value={answers[question.id] || ''}
                                                                        onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                                                                        rows="4"
                                                                    />
                                                                ) : question.question_type === 'select' && question.options ? (
                                                                    <select
                                                                        className="form-input"
                                                                        value={answers[question.id] || ''}
                                                                        onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                                                                    >
                                                                        <option value="">Select an option...</option>
                                                                        {(typeof question.options === 'string' ? JSON.parse(question.options) : question.options).map((opt, i) => (
                                                                            <option key={i} value={opt}>{opt}</option>
                                                                        ))}
                                                                    </select>
                                                                ) : question.question_type === 'boolean' ? (
                                                                    <label className="checkbox-label">
                                                                        <input
                                                                            type="checkbox"
                                                                            checked={answers[question.id] === 'true'}
                                                                            onChange={(e) => handleAnswerChange(question.id, e.target.checked ? 'true' : 'false')}
                                                                        />
                                                                        <span>Yes</span>
                                                                    </label>
                                                                ) : question.question_type === 'integer' || question.question_type === 'float' ? (
                                                                    <input
                                                                        type="number"
                                                                        step={question.question_type === 'float' ? '0.01' : '1'}
                                                                        className="form-input"
                                                                        placeholder="Enter a number..."
                                                                        value={answers[question.id] || ''}
                                                                        onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                                                                    />
                                                                ) : question.question_type === 'date' ? (
                                                                    <input
                                                                        type="date"
                                                                        className="form-input"
                                                                        value={answers[question.id] || ''}
                                                                        onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                                                                    />
                                                                ) : question.question_type === 'url' ? (
                                                                    <input
                                                                        type="url"
                                                                        className="form-input"
                                                                        placeholder="https://example.com"
                                                                        value={answers[question.id] || ''}
                                                                        onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                                                                    />
                                                                ) : (
                                                                    <input
                                                                        type="text"
                                                                        className="form-input"
                                                                        placeholder="Enter your answer..."
                                                                        value={answers[question.id] || ''}
                                                                        onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                                                                    />
                                                                )}
                                                            </>
                                                        ) : savedAnswer && savedAnswer.value ? (
                                                            <div className="saved-answer">
                                                                <span className="material-icons-sharp">check_circle</span>
                                                                <p>{savedAnswer.value}</p>
                                                            </div>
                                                        ) : (
                                                            <div className="no-answer">
                                                                <span className="material-icons-sharp">remove_circle_outline</span>
                                                                <p>No answer provided</p>
                                                            </div>
                                                        )}
                                                    </div>
                                                </div>
                                            );
                                        })}
                                    </div>
                                ) : (
                                    <div className="stages-empty">
                                        <span className="material-icons-sharp">help_outline</span>
                                        <p>No questions for this stage</p>
                                    </div>
                                )}

                                {canEditStage && currentStage.questions && currentStage.questions.length > 0 && (
                                    <div className="stage-submit-area">
                                        <button 
                                            className="submit-btn"
                                            onClick={handleSubmitStage}
                                            disabled={submitting}
                                        >
                                            {submitting ? (
                                                <>
                                                    <span className="mini-spinner"></span>
                                                    Submitting...
                                                </>
                                            ) : (
                                                <>
                                                    <span className="material-icons-sharp">send</span>
                                                    Submit Stage
                                                </>
                                            )}
                                        </button>
                                    </div>
                                )}

                                {currentStage.status === 'awaiting_review' && (
                                    <div className="stage-info-message">
                                        <span className="material-icons-sharp">hourglass_empty</span>
                                        <p>This stage is awaiting supervisor review. You cannot edit it now.</p>
                                    </div>
                                )}

                                {currentStage.status === 'completed' && (
                                    <div className="stage-info-message completed">
                                        <span className="material-icons-sharp">check_circle</span>
                                        <p>This stage has been completed. Well done!</p>
                                    </div>
                                )}

                                {currentStage.status === 'pending' && !canEditStage && (
                                    <div className="stage-info-message">
                                        <span className="material-icons-sharp">lock</span>
                                        <p>Complete the current stage first before accessing this one.</p>
                                    </div>
                                )}
                            </div>
                        </>
                    ) : (
                        <div className="stages-empty">
                            <span className="material-icons-sharp">flag</span>
                            <h3>Select a Stage</h3>
                            <p>Choose a stage from the sidebar to view and fill its questions</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default ProjectStages;