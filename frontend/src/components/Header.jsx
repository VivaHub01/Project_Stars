import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate, matchPath } from 'react-router-dom';
import useTheme from '../hooks/useTheme';
import usersAPI from '../api/users';
import projectsAPI from '../api/projects';
import RoleSwitcher from './dev/RoleSwitcher';
import '../styles/components/Header.css';

const Header = ({ toggleSidebar }) => {
  const { isDarkTheme, toggleTheme } = useTheme();
  const location = useLocation();
  const navigate = useNavigate();
  const [profile, setProfile] = useState(null);
  const [photoUrl, setPhotoUrl] = useState(null);
  const [loading, setLoading] = useState(true);
  const [photoVersion, setPhotoVersion] = useState(0);
  const [universityName, setUniversityName] = useState('');
  const [projectName, setProjectName] = useState('');

  useEffect(() => {
    const match = matchPath('/university/:slug', location.pathname);
    const adminsMatch = matchPath('/university/:slug/admins', location.pathname);
    const supervisorsMatch = matchPath('/university/:slug/supervisors', location.pathname);
    
    if (match || adminsMatch || supervisorsMatch) {
      const slug = match?.params?.slug || adminsMatch?.params?.slug || supervisorsMatch?.params?.slug;
      
      const loadUniversityName = async () => {
        try {
          const { default: universitiesAPI } = await import('../api/universities');
          const university = await universitiesAPI.getUniversity(slug);
          if (university) {
            setUniversityName(university.abbreviation || university.name);
          }
        } catch (error) {
          console.error('Error loading university for header:', error);
          setUniversityName('');
        }
      };
      loadUniversityName();
    } else {
      setUniversityName('');
    }
  }, [location.pathname]);

  useEffect(() => {
    const projectMatch = matchPath('/projects/:projectId', location.pathname);
    const projectStagesMatch = matchPath('/projects/:projectId/stages', location.pathname);
    
    if (projectMatch || projectStagesMatch) {
      const projectId = projectMatch?.params?.projectId || projectStagesMatch?.params?.projectId;
      
      const loadProjectName = async () => {
        try {
          const project = await projectsAPI.getProject(projectId);
          if (project) {
            setProjectName(project.name);
          }
        } catch (error) {
          console.error('Error loading project for header:', error);
          setProjectName('');
        }
      };
      loadProjectName();
    } else {
      setProjectName('');
    }
  }, [location.pathname]);

  const getPageTitle = () => {
    const universityMatch = matchPath('/university/:slug', location.pathname);
    const adminsMatch = matchPath('/university/:slug/admins', location.pathname);
    const supervisorsMatch = matchPath('/university/:slug/supervisors', location.pathname);
    const acceleratorMatch = matchPath('/university/:slug/accelerator/:acceleratorSlug', location.pathname);
    const acceleratorApplyMatch = matchPath('/university/:slug/accelerator/:acceleratorSlug/apply', location.pathname);
    const acceleratorAppMatch = matchPath('/university/:slug/accelerator/:acceleratorSlug/application', location.pathname);
    const projectMatch = matchPath('/projects/:projectId', location.pathname);
    const projectStagesMatch = matchPath('/projects/:projectId/stages', location.pathname);

    if (supervisorsMatch) {
      return universityName ? `University / ${universityName} / Supervisors` : 'University / Supervisors';
    }

    if (adminsMatch) {
      return universityName ? `University / ${universityName} / Admins` : 'University / Admins';
    }

    if (acceleratorApplyMatch) {
      return 'Apply to Accelerator';
    }

    if (acceleratorAppMatch) {
      return 'Application Form';
    }

    if (acceleratorMatch) {
      return 'Accelerator';
    }

    if (universityMatch) {
      return universityName ? `University / ${universityName}` : 'University';
    }

    if (projectStagesMatch) {
      return projectName ? `Projects / ${projectName} / Stages` : 'Projects / Stages';
    }

    if (projectMatch) {
      return projectName ? `Projects / ${projectName}` : 'Projects';
    }

    switch(location.pathname) {
      case '/':
        return 'Dashboard';
      case '/profile':
        return 'Profile';
      case '/projects':
        return 'Projects';
      case '/universities':
        return 'Universities';
      case '/messages':
        return 'Messages';
      case '/settings':
        return 'Settings';
      case '/events':
        return 'Events';
      default:
        return 'Dashboard';
    }
  };

  const formatRole = (role) => {
    if (!role) return 'User';
    return role.charAt(0).toUpperCase() + role.slice(1).toLowerCase();
  };

  const loadUserPhoto = async (forceReload = false) => {
    try {
      const photoBlobUrl = await usersAPI.loadUserPhotoWithCache('me', forceReload);
      
      if (photoUrl && photoUrl.startsWith('blob:')) {
        URL.revokeObjectURL(photoUrl);
      }
      
      setPhotoUrl(photoBlobUrl);
    } catch (error) {
      console.error('Error loading profile photo:', error);
      setPhotoUrl(null);
    }
  };

  useEffect(() => {
    const loadProfileData = async () => {
      try {
        setLoading(true);
        
        const profileData = await usersAPI.getCurrentUser();
        setProfile(profileData);
        
        await loadUserPhoto();
        
      } catch (err) {
        console.error('Failed to load profile:', err);
        setProfile(null);
      } finally {
        setLoading(false);
      }
    };

    loadProfileData();

    return () => {
      if (photoUrl && photoUrl.startsWith('blob:')) {
        URL.revokeObjectURL(photoUrl);
      }
      usersAPI.clearPhotoCache('me');
    };
  }, [photoVersion]);

  useEffect(() => {
    const handlePhotoUpdate = () => {
      setPhotoVersion(prev => prev + 1);
    };

    window.addEventListener('profile-photo-updated', handlePhotoUpdate);
    
    return () => {
      window.removeEventListener('profile-photo-updated', handlePhotoUpdate);
    };
  }, []);

  const getDisplayName = () => {
    if (profile?.name) {
      return profile.name;
    }
    if (profile?.email) {
      return profile.email.split('@')[0];
    }
    return 'User';
  };

  const handleProfileClick = () => {
    navigate('/profile');
  };

  if (loading) {
    return (
      <header>
        <div className="header-controls">
          <button id="menu-btn" onClick={toggleSidebar}>
            <span className="material-icons-sharp">menu</span>
          </button>
          <h1 className="title">Loading...</h1>
          <div className="right-controls">
            <RoleSwitcher />
            <div className="theme-toggle">
              <span className="material-icons-sharp">light_mode</span>
              <span className="material-icons-sharp">dark_mode</span>
            </div>
            <div className="profile">
              <div className="info">
                <p>Hey, <b>Loading...</b></p>
              </div>
              <div className="profile-photo">
                <span className="material-icons-sharp">person</span>
              </div>
            </div>
          </div>
        </div>
      </header>
    );
  }

  return (
    <header>
      <div className="header-controls">
        <button id="menu-btn" onClick={toggleSidebar}>
          <span className="material-icons-sharp">menu</span>
        </button>
        <h1 className="title">{getPageTitle()}</h1>
        <div className="right-controls">
          <RoleSwitcher />
          <div className="theme-toggle" onClick={toggleTheme}>
            <span className={`material-icons-sharp ${!isDarkTheme ? 'active' : ''}`}>
              light_mode
            </span>
            <span className={`material-icons-sharp ${isDarkTheme ? 'active' : ''}`}>
              dark_mode
            </span>
          </div>
          <div className="profile" onClick={handleProfileClick} style={{ cursor: 'pointer' }}>
            <div className="info">
              <p>Hey, <b>{getDisplayName()}</b></p>
              <small className="text-muted">{formatRole(profile?.role)}</small>
            </div>
            <div className="profile-photo">
              {photoUrl ? (
                <img 
                  src={photoUrl} 
                  alt={`${getDisplayName()}'s profile`}
                  onError={(e) => {
                    console.error('Failed to load profile photo');
                    setPhotoUrl(null);
                    e.target.style.display = 'none';
                  }}
                />
              ) : (
                <span className="material-icons-sharp">person</span>
              )}
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;