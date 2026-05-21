import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import acceleratorAPI from '../../api/accelerator';
import applicationFormAPI from '../../api/applicationForm';
import applicationAPI from '../../api/application';
import supervisorAPI from '../../api/supervisor';
import useRoleCheck from '../../hooks/useRoleCheck';
import '../../styles/pages/application/application.css';

const AcceleratorApply = () => {
  const { slug, acceleratorSlug } = useParams();
  const navigate = useNavigate();
  const [accelerator, setAccelerator] = useState(null);
  const [applicationForm, setApplicationForm] = useState(null);
  const [supervisors, setSupervisors] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  
  const [selectedSupervisorId, setSelectedSupervisorId] = useState('');
  const [answers, setAnswers] = useState({});

  const { isLoading: roleLoading } = useRoleCheck();

  useEffect(() => {
    if (slug && acceleratorSlug) {
      fetchData();
    }
  }, [slug, acceleratorSlug]);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const accelData = await acceleratorAPI.getAccelerator(slug, acceleratorSlug);
      setAccelerator(accelData);
      
      try {
        const formData = await applicationFormAPI.getApplicationForm(slug, acceleratorSlug);
        setApplicationForm(formData);
      } catch (formErr) {
        console.error('Error fetching application form:', formErr);
        setApplicationForm({ questions: [] });
        if (formErr.response?.status !== 404) {
          setError('Failed to load application form');
        }
      }
      
      try {
        const supervisorsData = await supervisorAPI.getSupervisors(slug);
        setSupervisors(supervisorsData || []);
      } catch (supErr) {
        console.error('Error fetching supervisors:', supErr);
        setSupervisors([]);
      }
    } catch (err) {
      console.error('Error fetching data:', err);
      setError('Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerChange = (questionId, value) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: value
    }));
  };

  const handleSubmit = async () => {
    // Валидация
    if (!selectedSupervisorId) {
      setError('Please select a supervisor');
      return;
    }

    if (applicationForm?.questions) {
      for (const question of applicationForm.questions) {
        if (question.is_required && !answers[question.id]) {
          setError(`Please answer: "${question.text}"`);
          return;
        }
      }
    }

    try {
      setSubmitting(true);
      setError(null);
      
      const applicationData = {
        supervisor_id: selectedSupervisorId,
        answers: Object.entries(answers).map(([questionId, value]) => ({
          question_id: parseInt(questionId),
          value: value
        }))
      };

      await applicationAPI.submitApplication(slug, acceleratorSlug, applicationData);
      setSuccess('Application submitted successfully!');
      setTimeout(() => {
        navigate(`/university/${slug}`);
      }, 2000);
    } catch (err) {
      console.error('Error submitting application:', err);
      setError(err.response?.data?.detail || 'Failed to submit application');
    } finally {
      setSubmitting(false);
    }
  };

  const renderQuestionInput = (question) => {
    const value = answers[question.id] || '';

    switch (question.question_type) {
      case 'text':
        return (
          <input
            type="text"
            value={value}
            onChange={(e) => handleAnswerChange(question.id, e.target.value)}
            placeholder="Enter your answer"
            className="apply-input"
            required={question.is_required}
          />
        );

      case 'textarea':
        return (
          <textarea
            value={value}
            onChange={(e) => handleAnswerChange(question.id, e.target.value)}
            placeholder="Enter your answer"
            className="apply-textarea"
            rows="4"
            required={question.is_required}
          />
        );

      case 'select':
        return (
          <select
            value={value}
            onChange={(e) => handleAnswerChange(question.id, e.target.value)}
            className="apply-input"
            required={question.is_required}
          >
            <option value="">Select...</option>
            {question.options?.map((option, idx) => (
              <option key={idx} value={option}>{option}</option>
            ))}
          </select>
        );

      case 'multiselect':
        return (
          <div className="apply-checkbox-group">
            {question.options?.map((option, idx) => (
              <label key={idx} className="apply-checkbox">
                <input
                  type="checkbox"
                  checked={(answers[question.id] || '').includes(option)}
                  onChange={(e) => {
                    const currentValues = answers[question.id] ? answers[question.id].split(', ') : [];
                    let newValues;
                    if (e.target.checked) {
                      newValues = [...currentValues, option];
                    } else {
                      newValues = currentValues.filter(v => v !== option);
                    }
                    handleAnswerChange(question.id, newValues.join(', '));
                  }}
                />
                <span>{option}</span>
              </label>
            ))}
          </div>
        );

      case 'boolean':
        return (
          <div className="apply-radio-group">
            <label className="apply-radio">
              <input
                type="radio"
                name={`question_${question.id}`}
                value="true"
                checked={value === 'true'}
                onChange={() => handleAnswerChange(question.id, 'true')}
              />
              <span>Yes</span>
            </label>
            <label className="apply-radio">
              <input
                type="radio"
                name={`question_${question.id}`}
                value="false"
                checked={value === 'false'}
                onChange={() => handleAnswerChange(question.id, 'false')}
              />
              <span>No</span>
            </label>
          </div>
        );

      case 'date':
        return (
          <input
            type="date"
            value={value}
            onChange={(e) => handleAnswerChange(question.id, e.target.value)}
            className="apply-input"
            required={question.is_required}
          />
        );

      case 'url':
        return (
          <input
            type="url"
            value={value}
            onChange={(e) => handleAnswerChange(question.id, e.target.value)}
            placeholder="https://"
            className="apply-input"
            required={question.is_required}
          />
        );

      case 'integer':
        return (
          <input
            type="number"
            value={value}
            onChange={(e) => handleAnswerChange(question.id, e.target.value)}
            placeholder="Enter a number"
            className="apply-input"
            required={question.is_required}
          />
        );

      case 'float':
        return (
          <input
            type="number"
            step="0.01"
            value={value}
            onChange={(e) => handleAnswerChange(question.id, e.target.value)}
            placeholder="Enter a number"
            className="apply-input"
            required={question.is_required}
          />
        );

      default:
        return (
          <input
            type="text"
            value={value}
            onChange={(e) => handleAnswerChange(question.id, e.target.value)}
            placeholder="Enter your answer"
            className="apply-input"
            required={question.is_required}
          />
        );
    }
  };

  if (loading || roleLoading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Loading...</p>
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

      <div className="accelerator-page-header">
        <button onClick={() => navigate(`/university/${slug}`)} className="profile-cancel-btn">
          <span className="material-icons-sharp">arrow_back</span>
          Back to University
        </button>
        <h1>{accelerator?.name}</h1>
      </div>

      {accelerator?.description && (
        <div className="apply-container">
          <div className="accelerator-description">
            <strong>Description:</strong>
            <p>{accelerator.description}</p>
          </div>
        </div>
      )}

      <div className="apply-container">
        <div className="apply-header">
          <h2>Submit Application</h2>
          <p>Fill out the form below to apply for this accelerator.</p>
        </div>

        {!accelerator?.is_active && (
          <div className="info-banner warning">
            <span className="material-icons-sharp">warning</span>
            <span>This accelerator is currently not active.</span>
          </div>
        )}

        {/* Выбор супервайзера */}
        <div className="apply-section">
          <h3>Select Supervisor</h3>
          <div className="apply-supervisor-select">
            {supervisors.length > 0 ? (
              <select
                value={selectedSupervisorId}
                onChange={(e) => setSelectedSupervisorId(e.target.value)}
                className="apply-input"
                required
              >
                <option value="">Choose a supervisor...</option>
                {supervisors.map(supervisor => (
                  <option key={supervisor.user_id} value={supervisor.user_id}>
                    {supervisor.name || supervisor.email} ({supervisor.email})
                  </option>
                ))}
              </select>
            ) : (
              <p className="text-muted">No supervisors available for this university.</p>
            )}
          </div>
        </div>

        {applicationForm?.questions?.length > 0 && (
          <div className="apply-section">
            <h3>Application Questions</h3>
            <div className="apply-questions">
              {applicationForm.questions.map(question => (
                <div key={question.id} className="apply-question-item">
                  <label className="apply-question-label">
                    {question.text}
                    {question.is_required && <span className="apply-required">*</span>}
                  </label>
                  {question.description && (
                    <p className="apply-question-desc">{question.description}</p>
                  )}
                  <div className="apply-question-input">
                    {renderQuestionInput(question)}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {(!applicationForm?.questions || applicationForm.questions.length === 0) && (
          <div className="apply-section">
            <p className="text-muted">No questions to answer. You can still submit your application.</p>
          </div>
        )}

        <div className="apply-actions">
          <button 
            className="profile-edit-btn" 
            onClick={handleSubmit}
            disabled={submitting || !accelerator?.is_active || supervisors.length === 0}
          >
            <span className="material-icons-sharp">send</span>
            {submitting ? 'Submitting...' : 'Submit Application'}
          </button>
        </div>
      </div>
    </>
  );
};

export default AcceleratorApply;