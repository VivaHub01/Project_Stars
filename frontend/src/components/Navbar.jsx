import { Link, NavLink, useLocation } from 'react-router-dom';
import useTheme from '../hooks/useTheme';
import logo from '../../images/logo.png';
import '../styles/components/Navbar.css';

const Navbar = () => {
  const { isDarkTheme, toggleTheme } = useTheme();
  const location = useLocation();

  const hiddenPaths = [
    '/login',
    '/register',
    '/registration-confirmation',
    '/request-password-reset',
    '/reset-password',
    '/verify-email'
  ];

  const shouldHideNavLinks = hiddenPaths.includes(location.pathname);

  return (
    <nav className="navbar">
      <div className="logo">
        <Link to="/">
          <img src={logo} alt="ProjectStar Logo" />
          <h2>Project<span className="danger">Star</span></h2>
        </Link>
      </div>

      {!shouldHideNavLinks && (
        <div className="nav-links">
          <NavLink to="/news" className={({ isActive }) => isActive ? 'active' : ''}>
            <h3>News</h3>
          </NavLink>
          {/*
          <NavLink to="/customers">
            <h3>Customers</h3>
          </NavLink>
          <NavLink to="/analytics">
            <h3>Analytics</h3>
          </NavLink>
          <NavLink to="/messages">
            <h3>Messages</h3>
          </NavLink>
          <NavLink to="/settings">
            <h3>Settings</h3>
          </NavLink> */}
        </div>
      )}

      <div className="right-section">
        <div className="theme-toggle" onClick={toggleTheme} role="button" tabIndex={0}>
          <span className={`material-icons-sharp ${!isDarkTheme ? 'active' : ''}`}>
            light_mode
          </span>
          <span className={`material-icons-sharp ${isDarkTheme ? 'active' : ''}`}>
            dark_mode
          </span>
        </div>
        
        {!shouldHideNavLinks && (
          <Link to="/login">
            <button type="button" className="btn">Sign In</button>
          </Link>
        )}
      </div>
    </nav>
  );
};

export default Navbar;