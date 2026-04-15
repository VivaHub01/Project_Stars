import { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import authAPI from '../../api/auth';
import '../../styles/components/auth/index.css';
import '../../styles/pages/auth/VerifyEmail.css';

const VerifyEmail = () => {
  const [searchParams] = useSearchParams();
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const token = searchParams.get('token');
    if (!token) {
      setError('No verification token provided');
      setIsLoading(false);
      return;
    }

    const verify = async () => {
      try {
        await authAPI.verifyEmail(token);
        setMessage('Email verified successfully! You can now login.');
      } catch (err) {
        setError(err.response?.data?.detail || 'Email verification failed');
      } finally {
        setIsLoading(false);
      }
    };

    verify();
  }, [searchParams]);

  if (isLoading) {
    return (
      <div className="auth-container">
        <div className="auth-form">
          <h2>Email Verification</h2>
          <div className="loading-message">
            <span className="material-icons-sharp">hourglass_top</span>
            <span>Verifying your email...</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="auth-container">
      <div className="auth-form">
        <h2>Email Verification</h2>
        
        {message && (
          <div className="auth-message auth-message--success">
            <span className="auth-message__icon material-icons-sharp">check_circle</span>
            <span className="auth-message__text">{message}</span>
            <button 
              onClick={() => navigate('/login')} 
              className="auth-button"
            >
              Go to Login
            </button>
          </div>
        )}
        
        {error && (
          <div className="auth-message auth-message--error">
            <span className="auth-message__icon material-icons-sharp">error</span>
            <span className="auth-message__text">{error}</span>
          </div>
        )}
      </div>
    </div>
  );
};

export default VerifyEmail;