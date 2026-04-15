import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import authAPI from '../../api/auth';
import '../../styles/components/auth/index.css';
import '../../styles/pages/auth/Login.css';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');
    
    try {
      const response = await authAPI.login({ email, password });
      navigate('/profile');
    } catch (err) {
      if (err.response?.status === 422) {
        setError('Invalid form data');
      } else if (err.response?.status === 401) {
        setError('Invalid email or password');
      } else {
        setError('Login failed. Please try again later.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <form className="auth-form login-form" onSubmit={handleSubmit}>
        <h2>Login</h2>
        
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

        <div className="auth-input-group">
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            disabled={isLoading}
          />
          <span className="material-icons-sharp">lock</span>
        </div>

        <div className="auth-links auth-links--center">
          <Link to="/request-password-reset">Forgot password?</Link>
        </div>
        
        <button 
          type="submit" 
          disabled={isLoading} 
          className="auth-button"
        >
          {isLoading ? 'Logging in...' : 'Login'}
        </button>

        <div className="auth-links">
          <p>Don't have an account? <Link to="/register">Register</Link></p>
        </div>
      </form>
    </div>
  );
};

export default Login;