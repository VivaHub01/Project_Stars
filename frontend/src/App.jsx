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
import Universities from './pages/universities/Universities';
import University from './pages/universities/University';
import UniversitySupervisors from './pages/universities/UniversitySupervisors';
import UniversityAdmins from './pages/universities/UniversityAdmins';
import Accelerator from './pages/accelerators/Accelerator';
import AcceleratorApply from './pages/accelerators/AcceleratorApply';
import Application from './pages/application/Application';
import Messages from './pages/messages/Messages';
import Projects from './pages/projects/Projects';
import Project from './pages/projects/Project';
import ProjectStages from './pages/projects/ProjectStages';
import ProjectReview from './pages/projects/ProjectReview';
import Events from './pages/events/Events';
import Analytics from './pages/analytics/Analytics';
import ProjectsList from './components/analytics/ProjectsList';
import EventsList from './components/analytics/EventsList';
import UniversitiesList from './components/analytics/UniversitiesList';
import UsersList from './components/analytics/UsersList';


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
                <Route path="/messages" element={<Messages />} />
                <Route path="/universities" element={<Universities />} />
                <Route path="/projects" element={<Projects />} />
                <Route path="/projects/:projectId" element={<Project />} />
                <Route path="/projects/:projectId/stages" element={<ProjectStages />} />
                <Route path="/projects/:projectId/review" element={<ProjectReview />} />
                <Route path="/university/:slug/supervisors" element={<UniversitySupervisors />} />
                <Route path="/university/:slug/admins" element={<UniversityAdmins />} />
                <Route path="/university/:slug/accelerator/:acceleratorSlug/application" element={<Application />} />
                <Route path="/university/:slug/accelerator/:acceleratorSlug" element={<Accelerator />} />
                <Route path="/university/:slug/accelerator/:acceleratorSlug/apply" element={<AcceleratorApply />} />
                <Route path="/university/:slug" element={<University />} />
                <Route path="/events" element={<Events />} />
                <Route path="/analytics" element={<Analytics />} />
                <Route path="/analytics/projects" element={<ProjectsList />} />
                <Route path="/analytics/projects/:status" element={<ProjectsList />} />
                <Route path="/analytics/events" element={<EventsList />} />
                <Route path="/analytics/events/:status" element={<EventsList />} />
                <Route path="/analytics/universities" element={<UniversitiesList />} />
                <Route path="/analytics/universities/:status" element={<UniversitiesList />} />
                <Route path="/analytics/users" element={<UsersList />} />
                <Route path="/analytics/users/:role" element={<UsersList />} />
            </Route>
        </Routes>
    );
}

export default App;