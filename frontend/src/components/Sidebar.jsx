import { useState, useEffect } from 'react';
import { NavLink } from 'react-router-dom';
import useRoleCheck from '../hooks/useRoleCheck';
import { useAuth } from '../hooks/useAuth';
import messagesAPI from '../api/messages';
import logo from '../../images/logo.png';
import '../styles/components/Sidebar.css';

const Sidebar = ({ isSidebarVisible, toggleSidebar }) => {
    const [unreadCount, setUnreadCount] = useState(0);
    const {
        isSuperAdmin,
        isAdmin,
        isSuperVisor,
        isUser,
        isLoading,
        error
    } = useRoleCheck();
    
    const { logout } = useAuth();

    const fetchUnreadCount = async () => {
        try {
            const data = await messagesAPI.getUnreadCount();
            setUnreadCount(data.count || 0);
        } catch (err) {
            // Игнорируем ошибки
        }
    };

    useEffect(() => {
        fetchUnreadCount();
        const interval = setInterval(fetchUnreadCount, 60000);
        
        // Слушаем событие обновления счетчика
        const handleUpdate = () => fetchUnreadCount();
        window.addEventListener('updateUnreadCount', handleUpdate);
        
        return () => {
            clearInterval(interval);
            window.removeEventListener('updateUnreadCount', handleUpdate);
        };
    }, []);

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
                    <p>Loading...</p>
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
                    <p>Error loading permissions</p>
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
                {/* Общие ссылки для всех авторизованных пользователей */}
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
                    <h3>Messages</h3>
                    {unreadCount > 0 && (
                        <span className="message-count">{unreadCount}</span>
                    )}
                </NavLink>
                <NavLink to="/universities">
                    <span className="material-icons-sharp">school</span>
                    <h3>Universities</h3>
                </NavLink>
                <NavLink to="/events">
                    <span className="material-icons-sharp">event</span>
                    <h3>Events</h3>
                </NavLink>

                {/* Ссылки для администраторов */}
                {(isAdmin || isSuperAdmin) && (
                    <>
                        <NavLink to="/analytics">
                            <span className="material-icons-sharp">insights</span>
                            <h3>Analytics</h3>
                        </NavLink>
                    </>
                )}

                <NavLink to="#" onClick={handleLogout} className="logout-link">
                    <span className="material-icons-sharp">logout</span>
                    <h3>Logout</h3>
                </NavLink>
            </div>
        </aside>
    );
};

export default Sidebar;