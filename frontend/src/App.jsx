import { Routes, Route } from 'react-router-dom';
import { Layout, AuthLayout } from './components/Layout'
import Main from './pages/Main'
import News from './pages/News'
import Login from './pages/auth/Login'
import Register from './pages/auth/Register'
import RegistrationConfirmation from './pages/auth/RegistrationConfirmation'
import RequestPasswordReset from './pages/auth/RequestPasswordReset'
import ResetPassword from './pages/auth/ResetPassword'
import VerifyEmail from './pages/auth/VerifyEmail'
import Profile from './pages/users/Profile';
import Accelerators from './pages/accelerators/accelerators';
import Accelerator from './pages/accelerators/accelerator';

function App() {
    return (
        <Routes>
            <Route element={<Layout />}>
                <Route path="/" element={<Main />} />
                <Route path="/login" element={<Login />} />
                <Route path="/register" element={<Register />} />
                <Route path="/registration-confirmation" element={<RegistrationConfirmation />} />
                <Route path="/request-password-reset" element={<RequestPasswordReset />} />
                <Route path="/reset-password" element={<ResetPassword />} />
                <Route path="/verify-email" element={<VerifyEmail />} />
                <Route path="/news" element={<News />} />
            </Route>

            <Route element={<AuthLayout />}>
                <Route path="/profile" element={<Profile />} />
                <Route path="/accelerators" element={<Accelerators />} />
                <Route path="/accelerator/:region/:abbreviation/:university/:localId" element={<Accelerator />} />
            </Route>
        </Routes>
    );
}

export default App