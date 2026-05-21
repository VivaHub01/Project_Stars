import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import universitiesAPI from '../../api/universities';
import adminAPI from '../../api/admin';
import usersAPI from '../../api/users';
import useRoleCheck from '../../hooks/useRoleCheck';
import '../../styles/pages/universities/university-people.css';

const UniversityAdmins = () => {
  const { slug } = useParams();
  const navigate = useNavigate();
  const [admins, setAdmins] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [university, setUniversity] = useState(null);
  const [isAdding, setIsAdding] = useState(false);
  const [searchEmail, setSearchEmail] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  const [searchLoading, setSearchLoading] = useState(false);

  const { isSuperAdmin, isLoading: roleLoading } = useRoleCheck();

  useEffect(() => {
    if (slug && isSuperAdmin) {
      fetchData();
    }
  }, [slug, isSuperAdmin]);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [universityData, adminsData] = await Promise.all([
        universitiesAPI.getUniversity(slug),
        adminAPI.getAdmins(slug)
      ]);
      setUniversity(universityData);
      setAdmins(adminsData || []);
    } catch (err) {
      console.error('Error fetching admins:', err);
      setError('Failed to load admins');
    } finally {
      setLoading(false);
    }
  };

  const handleEmailSearch = async (e) => {
    const value = e.target.value;
    setSearchEmail(value);
    setSelectedUser(null);

    if (value.length < 3) {
      setSearchResults([]);
      return;
    }

    setSearchLoading(true);
    try {
      const allUsers = await usersAPI.getUsers(0, 100);
      const filtered = allUsers.filter(
        user => 
          user.email.toLowerCase().includes(value.toLowerCase()) &&
          !admins.find(a => a.id === user.id)
      );
      setSearchResults(filtered.slice(0, 5));
    } catch (err) {
      console.error('Error searching users:', err);
    } finally {
      setSearchLoading(false);
    }
  };

  const handleSelectUser = (user) => {
    setSelectedUser(user);
    setSearchEmail(user.email);
    setSearchResults([]);
  };

  const handleAddClick = () => {
    setIsAdding(true);
    setSearchEmail('');
    setSearchResults([]);
    setSelectedUser(null);
  };

  const handleCancelAdd = () => {
    setIsAdding(false);
    setSearchEmail('');
    setSearchResults([]);
    setSelectedUser(null);
  };

  const handleAddAdmin = async () => {
    if (!selectedUser) {
      setError('Please search and select a user');
      return;
    }

    try {
      await adminAPI.addAdmin(slug, selectedUser.email);
      setSuccess('Admin added successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchData();
      setIsAdding(false);
      setSearchEmail('');
      setSelectedUser(null);
    } catch (err) {
      console.error('Error adding admin:', err);
      setError(err.response?.data?.detail || 'Failed to add admin');
    }
  };

  const handleToggleStatus = async (userEmail) => {
    try {
      await adminAPI.toggleAdminStatus(slug, userEmail);
      setSuccess('Status updated!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchData();
    } catch (err) {
      console.error('Error toggling status:', err);
      setError('Failed to update status');
    }
  };

  const handleRemoveAdmin = async (userEmail) => {

    try {
      await adminAPI.removeAdmin(slug, userEmail);
      setSuccess('Admin removed successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchData();
    } catch (err) {
      console.error('Error removing admin:', err);
      setError('Failed to remove admin');
    }
  };

  if (roleLoading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Loading...</p>
      </div>
    );
  }

  if (!isSuperAdmin) {
    return (
      <div className="profile-error-message">
        <span className="material-icons-sharp">lock</span>
        <p>Access denied. Only superadmins can view this page.</p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Loading admins...</p>
      </div>
    );
  }

  return (
    <>
      {success && (
        <div className="profile-success-message">
          <span className="material-icons-sharp">check_circle</span>
          <p>{success}</p>
        </div>
      )}

      {error && (
        <div className="profile-error-message">
          <span className="material-icons-sharp">error</span>
          <p>{typeof error === 'string' ? error : error?.detail || 'An error occurred'}</p>
          <button onClick={() => setError(null)} className="close-error">
            <span className="material-icons-sharp">close</span>
          </button>
        </div>
      )}

      <div className="university-nav">
        <button 
          className="university-nav-btn"
          onClick={() => navigate(`/university/${slug}`)}
        >
          <span className="material-icons-sharp">info</span>
          Info
        </button>
        <button 
          className="university-nav-btn"
          onClick={() => navigate(`/university/${slug}/supervisors`)}
        >
          <span className="material-icons-sharp">people</span>
          Supervisors
        </button>
        <button className="university-nav-btn active">
          <span className="material-icons-sharp">admin_panel_settings</span>
          Admins
        </button>
      </div>

      <div className="people-container">
        <div className="people-header">
          <div>
            <h2>Admins</h2>
            <p className="people-subtitle">{university?.name}</p>
          </div>
          <button className="profile-edit-btn" onClick={handleAddClick}>
            <span className="material-icons-sharp">person_add</span>
            Add Admin
          </button>
        </div>

        {isAdding && (
          <div className="people-add-form">
            <h3>Add New Admin</h3>
            <div className="email-search-container">
              <div className="email-search-input-wrapper">
                <span className="material-icons-sharp">search</span>
                <input
                  type="text"
                  placeholder="Search user by email..."
                  value={searchEmail}
                  onChange={handleEmailSearch}
                  className="university-edit-input email-search-input"
                  autoFocus
                />
                {searchLoading && (
                  <div className="search-spinner"></div>
                )}
              </div>
              
              {searchResults.length > 0 && !selectedUser && (
                <div className="search-results-dropdown">
                  {searchResults.map(user => (
                    <div 
                      key={user.id} 
                      className="search-result-item"
                      onClick={() => handleSelectUser(user)}
                    >
                      <span className="material-icons-sharp">person</span>
                      <div>
                        <span className="search-result-name">{user.name || 'No name'}</span>
                        <span className="search-result-email">{user.email}</span>
                      </div>
                      <span className="search-result-role">{user.role}</span>
                    </div>
                  ))}
                </div>
              )}
              
              {searchEmail.length >= 3 && searchResults.length === 0 && !selectedUser && !searchLoading && (
                <p className="text-muted search-no-results">No users found</p>
              )}
              
              {selectedUser && (
                <div className="selected-user-card">
                  <div className="selected-user-info">
                    <span className="material-icons-sharp">check_circle</span>
                    <div>
                      <strong>{selectedUser.name || 'No name'}</strong>
                      <p>{selectedUser.email}</p>
                    </div>
                    <button 
                      className="selected-user-remove"
                      onClick={() => {
                        setSelectedUser(null);
                        setSearchEmail('');
                      }}
                    >
                      <span className="material-icons-sharp">close</span>
                    </button>
                  </div>
                </div>
              )}
            </div>
            
            <div className="people-form-actions">
              <button className="profile-cancel-btn" onClick={handleCancelAdd}>
                Cancel
              </button>
              <button 
                className="profile-save-btn" 
                onClick={handleAddAdmin}
                disabled={!selectedUser}
              >
                Add
              </button>
            </div>
          </div>
        )}

        {admins.length === 0 && !isAdding ? (
          <div className="people-empty">
            <span className="material-icons-sharp">admin_panel_settings</span>
            <p>No admins yet</p>
          </div>
        ) : (
          <div className="people-list">
            {admins.map(admin => (
              <div key={admin.id} className="people-card">
                <div className="people-card-info">
                  <div className="people-avatar admin">
                    <span className="material-icons-sharp">person</span>
                  </div>
                  <div>
                    <h4>
                      {admin.name || 'Unknown'}
                      <span className="people-role">{admin.role}</span>
                    </h4>
                    <p className="people-email">{admin.email || 'No email'}</p>
                    <div className="university-status">
                      <strong>Status:</strong>
                      <button 
                        className={`status-toggle-btn ${!admin.disabled ? 'active' : 'inactive'}`}
                        onClick={() => handleToggleStatus(admin.email)}
                        type="button"
                      >
                        <span className="material-icons-sharp">
                          {!admin.disabled ? 'toggle_on' : 'toggle_off'}
                        </span>
                        {!admin.disabled ? 'Active' : 'Inactive'}
                      </button>
                    </div>
                  </div>
                </div>
                <button 
                  className="people-remove-btn"
                  onClick={() => handleRemoveAdmin(admin.email)}
                  title="Remove Admin"
                >
                  <span className="material-icons-sharp">person_remove</span>
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </>
  );
};

export default UniversityAdmins;