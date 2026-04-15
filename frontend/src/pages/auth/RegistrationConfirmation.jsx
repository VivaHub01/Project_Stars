import { useLocation, Link } from 'react-router-dom';
import '../../styles/components/auth/index.css';
import '../../styles/pages/auth/RegistrationConfirmation.css';

const RegistrationConfirmation = () => {
    const location = useLocation();
    const email = location.state?.email || 'your email';

    return (
        <div className="auth-container">
            <div className="auth-form">
                <h2>Registration Successful</h2>
                
                <div className="auth-message auth-message--success">
                    <span className="auth-message__text">
                        We've sent a confirmation email to <strong>{email}</strong>.<br />
                        Please check your inbox and follow the instructions.
                    </span>
                </div>
                
                <div className="auth-links">
                    <p>Already confirmed? <Link to="/login">Login here</Link></p>
                </div>
            </div>
        </div>
    );
};

export default RegistrationConfirmation;