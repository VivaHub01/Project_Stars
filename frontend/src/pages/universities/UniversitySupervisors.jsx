import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import universitiesAPI from '../../api/universities';
import supervisorAPI from '../../api/supervisor';
import usersAPI from '../../api/users';
import useRoleCheck from '../../hooks/useRoleCheck';
import '../../styles/pages/universities/university-people.css';

const UniversitySupervisors = () => {
  const { slug } = useParams();
  const navigate = useNavigate();
  const [supervisors, setSupervisors] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [university, setUniversity] = useState(null);
  const [isAdding, setIsAdding] = useState(false);
  const [searchEmail, setSearchEmail] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  const [searchLoading, setSearchLoading] = useState(false);

  const { isAdmin, isSuperAdmin, isLoading: roleLoading } = useRoleCheck();
  const canManage = isAdmin || isSuperAdmin;

  useEffect(() => {
    if (slug) {
      fetchData();
    }
  }, [slug]);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [universityData, supervisorsData] = await Promise.all([
        universitiesAPI.getUniversity(slug),
        supervisorAPI.getSupervisors(slug)
      ]);
      setUniversity(universityData);
      setSupervisors(supervisorsData || []);
    } catch (err) {
      console.error('Error fetching supervisors:', err);
      setError('Failed to load supervisors');
    } finally {
      setLoading(false);
    }
  };

  const handleEmailSearch = async (e) => {
    const value = e.target.value;
    setSearchEmail(value);
    setSelectedUser(null);

    if (value.length < 2) {
      setSearchResults([]);
      return;
    }

    setSearchLoading(true);
    try {
      const data = await usersAPI.searchUsersOnly(value);
      const filtered = data.filter(
        user => !supervisors.find(s => s.user_id === user.id)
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

  const handleAddSupervisor = async () => {
    if (!selectedUser) {
      setError('Please search and select a user');
      return;
    }

    try {
      const universityData = await universitiesAPI.getUniversity(slug);
      
      await supervisorAPI.addSupervisor(
        slug,
        selectedUser.email,
        universityData.name,
        universityData.region
      );
      setSuccess('Supervisor added successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchData();
      setIsAdding(false);
      setSearchEmail('');
      setSelectedUser(null);
    } catch (err) {
      console.error('Error adding supervisor:', err);
      setError(err.response?.data?.detail || 'Failed to add supervisor');
    }
  };

  const handleToggleStatus = async (userEmail) => {
    try {
      await supervisorAPI.toggleSupervisorStatus(slug, userEmail);
      setSuccess('Status updated!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchData();
    } catch (err) {
      console.error('Error toggling status:', err);
      setError('Failed to update status');
    }
  };

  const handleRemoveSupervisor = async (userEmail) => {
    try {
      await supervisorAPI.removeSupervisor(slug, userEmail);
      setSuccess('Supervisor removed successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchData();
    } catch (err) {
      console.error('Error removing supervisor:', err);
      setError('Failed to remove supervisor');
    }
  };

  if (loading || roleLoading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Loading supervisors...</p>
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
        <button className="university-nav-btn active">
          <span className="material-icons-sharp">people</span>
          Supervisors
        </button>
        {isSuperAdmin && (
          <button 
            className="university-nav-btn"
            onClick={() => navigate(`/university/${slug}/admins`)}
          >
            <span className="material-icons-sharp">admin_panel_settings</span>
            Admins
          </button>
        )}
      </div>

      <div className="people-container">
        <div className="people-header">
          <div>
            <h2>Supervisors</h2>
            <p className="people-subtitle">{university?.name}</p>
          </div>
          {canManage && (
            <button className="profile-edit-btn" onClick={handleAddClick}>
              <span className="material-icons-sharp">person_add</span>
              Add Supervisor
            </button>
          )}
        </div>

        {isAdding && (
          <div className="people-add-form">
            <h3>Add New Supervisor</h3>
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
              
              {searchEmail.length >= 2 && searchResults.length === 0 && !selectedUser && !searchLoading && (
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
                onClick={handleAddSupervisor}
                disabled={!selectedUser}
              >
                Add
              </button>
            </div>
          </div>
        )}

        {supervisors.length === 0 && !isAdding ? (
          <div className="people-empty">
            <span className="material-icons-sharp">people_outline</span>
            <p>No supervisors yet</p>
          </div>
        ) : (
          <div className="people-list">
            {supervisors.map(supervisor => (
              <div key={supervisor.user_id} className="people-card">
                <div className="people-card-info">
                  <div className="people-avatar">
                    <span className="material-icons-sharp">person</span>
                  </div>
                  <div>
                    <h4>
                      {supervisor.name || 'Unknown'}
                      <span className="people-role">supervisor</span>
                    </h4>
                    <p className="people-email">{supervisor.email || 'No email'}</p>
                    <div className="university-status">
                      <strong>Status:</strong>
                      {canManage ? (
                        <button 
                          className={`status-toggle-btn ${supervisor.is_active ? 'active' : 'inactive'}`}
                          onClick={() => handleToggleStatus(supervisor.email)}
                          type="button"
                        >
                          <span className="material-icons-sharp">
                            {supervisor.is_active ? 'toggle_on' : 'toggle_off'}
                          </span>
                          {supervisor.is_active ? 'Active' : 'Inactive'}
                        </button>
                      ) : (
                        <span className={`status-badge ${supervisor.is_active ? 'active' : 'inactive'}`}>
                          {supervisor.is_active ? 'Active' : 'Inactive'}
                        </span>
                      )}
                    </div>
                  </div>
                </div>
                {canManage && (
                  <button 
                    className="people-remove-btn"
                    onClick={() => handleRemoveSupervisor(supervisor.email)}
                    title="Remove Supervisor"
                  >
                    <span className="material-icons-sharp">person_remove</span>
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </>
  );
};

export default UniversitySupervisors;