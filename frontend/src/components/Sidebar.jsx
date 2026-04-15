import { NavLink } from 'react-router-dom';
import useRoleCheck from '../hooks/useRoleCheck';
import { useAuth } from '../hooks/useAuth';
import logo from '../../images/logo.png';
import '../styles/components/Sidebar.css';

const Sidebar = ({ isSidebarVisible, toggleSidebar }) => {
    const {
        isSuperAdmin,
        isAdmin,
        isSuperVisor,
        isUser,
        isLoading,
        error
    } = useRoleCheck();
    
    const { logout } = useAuth();

    const handleLogout = (e) => {
        e.preventDefault();
        logout();
    };

    const asideClass = isSidebarVisible ? 'show' : '';

    if (isLoading) {
        return (
            <aside className={asideClass}>
                <div className="top">
                    <div className="aside-logo">
                        <img src={logo} alt='aside-logo'/>
                        <h2>Project<span className="danger">Star</span></h2>
                    </div>
                    <div className="close" id="close-btn" onClick={toggleSidebar}>
                        <span className="material-icons-sharp">close</span>
                    </div>
                </div>
                <div className="sidebar">
                    <p>Loading user permissions...</p>
                </div>
            </aside>
        );
    }

    if (error) {
        return (
            <aside className={asideClass}>
                <div className="top">
                    <div className="aside-logo">
                        <img src={logo} alt='aside-logo'/>
                        <h2>Project<span className="danger">Star</span></h2>
                    </div>
                    <div className="close" id="close-btn" onClick={toggleSidebar}>
                        <span className="material-icons-sharp">close</span>
                    </div>
                </div>
                <div className="sidebar">
                    <p>Error loading user permissions</p>
                </div>
            </aside>
        );
    }

    return (
        <aside className={asideClass}>
            <div className="top">
                <div className="aside-logo">
                    <img src={logo} alt='aside-logo'/>
                    <h2>Project<span className="danger">Star</span></h2>
                </div>
                <div className="close" id="close-btn" onClick={toggleSidebar}>
                    <span className="material-icons-sharp">close</span>
                </div>
            </div>

            <div className="sidebar">
                {(isUser || isSuperVisor ) && (
                    <>
                        <NavLink to="/applications" end>
                            <span className="material-icons-sharp">assignment</span>
                            <h3>Applications</h3>
                        </NavLink>
                        <NavLink to="/profile">
                            <span className="material-icons-sharp">person</span>
                            <h3>Profile</h3>
                        </NavLink>
                        <NavLink to="/projects">
                            <span className="material-icons-sharp">folder</span>
                            <h3>Projects</h3>
                        </NavLink>
                        <NavLink to="/messages">
                            <span className="material-icons-sharp">mail_outline</span>
                            <h3>Message</h3>
                            <span className="message-count">26</span>
                        </NavLink>
                        <NavLink to="/accelerators">
                            <span className="material-icons-sharp">rocket_launch</span>
                            <h3>Accelerators</h3>
                        </NavLink>
                        <NavLink to="#" onClick={handleLogout} className="logout-link">
                            <span className="material-icons-sharp">logout</span>
                            <h3>Logout</h3>
                        </NavLink>
                    </>
                )}

                {(isAdmin || isSuperAdmin) && (
                    <>        
                        <NavLink to="/dashboard" end>
                            <span className="material-icons-sharp">dashboard</span>
                            <h3>Dashboard</h3>
                        </NavLink>
                        {isSuperAdmin && (
                            <NavLink to="/admin-users">
                                <span className="material-icons-sharp">admin_panel_settings</span>
                                <h3>Admin Users</h3>
                            </NavLink>
                        )}
                        <NavLink to="/customers">
                            <span className="material-icons-sharp">person</span>
                            <h3>Customers</h3>
                        </NavLink>
                        <NavLink to="/analytics">
                            <span className="material-icons-sharp">insights</span>
                            <h3>Analytics</h3>
                        </NavLink>
                        <NavLink to="/messages">
                            <span className="material-icons-sharp">mail_outline</span>
                            <h3>Message</h3>
                            <span className="message-count">26</span>
                        </NavLink>
                        <NavLink to="/reports">
                            <span className="material-icons-sharp">assessment</span>
                            <h3>Reports</h3>
                        </NavLink>
                        <NavLink to="/settings">
                            <span className="material-icons-sharp">settings</span>
                            <h3>Settings</h3>
                        </NavLink>
                        <NavLink to="/accelerators">
                            <span className="material-icons-sharp">rocket_launch</span>
                            <h3>Accelerators</h3>
                        </NavLink>
                        <NavLink to="/logout" onClick={handleLogout} className="logout-link" end>
                            <span className="material-icons-sharp">logout</span>
                            <h3>Logout</h3>
                        </NavLink>
                    </>
                )}
            </div>
        </aside>
    );
};

export default Sidebar;