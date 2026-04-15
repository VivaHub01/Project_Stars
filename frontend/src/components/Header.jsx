import React, { useState, useEffect } from 'react';
import { useLocation, useParams, useNavigate } from 'react-router-dom';
import useTheme from '../hooks/useTheme';
import usersAPI from '../api/users';
import RoleSwitcher from './dev/RoleSwitcher';
import '../styles/components/Header.css';

const Header = ({ toggleSidebar }) => {
  const { isDarkTheme, toggleTheme } = useTheme();
  const location = useLocation();
  const navigate = useNavigate();
  const { abbreviation } = useParams();
  const [profile, setProfile] = useState(null);
  const [photoUrl, setPhotoUrl] = useState(null);
  const [loading, setLoading] = useState(true);
  const [photoVersion, setPhotoVersion] = useState(0);

  const getPageTitle = () => {
    switch(location.pathname) {
      case '/profile':
        return 'Profile';
      case '/accelerators':
        return 'Accelerators';
      case '/messages':
        return 'Messages';
      default:
        if (location.pathname.startsWith('/accelerator/')) {
          if (abbreviation) {
            const decodedAbbreviation = decodeURIComponent(abbreviation);
            return `Accelerator / ${decodedAbbreviation.toUpperCase()}`;
          }
        }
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
                <p>Loading...</p>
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