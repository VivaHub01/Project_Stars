import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import authAPI from '../../api/auth';
import '../../styles/components/auth/index.css';
import '../../styles/pages/auth/Register.css';

const Register = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [error, setError] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        
        if (password !== confirmPassword) {
            setError('Passwords do not match');
            return;
        }
        
        if (password.length < 6) {
            setError('Password must be at least 6 characters');
            return;
        }
        
        setIsLoading(true);
        setError('');
        
        try {
            await authAPI.register({
                email: email,
                password: password,
                role: 'user'
            });
            navigate('/registration-confirmation', { 
                state: { 
                    email: email,
                    message: 'Registration successful! Please check your email to verify your account.'
                } 
            });
        } catch (err) {
            if (err.response?.status === 422) {
                setError('Invalid form data');
            } else if (err.response?.status === 400) {
                setError('Email already exists');
            } else {
                setError('Registration failed. Please try again.');
            }
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="auth-container">
            <form className="auth-form" onSubmit={handleSubmit}>
                <h2>Register</h2>
                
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

                <div className="auth-input-group">
                    <input
                        type="password"
                        placeholder="Confirm Password"
                        value={confirmPassword}
                        onChange={(e) => setConfirmPassword(e.target.value)}
                        required
                        disabled={isLoading}
                    />
                    <span className="material-icons-sharp">lock</span>
                </div>
                
                <button 
                    type="submit" 
                    disabled={isLoading} 
                    className="auth-button"
                >
                    {isLoading ? 'Registering...' : 'Register'}
                </button>

                <div className="auth-links">
                    <p>Already have an account? <Link to="/login">Login</Link></p>
                </div>
            </form>
        </div>
    );
};

export default Register;