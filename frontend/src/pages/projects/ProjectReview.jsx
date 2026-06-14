import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import projectsAPI from '../../api/projects';
import '../../styles/pages/projects/project-review.css';

const ProjectReview = () => {
    const { projectId } = useParams();
    const navigate = useNavigate();
    const [project, setProject] = useState(null);
    const [currentStage, setCurrentStage] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);
    const [answerReviews, setAnswerReviews] = useState({});
    const [reviewComment, setReviewComment] = useState('');
    const [reviewSubmitting, setReviewSubmitting] = useState(false);

    const fetchProject = useCallback(async () => {
        try {
            setLoading(true);
            const data = await projectsAPI.getProject(projectId);
            setProject(data);

            if (data.accelerator && data.accelerator.length > 0) {
                const reviewStage = data.accelerator.find(s => s.status === 'awaiting_review');
                if (reviewStage) {
                    const stageData = {
                        id: reviewStage.id,
                        name: reviewStage.name,
                        status: reviewStage.status,
                        order: reviewStage.order,
                        description: reviewStage.description,
                        requires_supervisor_review: reviewStage.requires_supervisor_review,
                        questions: reviewStage.questions || [],
                        answers: reviewStage.answers || []
                    };
                    setCurrentStage(stageData);

                    const initialReviews = {};
                    if (stageData.answers) {
                        stageData.answers.forEach(answer => {
                            initialReviews[answer.id] = { status: 'none', comment: '' };
                        });
                    }
                    setAnswerReviews(initialReviews);
                } else {
                    setError('No stage awaiting review');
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

    const handleAnswerReviewChange = (answerId, status) => {
        setAnswerReviews(prev => {
            const current = prev[answerId];
            if (current && current.status === status) {
                return {
                    ...prev,
                    [answerId]: { status: 'none', comment: '' }
                };
            }
            return {
                ...prev,
                [answerId]: { ...current, status }
            };
        });
    };

    const handleCommentChange = (answerId, comment) => {
        setAnswerReviews(prev => ({
            ...prev,
            [answerId]: { ...prev[answerId], comment }
        }));
    };

    const handleApproveAll = async () => {
        try {
            setReviewSubmitting(true);
            const reviews = Object.entries(answerReviews).map(([answerId, review]) => ({
                answer_id: parseInt(answerId),
                status: review.status || 'approved',
                comment: review.comment || null
            }));

            await projectsAPI.reviewStage(projectId, {
                status: 'approved',
                comment: reviewComment || 'All answers approved',
                answer_reviews: reviews
            });

            setSuccess('Stage approved successfully!');
            setTimeout(() => {
                setSuccess(null);
                navigate(`/projects/${projectId}`);
            }, 1500);
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to approve stage');
        } finally {
            setReviewSubmitting(false);
        }
    };

    const handleReturnForRevision = async () => {
        try {
            setReviewSubmitting(true);
            const reviews = Object.entries(answerReviews).map(([answerId, review]) => ({
                answer_id: parseInt(answerId),
                status: review.status || 'approved',
                comment: review.comment || null
            }));

            await projectsAPI.reviewStage(projectId, {
                status: 'rejected',
                comment: reviewComment || 'Stage returned for revision',
                answer_reviews: reviews
            });

            setSuccess('Stage returned for revision!');
            setTimeout(() => {
                setSuccess(null);
                window.location.reload();
            }, 1500);
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to reject stage');
        } finally {
            setReviewSubmitting(false);
        }
    };

    const getSavedAnswer = (questionId) => {
        if (!currentStage?.answers) return null;
        return currentStage.answers.find(a => a.question_id === questionId);
    };

    const reviewsArray = Object.values(answerReviews);
    const hasRejectedAnswers = reviewsArray.some(r => r.status === 'rejected');
    const allAnswersApproved = reviewsArray.length > 0 && reviewsArray.every(r => r.status === 'approved');

    if (loading) {
        return (
            <div className="profile-loading">
                <div className="loading-spinner"></div>
                <p>Loading stage review...</p>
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
                    Back to Projects
                </button>
            </div>
        );
    }

    if (!currentStage) {
        return (
            <div className="project-review-empty">
                <span className="material-icons-sharp">hourglass_empty</span>
                <h3>No Stage Awaiting Review</h3>
                <p>There is no stage currently waiting for your review.</p>
                <button className="submit-btn approve-all" onClick={() => navigate(`/projects/${projectId}`)}>
                    <span className="material-icons-sharp">arrow_back</span>
                    Back to Project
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
                    <h2>{project.name} — Stage Review</h2>
                    <span className="stage-review-badge">
                        <span className="material-icons-sharp">rate_review</span>
                        Awaiting Review
                    </span>
                </div>
            </div>

            <div className="stage-content-card">
                <div className="stage-content-header">
                    <h3>{currentStage.name}</h3>
                    <span className="stage-status-badge review">
                        {currentStage.status.replace('_', ' ')}
                    </span>
                </div>

                {currentStage.description && (
                    <p className="stage-description-text">{currentStage.description}</p>
                )}

                <div className="stage-review-panel">
                    <h4>Review Each Answer</h4>
                    <p className="review-instructions">
                        Review each answer below. Approve or reject with optional comments.
                        Use "Approve" if everything is correct, or "Return for Revision" if changes are needed.
                    </p>

                    {currentStage.questions && currentStage.questions.length > 0 ? (
                        currentStage.questions.map((question, index) => {
                            const savedAnswer = getSavedAnswer(question.id);
                            const review = savedAnswer ? answerReviews[savedAnswer.id] : null;
                            const reviewStatus = review?.status || 'none';

                            return (
                                <div key={question.id} className={`review-answer-card ${reviewStatus}`}>
                                    <div className="review-question">
                                        <span className="question-number">{index + 1}</span>
                                        <span>{question.text}</span>
                                        {question.is_required && <span className="question-required">*</span>}
                                    </div>
                                    {savedAnswer ? (
                                        <>
                                            <div className="review-answer">
                                                {question.question_type === 'boolean' ? (
                                                    <p>{savedAnswer.value === 'true' ? 'Yes' : 'No'}</p>
                                                ) : (
                                                    <p>{savedAnswer.value}</p>
                                                )}
                                            </div>
                                            <div className="review-actions">
                                                <button
                                                    type="button"
                                                    className={`review-btn approve ${reviewStatus === 'approved' ? 'active' : ''}`}
                                                    onClick={() => handleAnswerReviewChange(savedAnswer.id, 'approved')}
                                                >
                                                    <span className="material-icons-sharp">check</span>
                                                    Approve
                                                </button>
                                                <button
                                                    type="button"
                                                    className={`review-btn reject ${reviewStatus === 'rejected' ? 'active' : ''}`}
                                                    onClick={() => handleAnswerReviewChange(savedAnswer.id, 'rejected')}
                                                >
                                                    <span className="material-icons-sharp">close</span>
                                                    Reject
                                                </button>
                                                {reviewStatus === 'rejected' && (
                                                    <input
                                                        type="text"
                                                        className="form-input"
                                                        placeholder="Explain why this answer needs revision..."
                                                        value={review.comment || ''}
                                                        onChange={(e) => handleCommentChange(savedAnswer.id, e.target.value)}
                                                    />
                                                )}
                                            </div>
                                            {reviewStatus === 'approved' && (
                                                <div className="approved-badge">
                                                    <span className="material-icons-sharp">check_circle</span>
                                                    <span>Approved</span>
                                                </div>
                                            )}
                                        </>
                                    ) : (
                                        <div className="no-answer">
                                            <span className="material-icons-sharp">remove_circle_outline</span>
                                            <p>No answer provided for this question</p>
                                        </div>
                                    )}
                                </div>
                            );
                        })
                    ) : (
                        <div className="review-empty-questions">
                            <span className="material-icons-sharp">help_outline</span>
                            <p>No questions in this stage</p>
                        </div>
                    )}

                    <div className="review-summary">
                        <label>Overall Comment (optional):</label>
                        <textarea
                            className="form-textarea"
                            placeholder="Add an overall comment for the team..."
                            value={reviewComment}
                            onChange={(e) => setReviewComment(e.target.value)}
                            rows="4"
                        />
                        <div className="review-submit-actions">
                            <button
                                type="button"
                                className="submit-btn approve"
                                onClick={handleApproveAll}
                                disabled={reviewSubmitting || hasRejectedAnswers}
                            >
                                {reviewSubmitting ? (
                                    <><span className="mini-spinner"></span>Processing...</>
                                ) : (
                                    <><span className="material-icons-sharp">check_circle</span>Approve</>
                                )}
                            </button>
                            <button
                                type="button"
                                className="submit-btn return"
                                onClick={handleReturnForRevision}
                                disabled={reviewSubmitting || allAnswersApproved}
                            >
                                {reviewSubmitting ? (
                                    <><span className="mini-spinner"></span>Processing...</>
                                ) : (
                                    <><span className="material-icons-sharp">edit</span>Return for Revision</>
                                )}
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ProjectReview;