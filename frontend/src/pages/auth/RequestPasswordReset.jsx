import { useState } from 'react';
import { Link } from 'react-router-dom';
import authAPI from '../../api/auth';
import '../../styles/components/auth/index.css';
import '../../styles/pages/auth/RequestPasswordReset.css';

const RequestPasswordReset = () => {
  const [email, setEmail] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');
    setMessage('');
    
    try {
      await authAPI.requestPasswordReset(email);
      setMessage('If the email exists, a password reset link has been sent');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to send reset email');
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
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            disabled={isLoading}
          />
          <span className="material-icons-sharp">mail</span>
        </div>
        
        <button 
          type="submit" 
          className="auth-button" 
          disabled={isLoading}
        >
          {isLoading ? 'Sending...' : 'Send Reset Link'}
        </button>

        <div className="auth-links">
          <p>Remember your password? <Link to="/login">Login</Link></p>
        </div>
      </form>
    </div>
  );
};

export default RequestPasswordReset;