import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import projectsAPI from '../../api/projects';
import useRoleCheck from '../../hooks/useRoleCheck';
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
    const [currentUser, setCurrentUser] = useState(null);
    const [isSupervisor, setIsSupervisor] = useState(false);
    const [answerReviews, setAnswerReviews] = useState({});
    const [reviewComment, setReviewComment] = useState('');
    const [reviewSubmitting, setReviewSubmitting] = useState(false);

    const { isAdmin, isSuperAdmin, isSuperVisor: isSuperVisorRole } = useRoleCheck();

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
                    supervisor_comment: stage.supervisor_comment || null,
                    questions: stage.questions || [],
                    answers: stage.answers || []
                }));
                setStages(stagesData);

                let current = stagesData.find(s => s.status === 'in_progress');
                if (!current) {
                    current = stagesData.find(s => s.status === 'pending');
                }
                if (!current) {
                    current = stagesData[0];
                }
                setCurrentStage(current);
                
                if (current && current.answers) {
                    const answersMap = {};
                    current.answers.forEach(answer => {
                        answersMap[answer.question_id] = answer.value || '';
                    });
                    setAnswers(answersMap);
                }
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

    useEffect(() => {
        if (project) {
            const user = JSON.parse(localStorage.getItem('user') || '{}');
            setCurrentUser(user);
            setIsSupervisor(project.supervisor_id === user.id || isAdmin || isSuperAdmin || isSuperVisorRole);
        }
    }, [project, isAdmin, isSuperAdmin, isSuperVisorRole]);

    const handleAnswerChange = (questionId, value) => {
        setAnswers(prev => ({ ...prev, [questionId]: value }));
    };

    const handleSelectStage = (stage) => {
        setCurrentStage(stage);
        if (stage && stage.answers) {
            const answersMap = {};
            stage.answers.forEach(answer => {
                answersMap[answer.question_id] = answer.value || '';
            });
            setAnswers(answersMap);
        } else {
            setAnswers({});
        }
    };

    const handleSubmitStage = async () => {
        // Проверяем, что все обязательные вопросы заполнены
        if (currentStage && currentStage.questions) {
            const requiredQuestions = currentStage.questions.filter(q => q.is_required);
            const missingRequired = requiredQuestions.filter(q => !answers[q.id] || answers[q.id].trim() === '');
            
            if (missingRequired.length > 0) {
                setError(`Пожалуйста, заполните все обязательные поля: ${missingRequired.map(q => q.text).join(', ')}`);
                setTimeout(() => setError(null), 5000);
                return;
            }
        }
        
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

    const handleAnswerReviewChange = (answerId, status, comment = '') => {
        setAnswerReviews(prev => ({
            ...prev,
            [answerId]: { status, comment }
        }));
    };

    const handleSubmitReview = async (action) => {
        try {
            setReviewSubmitting(true);
            const reviews = Object.entries(answerReviews).map(([answerId, review]) => ({
                answer_id: parseInt(answerId),
                status: review.status,
                comment: review.comment || null
            }));
            
            await projectsAPI.reviewStage(projectId, {
                status: action === 'approve_all' ? 'approved' : 'rejected',
                comment: reviewComment || null,
                answer_reviews: reviews.length > 0 ? reviews : null
            });
            
            setSuccess(action === 'approve_all' ? 'Stage approved!' : 'Stage returned for revision');
            setTimeout(() => setSuccess(null), 3000);
            await fetchProject();
            setAnswerReviews({});
            setReviewComment('');
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to review stage');
        } finally {
            setReviewSubmitting(false);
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

    const canEditStage = currentStage?.status === 'in_progress';
    const isAwaitingReview = currentStage?.status === 'awaiting_review';
    const isStageRejected = currentStage?.status === 'rejected';

    const getSavedAnswer = (questionId) => {
        if (!currentStage?.answers) return null;
        const saved = currentStage.answers.find(a => a.question_id === questionId);
        return saved ? saved.value : null;
    };

    const getAnswerStatus = (questionId) => {
        if (!currentStage?.answers) return null;
        const saved = currentStage.answers.find(a => a.question_id === questionId);
        return saved ? saved.status : null;
    };

    const getAnswerComment = (questionId) => {
        if (!currentStage?.answers) return null;
        const saved = currentStage.answers.find(a => a.question_id === questionId);
        return saved ? saved.supervisor_comment : null;
    };

    const canEditAnswer = (questionId) => {
        const status = getAnswerStatus(questionId);
        return status !== 'approved';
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
                                        <span className="material-icons-sharp">{getStageStatusIcon(stage.status)}</span>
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
                                            const answerStatus = getAnswerStatus(question.id);
                                            const answerComment = getAnswerComment(question.id);
                                            const isAnswerApproved = answerStatus === 'approved';
                                            const isAnswerRejected = answerStatus === 'rejected';
                                            const canEditThisAnswer = (answerStatus !== 'approved' || !answerStatus) && canEditStage;
                                            const isEdited = answers[question.id] && answers[question.id] !== savedAnswer;

                                            return (
                                                <div key={question.id} className={`question-card ${isAnswerRejected ? 'rejected' : ''} ${isEdited ? 'edited' : ''}`}>
                                                    <div className="question-header">
                                                        <span className="question-number">{index + 1}</span>
                                                        <span className="question-text">{question.text}</span>
                                                        {question.is_required && <span className="question-required">*</span>}
                                                    </div>
                                                    {question.description && (
                                                        <p className="question-description">{question.description}</p>
                                                    )}
                                                    <div className="question-input-area">
                                                        {isAnswerRejected && answerComment && (
                                                            <div className="supervisor-comment">
                                                                <span className="material-icons-sharp">comment</span>
                                                                <span>{answerComment}</span>
                                                            </div>
                                                        )}
                                                        {canEditThisAnswer ? (
                                                            <div className={`edit-container ${isEdited ? 'edited' : ''}`}>
                                                                {question.question_type === 'textarea' ? (
                                                                    <textarea className="form-textarea" placeholder="Enter your answer..." value={answers[question.id] || ''} onChange={(e) => handleAnswerChange(question.id, e.target.value)} rows="4" />
                                                                ) : question.question_type === 'select' && question.options ? (
                                                                    <select className="form-input" value={answers[question.id] || ''} onChange={(e) => handleAnswerChange(question.id, e.target.value)}>
                                                                        <option value="">Select an option...</option>
                                                                        {(typeof question.options === 'string' ? JSON.parse(question.options) : question.options).map((opt, i) => <option key={i} value={opt}>{opt}</option>)}
                                                                    </select>
                                                                ) : question.question_type === 'boolean' ? (
                                                                    <select 
                                                                        className="form-input" 
                                                                        value={answers[question.id] || ''} 
                                                                        onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                                                                    >
                                                                        <option value="">Select...</option>
                                                                        <option value="true">Yes</option>
                                                                        <option value="false">No</option>
                                                                    </select>
                                                                ) : question.question_type === 'integer' || question.question_type === 'float' ? (
                                                                    <input type="number" step={question.question_type === 'float' ? '0.01' : '1'} className="form-input" placeholder="Enter a number..." value={answers[question.id] || ''} onChange={(e) => handleAnswerChange(question.id, e.target.value)} />
                                                                ) : question.question_type === 'date' ? (
                                                                    <input type="date" className="form-input" value={answers[question.id] || ''} onChange={(e) => handleAnswerChange(question.id, e.target.value)} />
                                                                ) : question.question_type === 'url' ? (
                                                                    <input type="url" className="form-input" placeholder="https://example.com" value={answers[question.id] || ''} onChange={(e) => handleAnswerChange(question.id, e.target.value)} />
                                                                ) : (
                                                                    <input type="text" className="form-input" placeholder="Enter your answer..." value={answers[question.id] || ''} onChange={(e) => handleAnswerChange(question.id, e.target.value)} />
                                                                )}
                                                                {isEdited && (
                                                                    <span className="edit-indicator">Изменено</span>
                                                                )}
                                                            </div>
                                                        ) : savedAnswer ? (
                                                            <div className={`saved-answer ${isAnswerApproved ? 'approved' : ''} ${isAnswerRejected ? 'rejected' : ''}`}>
                                                                <span className="material-icons-sharp">
                                                                    {isAnswerApproved ? 'check_circle' : 
                                                                     isAnswerRejected ? 'cancel' : 'help_outline'}
                                                                </span>
                                                                {question.question_type === 'boolean' ? (
                                                                    <p>{savedAnswer === 'true' ? 'Yes' : 'No'}</p>
                                                                ) : (
                                                                    <p>{savedAnswer}</p>
                                                                )}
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
                                        <button className="submit-btn" onClick={handleSubmitStage} disabled={submitting}>
                                            {submitting ? <><span className="mini-spinner"></span>Submitting...</> : <><span className="material-icons-sharp">send</span>Submit Stage</>}
                                        </button>
                                    </div>
                                )}

                                {isAwaitingReview && isSupervisor && (
                                    <div className="stage-review-panel">
                                        <h4>Review Answers</h4>
                                        {currentStage.questions.map((question, index) => {
                                            const savedAnswer = getSavedAnswer(question.id);
                                            const review = savedAnswer ? answerReviews[savedAnswer.id] : null;
                                            return savedAnswer ? (
                                                <div key={question.id} className="review-answer-card">
                                                    <div className="review-question">
                                                        <span className="question-number">{index + 1}</span>
                                                        <span>{question.text}</span>
                                                    </div>
                                                    <div className="review-answer">
                                                        <p>{savedAnswer}</p>
                                                    </div>
                                                    <div className="review-actions">
                                                        <button
                                                            className={`review-btn approve ${review?.status === 'approved' ? 'active' : ''}`}
                                                            onClick={() => handleAnswerReviewChange(savedAnswer.id, 'approved')}
                                                        >
                                                            <span className="material-icons-sharp">check</span> Approve
                                                        </button>
                                                        <button
                                                            className={`review-btn reject ${review?.status === 'rejected' ? 'active' : ''}`}
                                                            onClick={() => handleAnswerReviewChange(savedAnswer.id, 'rejected')}
                                                        >
                                                            <span className="material-icons-sharp">close</span> Reject
                                                        </button>
                                                        {review?.status === 'rejected' && (
                                                            <input type="text" className="form-input" placeholder="Why rejected?" value={review.comment || ''} onChange={(e) => handleAnswerReviewChange(savedAnswer.id, 'rejected', e.target.value)} />
                                                        )}
                                                    </div>
                                                </div>
                                            ) : null;
                                        })}
                                        <div className="review-summary">
                                            <textarea className="form-textarea" placeholder="Overall comment (optional)..." value={reviewComment} onChange={(e) => setReviewComment(e.target.value)} rows="3" />
                                            <div className="review-submit-actions">
                                                <button className="submit-btn" onClick={() => handleSubmitReview('approve_all')} disabled={reviewSubmitting}>
                                                    <span className="material-icons-sharp">check_circle</span> Approve All
                                                </button>
                                                <button className="submit-btn reject" onClick={() => handleSubmitReview('reject')} disabled={reviewSubmitting}>
                                                    <span className="material-icons-sharp">cancel</span> Return for Revision
                                                </button>
                                            </div>
                                        </div>
                                    </div>
                                )}

                                {isAwaitingReview && !isSupervisor && (
                                    <div className="stage-info-message">
                                        <span className="material-icons-sharp">hourglass_empty</span>
                                        <p>This stage is awaiting supervisor review. You cannot edit it now.</p>
                                    </div>
                                )}

                                {(currentStage.status === 'completed' || currentStage.status === 'approved') && (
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