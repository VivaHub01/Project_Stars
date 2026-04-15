import { useState, useEffect, useCallback } from 'react';
import ImageRoundCropper from '../../components/common/ImageRoundCropper';
import usersAPI from '../../api/users';
import '../../styles/pages/users/Profile.css';

const Profile = () => {
  const [profile, setProfile] = useState({
    name: '',
    surname: '',
    patronymic: '',
    phone_number: '',
    email: ''
  });
  const [imagePreview, setImagePreview] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    surname: '',
    patronymic: '',
    phone_number: ''
  });
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [loading, setLoading] = useState(true);
  
  const [showCropper, setShowCropper] = useState(false);
  const [tempImage, setTempImage] = useState(null);
  const [cropperLoading, setCropperLoading] = useState(false);

  const loadUserPhoto = useCallback(async (forceReload = false) => {
    try {
      const photoUrl = await usersAPI.loadUserPhotoWithCache('me', forceReload);
      setImagePreview(photoUrl);
    } catch (error) {
      setImagePreview(null);
    }
  }, []);

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        setLoading(true);
        const profileData = await usersAPI.getCurrentUser();
        
        setProfile(profileData);
        setFormData({
          name: profileData.name || '',
          surname: profileData.surname || '',
          patronymic: profileData.patronymic || '',
          phone_number: profileData.phone_number || ''
        });

        await loadUserPhoto();
        
      } catch (err) {
        setError(err.response?.data?.detail || 'Failed to load profile');
        console.error('Error loading profile:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
    
    return () => {
      usersAPI.clearPhotoCache('me');
    };
  }, [loadUserPhoto]);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    if (error) setError(null);
  };

  const handleSave = async () => {
    try {
      setLoading(true);
      const updatedProfile = await usersAPI.updateCurrentUserProfile(formData);
      setProfile(updatedProfile);
      setIsEditing(false);
      setSuccess('Profile updated successfully!');
      
      window.dispatchEvent(new CustomEvent('profile-updated'));
      
      setTimeout(() => setSuccess(null), 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update profile');
      console.error('Error updating profile:', err);
    } finally {
      setLoading(false);
    }
  };

  const handlePhotoSelect = async (e) => {
    if (!isEditing) return; // Изменение фото только в режиме редактирования
    
    const file = e.target.files[0];
    if (!file) return;

    try {
      const dataUrl = await usersAPI.processAndUploadPhoto(file);
      setTempImage(dataUrl);
      setShowCropper(true);
    } catch (err) {
      setError(err.message);
      console.error('Error processing photo:', err);
    }
  };

  const handleCropSave = async (croppedImage) => {
    try {
      setCropperLoading(true);
      
      await usersAPI.updateCurrentUserPhoto(croppedImage);
      
      usersAPI.clearPhotoCache('me');
      await loadUserPhoto(true);
      
      window.dispatchEvent(new CustomEvent('profile-photo-updated'));
      
      setSuccess('Photo uploaded successfully!');
      setTimeout(() => setSuccess(null), 3000);
      
      setShowCropper(false);
      setTempImage(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload photo');
      console.error('Error uploading photo:', err);
    } finally {
      setCropperLoading(false);
    }
  };

  const handleCancelCrop = () => {
    setShowCropper(false);
    setTempImage(null);
  };

  const handlePhotoDelete = async () => {
    if (!isEditing) return; // Удаление фото только в режиме редактирования
    
    if (!window.confirm('Are you sure you want to delete your profile photo?')) {
      return;
    }

    try {
      setLoading(true);
      await usersAPI.deleteCurrentUserPhoto();
      
      usersAPI.clearPhotoCache('me');
      await loadUserPhoto(true);
      
      window.dispatchEvent(new CustomEvent('profile-photo-updated'));
      
      setSuccess('Photo deleted successfully!');
      setTimeout(() => setSuccess(null), 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete photo');
      console.error('Error deleting photo:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading && !profile.name) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Loading profile...</p>
      </div>
    );
  }

  return (
    <>
      <div className="profile-container">
        <div className="profile-header">
          <h2>My Profile</h2>
          {!isEditing ? (
            <button 
              className="profile-edit-btn" 
              onClick={() => setIsEditing(true)}
              disabled={loading}
            >
              <span className="material-icons-sharp">edit</span>
              Edit Profile
            </button>
          ) : (
            <div className="edit-actions">
              <button 
                className="profile-save-btn" 
                onClick={handleSave}
                disabled={loading}
              >
                {loading ? 'Saving...' : 'Save'}
              </button>
              <button 
                className="profile-cancel-btn" 
                onClick={() => {
                  setIsEditing(false);
                  setFormData({
                    name: profile.name || '',
                    surname: profile.surname || '',
                    patronymic: profile.patronymic || '',
                    phone_number: profile.phone_number || ''
                  });
                  setError(null);
                }}
                disabled={loading}
              >
                Cancel
              </button>
            </div>
          )}
        </div>

        {error && (
          <div className="profile-error-message">
            <span className="material-icons-sharp">error</span>
            <p>{error}</p>
            <button onClick={() => setError(null)} className="close-error">
              <span className="material-icons-sharp">close</span>
            </button>
          </div>
        )}

        {success && (
          <div className="profile-success-message">
            <span className="material-icons-sharp">check_circle</span>
            <p>{success}</p>
          </div>
        )}

        <div className="profile-content">
          <div className="profile-photo-section">
            <div className="photo-upload-container">
              {imagePreview ? (
                <>
                  <div className="profile-photo-wrapper">
                    <img 
                      src={imagePreview} 
                      alt="Profile" 
                      className="profile-user-photo"
                    />
                    {isEditing && (
                      <label className="photo-change-overlay">
                        <span className="material-icons-sharp">edit</span>
                        <input
                          type="file"
                          accept="image/*"
                          onChange={handlePhotoSelect}
                          hidden
                          disabled={loading}
                        />
                      </label>
                    )}
                  </div>
                  {isEditing && (
                    <button 
                      className="delete-photo-btn" 
                      onClick={handlePhotoDelete}
                      disabled={loading}
                    >
                      <span className="material-icons-sharp">delete</span>
                      Delete Photo
                    </button>
                  )}
                </>
              ) : (
                <label className={`photo-upload-wrapper ${!isEditing ? 'disabled' : ''}`}>
                  <div className="photo-upload-placeholder">
                    <div className="icon-wrapper person-icon">
                      <span className="material-icons-sharp">person</span>
                    </div>
                    <div className="icon-wrapper edit-icon">
                      <span className="material-icons-sharp">edit</span>
                    </div>
                  </div>
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handlePhotoSelect}
                    hidden
                    disabled={loading || !isEditing}
                  />
                </label>
              )}
            </div>
          </div>

          <div className="profile-details">
            {isEditing ? (
              <form className="profile-form" onSubmit={(e) => e.preventDefault()}>
                <div className="form-group">
                  <label>Email:</label>
                  <input
                    type="email"
                    value={profile.email || ''}
                    disabled
                    className="disabled-input"
                  />
                  <small>Email cannot be changed</small>
                </div>
                <div className="form-group">
                  <label>Name:</label>
                  <input
                    type="text"
                    name="name"
                    value={formData.name}
                    onChange={handleInputChange}
                    placeholder="Enter your name"
                    disabled={loading}
                  />
                </div>
                <div className="form-group">
                  <label>Surname:</label>
                  <input
                    type="text"
                    name="surname"
                    value={formData.surname}
                    onChange={handleInputChange}
                    placeholder="Enter your surname"
                    disabled={loading}
                  />
                </div>
                <div className="form-group">
                  <label>Patronymic:</label>
                  <input
                    type="text"
                    name="patronymic"
                    value={formData.patronymic}
                    onChange={handleInputChange}
                    placeholder="Enter your patronymic"
                    disabled={loading}
                  />
                </div>
                <div className="form-group">
                  <label>Phone Number:</label>
                  <input
                    type="tel"
                    name="phone_number"
                    value={formData.phone_number}
                    onChange={handleInputChange}
                    placeholder="+1234567890"
                    disabled={loading}
                  />
                </div>
              </form>
            ) : (
              <div className="profile-info">
                <div className="info-item">
                  <span className="info-label">Email:</span>
                  <span className="info-value">{profile.email || 'Not specified'}</span>
                </div>
                <div className="info-item">
                  <span className="info-label">Name:</span>
                  <span className="info-value">{profile.name || 'Not specified'}</span>
                </div>
                <div className="info-item">
                  <span className="info-label">Surname:</span>
                  <span className="info-value">{profile.surname || 'Not specified'}</span>
                </div>
                <div className="info-item">
                  <span className="info-label">Patronymic:</span>
                  <span className="info-value">{profile.patronymic || 'Not specified'}</span>
                </div>
                <div className="info-item">
                  <span className="info-label">Phone Number:</span>
                  <span className="info-value">{profile.phone_number || 'Not specified'}</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {showCropper && tempImage && (
        <ImageRoundCropper
          image={tempImage}
          onSave={handleCropSave}
          onCancel={handleCancelCrop}
          aspect={1}
          cropShape="round"
          loading={cropperLoading}
        />
      )}
    </>
  );
};

export default Profile;