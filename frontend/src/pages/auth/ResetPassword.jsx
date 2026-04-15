import { useState } from 'react';
import { useSearchParams, useNavigate, Link } from 'react-router-dom';
import authAPI from '../../api/auth';
import '../../styles/components/auth/index.css';
import '../../styles/pages/auth/ResetPassword.css';

const ResetPassword = () => {
  const [searchParams] = useSearchParams();
  const [formData, setFormData] = useState({
    newPassword: '',
    confirmPassword: ''
  });
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();

  const token = searchParams.get('token');

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!token) {
      setError('No reset token provided');
      return;
    }
    
    if (formData.newPassword !== formData.confirmPassword) {
      setError('Passwords do not match');
      return;
    }
    
    setIsLoading(true);
    setError('');
    setMessage('');
    
    try {
      await authAPI.resetPassword({ token, new_password: formData.newPassword });
      setMessage('Password has been reset successfully');
      setTimeout(() => navigate('/login'), 2000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Password reset failed');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <form className="auth-form" onSubmit={handleSubmit}>
        <h2>Reset Password</h2>
        
        {message && (
          <div className="auth-message auth-message--success">
            <span className="auth-message__text">{message}</span>
          </div>
        )}
        
        {error && (
          <div className="auth-message auth-message--error">
            <span className="auth-message__text">{error}</span>
          </div>
        )}
        
        <div className="auth-input-group">
          <input
            type="password"
            name="newPassword"
            placeholder="New Password"
            value={formData.newPassword}
            onChange={handleChange}
            required
            disabled={isLoading}
          />
          <span className="material-icons-sharp">lock</span>
        </div>
        
        <div className="auth-input-group">
          <input
            type="password"
            name="confirmPassword"
            placeholder="Confirm New Password"
            value={formData.confirmPassword}
            onChange={handleChange}
            required
            disabled={isLoading}
          />
          <span className="material-icons-sharp">lock</span>
          <small>Password must be at least 6 characters with one uppercase letter and one digit</small>
        </div>
        
        <button 
          type="submit" 
          className="auth-button" 
          disabled={isLoading}
        >
          {isLoading ? 'Resetting...' : 'Reset Password'}
        </button>

        <div className="auth-links">
          <p>Remember your password? <Link to="/login">Login</Link></p>
        </div>
      </form>
    </div>
  );
};

export default ResetPassword;