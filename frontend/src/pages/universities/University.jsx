import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import universitiesAPI from '../../api/universities';
import acceleratorsAPI from '../../api/accelerator';
import applicationFormAPI from '../../api/applicationForm';
import universityStudentsAPI from '../../api/universityStudents';
import useRoleCheck from '../../hooks/useRoleCheck';
import ImageRectCropper from '../../components/common/ImageRectCropper';
import '../../styles/pages/universities/university.css';

const University = () => {
  const { slug } = useParams();
  const navigate = useNavigate();
  const [university, setUniversity] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [photoUrl, setPhotoUrl] = useState(null);
  const [logoUrl, setLogoUrl] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [editData, setEditData] = useState({});
  const [saveLoading, setSaveLoading] = useState(false);
  const [showCropper, setShowCropper] = useState(false);
  const [tempImage, setTempImage] = useState(null);
  const [cropperLoading, setCropperLoading] = useState(false);
  const [imageType, setImageType] = useState('photo');

  const [accelerators, setAccelerators] = useState([]);
  const [acceleratorsLoading, setAcceleratorsLoading] = useState(true);
  const [isCreatingAccelerator, setIsCreatingAccelerator] = useState(false);
  const [newAccelerator, setNewAccelerator] = useState({
    name: '',
    description: '',
    is_active: false
  });
  const [editingAccelerator, setEditingAccelerator] = useState(null);
  const [acceleratorEditData, setAcceleratorEditData] = useState({
    name: '',
    description: '',
    is_active: false
  });

  // Состояния для студенческой заявки
  const [studentStatus, setStudentStatus] = useState(null);
  const [showApplicationForm, setShowApplicationForm] = useState(false);
  const [applicationData, setApplicationData] = useState({
    email: '',
    name: '',
    surname: '',
    patronymic: '',
    phone_number: '',
    group: '',
    direction_of_training: ''
  });
  const [applying, setApplying] = useState(false);
  const [profile, setProfile] = useState(null);

  const { isAdmin, isSuperAdmin, isLoading: roleLoading } = useRoleCheck();
  const canEdit = isAdmin || isSuperAdmin;

  useEffect(() => {
    if (slug) {
      fetchUniversity();
      fetchAccelerators();
      fetchStudentStatus();
      fetchProfile();
    }
  }, [slug]);

  useEffect(() => {
    return () => {
      if (photoUrl && photoUrl.startsWith('blob:')) {
        URL.revokeObjectURL(photoUrl);
      }
      if (logoUrl && logoUrl.startsWith('blob:')) {
        URL.revokeObjectURL(logoUrl);
      }
    };
  }, [photoUrl, logoUrl]);

  const fetchUniversity = async () => {
    try {
      setLoading(true);
      const data = await universitiesAPI.getUniversity(slug);
      setUniversity(data);
      setEditData(data);
      
      const [photo, logo] = await Promise.all([
        universitiesAPI.loadUniversityPhotoWithCache(slug),
        universitiesAPI.loadUniversityLogoWithCache(slug)
      ]);
      setPhotoUrl(photo);
      setLogoUrl(logo);
    } catch (err) {
      console.error('Error fetching university:', err);
      setError('University not found');
    } finally {
      setLoading(false);
    }
  };

  const fetchAccelerators = async () => {
    try {
      setAcceleratorsLoading(true);
      const data = await acceleratorsAPI.getAccelerators(slug);
      setAccelerators(data);
    } catch (err) {
      console.error('Error fetching accelerators:', err);
    } finally {
      setAcceleratorsLoading(false);
    }
  };

  const fetchStudentStatus = async () => {
    try {
      const data = await universityStudentsAPI.getUserUniversityStatus(slug);
      setStudentStatus(data);
    } catch (err) {
      console.error('Error fetching student status:', err);
      // Показываем кнопку, если статус не загружен
      setStudentStatus({
        is_attached: false,
        status: null,
        university_slug: null,
        university_name: null
      });
    }
  };

  const fetchProfile = async () => {
    try {
      const { default: usersAPI } = await import('../../api/users');
      const data = await usersAPI.getCurrentUser();
      setProfile(data);
    } catch (err) {
      console.error('Error fetching profile:', err);
    }
  };

  const visibleAccelerators = canEdit 
    ? accelerators 
    : accelerators.filter(acc => acc.is_active);

  const handleEdit = () => {
    setIsEditing(true);
  };

  const handleCancel = () => {
    setIsEditing(false);
    setEditData(university);
    setError(null);
  };

  const handleSave = async () => {
    try {
      setSaveLoading(true);
      setError(null);
      
      const updateData = {
        name: editData.name,
        abbreviation: editData.abbreviation,
        region: editData.region,
        city: editData.city,
        website: editData.website,
        location: editData.location,
        description: editData.description,
        is_active: editData.is_active
      };
      
      const updatedUniversity = await universitiesAPI.updateUniversity(slug, updateData);
      setUniversity(updatedUniversity);
      
      setSuccess('University updated successfully!');
      setTimeout(() => setSuccess(null), 3000);
      
      setIsEditing(false);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save university data');
      console.error('Error saving university:', err);
    } finally {
      setSaveLoading(false);
    }
  };

  const handleInputChange = (field, value) => {
    setEditData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleStatusChange = () => {
    setEditData(prev => ({
      ...prev,
      is_active: !prev.is_active
    }));
  };

  const handlePhotoSelect = async (e, type = 'photo') => {
    if (!isEditing) return;
    
    const file = e.target.files[0];
    if (!file) return;

    try {
      setImageType(type);
      const reader = new FileReader();
      reader.onloadend = () => {
        setTempImage(reader.result);
        setShowCropper(true);
      };
      reader.readAsDataURL(file);
    } catch (err) {
      setError(err.message);
      console.error('Error processing image:', err);
    }
  };

  const handleCropSave = async (croppedImage) => {
    try {
      setCropperLoading(true);
      
      if (imageType === 'photo') {
        await universitiesAPI.uploadUniversityPhoto(slug, croppedImage);
        universitiesAPI.clearCache(slug);
        const newPhotoUrl = await universitiesAPI.loadUniversityPhotoWithCache(slug, true);
        setPhotoUrl(newPhotoUrl);
      } else if (imageType === 'logo') {
        await universitiesAPI.uploadUniversityLogo(slug, croppedImage);
        universitiesAPI.clearCache(slug);
        const newLogoUrl = await universitiesAPI.loadUniversityLogoWithCache(slug, true);
        setLogoUrl(newLogoUrl);
      }
      
      setSuccess(`${imageType === 'photo' ? 'Photo' : 'Logo'} uploaded successfully!`);
      setTimeout(() => setSuccess(null), 3000);
      
      setShowCropper(false);
      setTempImage(null);
    } catch (err) {
      setError(err.response?.data?.detail || `Failed to upload ${imageType}`);
      console.error('Error uploading image:', err);
    } finally {
      setCropperLoading(false);
    }
  };

  const handleCancelCrop = () => {
    setShowCropper(false);
    setTempImage(null);
  };

  const handleCreateAcceleratorClick = () => {
    setIsCreatingAccelerator(true);
    setNewAccelerator({
      name: '',
      description: '',
      is_active: false
    });
  };

  const handleCancelCreateAccelerator = () => {
    setIsCreatingAccelerator(false);
  };

  const handleAcceleratorInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setNewAccelerator(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleCreateAccelerator = async () => {
    try {
      if (!newAccelerator.name.trim()) {
        setError('Accelerator name is required');
        return;
      }

      const data = {
        name: newAccelerator.name.trim(),
        description: newAccelerator.description.trim() || null,
        is_active: newAccelerator.is_active
      };

      const created = await acceleratorsAPI.createAccelerator(slug, data);
      
      setSuccess('Accelerator created successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerators();
      setIsCreatingAccelerator(false);
      setError(null);
    } catch (err) {
      console.error('Error creating accelerator:', err);
      setError(err.response?.data?.detail || 'Failed to create accelerator');
    }
  };

  const handleDeleteAccelerator = async (acceleratorSlug) => {
    if (!window.confirm('Are you sure you want to delete this accelerator?')) return;

    try {
      await acceleratorsAPI.deleteAccelerator(slug, acceleratorSlug);
      setSuccess('Accelerator deleted successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerators();
    } catch (err) {
      console.error('Error deleting accelerator:', err);
      setError('Failed to delete accelerator');
    }
  };

  const handleEditAcceleratorClick = (accelerator, e) => {
    e.stopPropagation();
    setEditingAccelerator(accelerator.slug);
    setAcceleratorEditData({
      name: accelerator.name,
      description: accelerator.description || '',
      is_active: accelerator.is_active
    });
  };

  const handleCancelEditAccelerator = () => {
    setEditingAccelerator(null);
  };

  const handleAcceleratorEditInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setAcceleratorEditData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleUpdateAccelerator = async () => {
    try {
      if (!acceleratorEditData.name.trim()) {
        setError('Accelerator name is required');
        return;
      }

      await acceleratorsAPI.updateAccelerator(slug, editingAccelerator, {
        name: acceleratorEditData.name.trim(),
        description: acceleratorEditData.description.trim() || null,
        is_active: acceleratorEditData.is_active
      });

      setSuccess('Accelerator updated successfully!');
      setTimeout(() => setSuccess(null), 3000);
      await fetchAccelerators();
      setEditingAccelerator(null);
      setError(null);
    } catch (err) {
      console.error('Error updating accelerator:', err);
      setError(err.response?.data?.detail || 'Failed to update accelerator');
    }
  };

  const handleAcceleratorClick = (accelerator) => {
    if (editingAccelerator) return;
    
    if (canEdit) {
      navigate(`/university/${slug}/accelerator/${accelerator.slug}/application`);
    } else {
      navigate(`/university/${slug}/accelerator/${accelerator.slug}/apply`);
    }
  };

  // Обработчики для студенческой заявки
  const handleApplyClick = () => {
    // Заполняем форму данными из профиля
    setApplicationData({
      email: profile?.email || '',
      name: profile?.name || '',
      surname: profile?.surname || '',
      patronymic: profile?.patronymic || '',
      phone_number: profile?.phone_number || '',
      group: profile?.group || '',
      direction_of_training: profile?.direction_of_training || ''
    });
    setShowApplicationForm(true);
  };

  const handleApplicationInputChange = (e) => {
    const { name, value } = e.target;
    setApplicationData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmitApplication = async () => {
    try {
      setApplying(true);
      await universityStudentsAPI.applyToUniversity(slug, applicationData);
      setShowApplicationForm(false);
      await fetchStudentStatus();
      setSuccess('Заявка успешно подана! Ожидайте одобрения супервайзера.');
      setTimeout(() => setSuccess(null), 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Ошибка при подаче заявки');
    } finally {
      setApplying(false);
    }
  };

  if (loading || roleLoading) {
    return (
      <div className="profile-loading">
        <div className="loading-spinner"></div>
        <p>Loading university...</p>
      </div>
    );
  }

  if (error && !university) {
    return (
      <div className="profile-error-message">
        <span className="material-icons-sharp">error</span>
        <p>{error || 'University not found'}</p>
        <button onClick={() => navigate('/universities')} className="close-error">
          <span className="material-icons-sharp">arrow_back</span>
          Back to Universities
        </button>
      </div>
    );
  }

  if (!university) {
    return (
      <div className="profile-error-message">
        <span className="material-icons-sharp">error</span>
        <p>University not found</p>
        <button onClick={() => navigate('/universities')} className="close-error">
          <span className="material-icons-sharp">arrow_back</span>
          Back to Universities
        </button>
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
          <p>{error}</p>
          <button onClick={() => setError(null)} className="close-error">
            <span className="material-icons-sharp">close</span>
          </button>
        </div>
      )}

      <div className="university-nav">
        <button className="university-nav-btn active">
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

      {/* Студенческий статус */}
      <div className="university-student-status">
        {!studentStatus ? (
          <div className="student-status-loading">
            <span className="material-icons-sharp">hourglass_empty</span>
            <span>Загрузка статуса...</span>
          </div>
        ) : (
          <>
            {!studentStatus.is_attached && !studentStatus.status && (
              <div className="student-status-not-attached">
                <button className="profile-edit-btn" onClick={handleApplyClick}>
                  <span className="material-icons-sharp">person_add</span>
                  Подать заявку на прикрепление
                </button>
              </div>
            )}
            
            {studentStatus.status === 'pending' && (
              <div className="student-status-pending">
                <span className="material-icons-sharp">hourglass_empty</span>
                <span>Заявка на рассмотрении</span>
              </div>
            )}
            
            {studentStatus.status === 'rejected' && (
              <div className="student-status-rejected">
                <span className="material-icons-sharp">cancel</span>
                <span>Заявка отклонена</span>
              </div>
            )}
            
            {studentStatus.is_attached && (
              <div className="student-status-attached">
                <span className="material-icons-sharp">check_circle</span>
                <span>Вы прикреплены к университету</span>
              </div>
            )}
          </>
        )}
      </div>

      {/* Модальное окно подачи заявки */}
      {showApplicationForm && (
        <div className="modal-overlay" onClick={() => setShowApplicationForm(false)}>
          <div className="modal-content application-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Подать заявку на прикрепление</h3>
              <button className="modal-close" onClick={() => setShowApplicationForm(false)}>
                <span className="material-icons-sharp">close</span>
              </button>
            </div>
            <div className="modal-body">
              <div className="application-form">
                <div className="form-group">
                  <label>Email *</label>
                  <input
                    type="email"
                    name="email"
                    value={applicationData.email}
                    onChange={handleApplicationInputChange}
                    className="form-input"
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Имя *</label>
                  <input
                    type="text"
                    name="name"
                    value={applicationData.name}
                    onChange={handleApplicationInputChange}
                    className="form-input"
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Фамилия *</label>
                  <input
                    type="text"
                    name="surname"
                    value={applicationData.surname}
                    onChange={handleApplicationInputChange}
                    className="form-input"
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Отчество</label>
                  <input
                    type="text"
                    name="patronymic"
                    value={applicationData.patronymic}
                    onChange={handleApplicationInputChange}
                    className="form-input"
                  />
                </div>
                <div className="form-group">
                  <label>Телефон *</label>
                  <input
                    type="tel"
                    name="phone_number"
                    value={applicationData.phone_number}
                    onChange={handleApplicationInputChange}
                    className="form-input"
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Группа *</label>
                  <input
                    type="text"
                    name="group"
                    value={applicationData.group}
                    onChange={handleApplicationInputChange}
                    className="form-input"
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Направление подготовки *</label>
                  <input
                    type="text"
                    name="direction_of_training"
                    value={applicationData.direction_of_training}
                    onChange={handleApplicationInputChange}
                    className="form-input"
                    required
                  />
                </div>
              </div>
            </div>
            <div className="modal-actions">
              <button className="profile-cancel-btn" onClick={() => setShowApplicationForm(false)}>
                Отмена
              </button>
              <button 
                className="profile-save-btn" 
                onClick={handleSubmitApplication}
                disabled={applying}
              >
                {applying ? 'Отправка...' : 'Отправить заявку'}
              </button>
            </div>
          </div>
        </div>
      )}

      {canEdit && !isEditing && (
        <div className="university-admin-controls">
          <button className="profile-edit-btn" onClick={handleEdit}>
            <span className="material-icons-sharp">edit</span>
            Edit
          </button>
        </div>
      )}

      {canEdit && isEditing && (
        <div className="university-admin-controls">
          <button className="profile-save-btn" onClick={handleSave} disabled={saveLoading}>
            <span className="material-icons-sharp">save</span>
            {saveLoading ? 'Saving...' : 'Save'}
          </button>
          <button className="profile-cancel-btn" onClick={handleCancel} disabled={saveLoading}>
            <span className="material-icons-sharp">close</span>
            Cancel
          </button>
        </div>
      )}

      <div className="university-photo">
        {isEditing ? (
          <label htmlFor="university-photo-upload" className="university-image-upload-label">
            {photoUrl ? (
              <div className="university-photo-wrapper">
                <img 
                  src={photoUrl} 
                  alt={editData.name}
                  onError={(e) => {
                    e.target.style.display = 'none';
                    if (e.target.nextSibling) {
                      e.target.nextSibling.style.display = 'flex';
                    }
                  }}
                />
                <span className="university-photo-change-overlay">
                  <span className="material-icons-sharp">edit</span>
                </span>
              </div>
            ) : (
              <div className="university-photo-upload-wrapper">
                <div className="university-photo-upload-placeholder">
                  <div className="university-icon-wrapper building-icon">
                    <span className="material-icons-sharp">school</span>
                  </div>
                  <div className="university-icon-wrapper edit-icon">
                    <span className="material-icons-sharp">add_a_photo</span>
                  </div>
                </div>
              </div>
            )}
          </label>
        ) : (
          <>
            {photoUrl ? (
              <img 
                src={photoUrl} 
                alt={university.name}
                onError={(e) => {
                  e.target.style.display = 'none';
                  if (e.target.nextSibling) {
                    e.target.nextSibling.style.display = 'flex';
                  }
                }}
              />
            ) : null}
            <div className="university-image-placeholder" style={{ display: photoUrl ? 'none' : 'flex' }}>
              <span className="material-icons-sharp">school</span>
            </div>
          </>
        )}
        
        {isEditing && (
          <input
            id="university-photo-upload"
            type="file"
            accept="image/*"
            onChange={(e) => handlePhotoSelect(e, 'photo')}
            style={{ display: 'none' }}
          />
        )}

        <div className="university-logo-overlay">
          {isEditing ? (
            <label htmlFor="university-logo-upload" className="university-logo-upload-label">
              {logoUrl ? (
                <div className="university-logo-wrapper">
                  <img 
                    src={logoUrl} 
                    alt={`${editData.name} logo`}
                    onError={(e) => {
                      e.target.style.display = 'none';
                      if (e.target.nextSibling) {
                        e.target.nextSibling.style.display = 'flex';
                      }
                    }}
                  />
                  <span className="university-logo-change-overlay">
                    <span className="material-icons-sharp">edit</span>
                  </span>
                </div>
              ) : (
                <div className="university-logo-placeholder-small">
                  <span className="material-icons-sharp">account_balance</span>
                  <span className="university-logo-add-icon">
                    <span className="material-icons-sharp">add</span>
                  </span>
                </div>
              )}
            </label>
          ) : (
            <>
              {logoUrl ? (
                <img 
                  src={logoUrl} 
                  alt={`${university.name} logo`}
                  onError={(e) => {
                    e.target.style.display = 'none';
                    if (e.target.nextSibling) {
                      e.target.nextSibling.style.display = 'flex';
                    }
                  }}
                />
              ) : (
                <div className="university-logo-placeholder-small">
                  <span className="material-icons-sharp">account_balance</span>
                </div>
              )}
            </>
          )}
          
          {isEditing && (
            <input
              id="university-logo-upload"
              type="file"
              accept="image/*"
              onChange={(e) => handlePhotoSelect(e, 'logo')}
              style={{ display: 'none' }}
            />
          )}
        </div>
      </div>
      
      <div className="university-container">
        {isEditing ? (
          <input
            type="text"
            value={editData.name || ''}
            onChange={(e) => handleInputChange('name', e.target.value)}
            className="university-edit-input"
            placeholder="University Name"
          />
        ) : (
          <h2>{university.name}</h2>
        )}
        
        <div className="university-info-row">
          <span className="material-icons-sharp">badge</span>
          <strong>Slug:</strong>
          <span>{university.slug}</span>
        </div>

        {university.abbreviation && (
          <div className="university-info-row">
            <span className="material-icons-sharp">short_text</span>
            <strong>Abbreviation:</strong>
            {isEditing ? (
              <input
                type="text"
                value={editData.abbreviation || ''}
                onChange={(e) => handleInputChange('abbreviation', e.target.value)}
                className="university-edit-input-inline"
                placeholder="Abbreviation"
              />
            ) : (
              <span>{university.abbreviation}</span>
            )}
          </div>
        )}
        
        <div className="university-info-row">
          <span className="material-icons-sharp">location_on</span>
          <strong>Region:</strong>
          {isEditing ? (
            <input
              type="text"
              value={editData.region || ''}
              onChange={(e) => handleInputChange('region', e.target.value)}
              className="university-edit-input-inline"
              placeholder="Region"
            />
          ) : (
            <span>{university.region}</span>
          )}
        </div>

        <div className="university-info-row">
          <span className="material-icons-sharp">location_city</span>
          <strong>City:</strong>
          {isEditing ? (
            <input
              type="text"
              value={editData.city || ''}
              onChange={(e) => handleInputChange('city', e.target.value)}
              className="university-edit-input-inline"
              placeholder="City"
            />
          ) : (
            <span>{university.city || <span className="text-muted">Not specified</span>}</span>
          )}
        </div>
        
        <div className="university-info-row">
          <span className="material-icons-sharp">language</span>
          <strong>Website:</strong>
          {isEditing ? (
            <input
              type="url"
              value={editData.website || ''}
              onChange={(e) => handleInputChange('website', e.target.value)}
              className="university-edit-input-inline"
              placeholder="https://example.com"
            />
          ) : (
            university.website ? (
              <a href={university.website} target="_blank" rel="noopener noreferrer">
                {university.website}
              </a>
            ) : (
              <span className="text-muted">Not specified</span>
            )
          )}
        </div>
        
        <div className="university-info-row">
          <span className="material-icons-sharp">place</span>
          <strong>Location:</strong>
          {isEditing ? (
            <input
              type="text"
              value={editData.location || ''}
              onChange={(e) => handleInputChange('location', e.target.value)}
              className="university-edit-input-inline"
              placeholder="Address"
            />
          ) : (
            <span>{university.location || <span className="text-muted">Not specified</span>}</span>
          )}
        </div>
        
        <div className="university-description">
          <strong>Description:</strong>
          {isEditing ? (
            <textarea
              value={editData.description || ''}
              onChange={(e) => handleInputChange('description', e.target.value)}
              className="university-edit-textarea"
              placeholder="Description"
              rows="6"
            />
          ) : (
            university.description ? (
              university.description.split('\n').map((paragraph, index) => (
                <p key={index}>{paragraph}</p>
              ))
            ) : (
              <p className="text-muted">No description</p>
            )
          )}
        </div>
        
        <div className="university-status">
          <strong>Status:</strong>
          {isEditing ? (
            <button 
              className={`status-toggle-btn ${editData.is_active ? 'active' : 'inactive'}`}
              onClick={handleStatusChange}
              type="button"
            >
              <span className="material-icons-sharp">
                {editData.is_active ? 'toggle_on' : 'toggle_off'}
              </span>
              {editData.is_active ? 'Active' : 'Inactive'}
            </button>
          ) : (
            <span className={`status-badge ${university.is_active ? 'active' : 'inactive'}`}>
              {university.is_active ? 'Active' : 'Inactive'}
            </span>
          )}
        </div>
      </div>

      <div className="accelerator-section">
        <div className="accelerator-header">
          <h2>Accelerators</h2>
          {canEdit && (
            <button className="profile-edit-btn" onClick={handleCreateAcceleratorClick}>
              <span className="material-icons-sharp">add</span>
              Add Accelerator
            </button>
          )}
        </div>

        {isCreatingAccelerator && (
          <div className="accelerator-create-form">
            <h3>Create New Accelerator</h3>
            <input
              type="text"
              name="name"
              placeholder="Accelerator Name *"
              value={newAccelerator.name}
              onChange={handleAcceleratorInputChange}
              className="university-edit-input"
            />
            <textarea
              name="description"
              placeholder="Description"
              value={newAccelerator.description}
              onChange={handleAcceleratorInputChange}
              className="university-edit-textarea"
              rows="3"
            />
            <div className="university-status">
              <strong>Status:</strong>
              <button 
                className={`status-toggle-btn ${newAccelerator.is_active ? 'active' : 'inactive'}`}
                onClick={() => setNewAccelerator(prev => ({
                  ...prev,
                  is_active: !prev.is_active
                }))}
                type="button"
              >
                <span className="material-icons-sharp">
                  {newAccelerator.is_active ? 'toggle_on' : 'toggle_off'}
                </span>
                {newAccelerator.is_active ? 'Active' : 'Inactive'}
              </button>
            </div>
            <div className="accelerator-form-actions">
              <button className="profile-cancel-btn" onClick={handleCancelCreateAccelerator}>
                Cancel
              </button>
              <button className="profile-save-btn" onClick={handleCreateAccelerator}>
                Create
              </button>
            </div>
          </div>
        )}

        {acceleratorsLoading ? (
          <div className="profile-loading">
            <div className="loading-spinner"></div>
            <p>Loading accelerators...</p>
          </div>
        ) : visibleAccelerators.length === 0 && !isCreatingAccelerator ? (
          <div className="accelerator-empty">
            <span className="material-icons-sharp">rocket_launch</span>
            <p>{canEdit ? 'No accelerators yet' : 'No active accelerators available'}</p>
          </div>
        ) : (
          <div className="accelerator-list">
            {(canEdit ? accelerators : visibleAccelerators).map(accelerator => (
              editingAccelerator === accelerator.slug ? (
                <div key={accelerator.slug} className="accelerator-card-item edit-mode">
                  <div className="accelerator-edit-form">
                    <h3>Edit Accelerator</h3>
                    <input
                      type="text"
                      name="name"
                      placeholder="Accelerator Name *"
                      value={acceleratorEditData.name}
                      onChange={handleAcceleratorEditInputChange}
                      className="university-edit-input"
                    />
                    <textarea
                      name="description"
                      placeholder="Description"
                      value={acceleratorEditData.description}
                      onChange={handleAcceleratorEditInputChange}
                      className="university-edit-textarea"
                      rows="3"
                    />
                    <div className="university-status">
                      <strong>Status:</strong>
                      <button 
                        className={`status-toggle-btn ${acceleratorEditData.is_active ? 'active' : 'inactive'}`}
                        onClick={() => setAcceleratorEditData(prev => ({
                          ...prev,
                          is_active: !prev.is_active
                        }))}
                        type="button"
                      >
                        <span className="material-icons-sharp">
                          {acceleratorEditData.is_active ? 'toggle_on' : 'toggle_off'}
                        </span>
                        {acceleratorEditData.is_active ? 'Active' : 'Inactive'}
                      </button>
                    </div>
                    <div className="accelerator-form-actions">
                      <button className="profile-cancel-btn" onClick={handleCancelEditAccelerator}>
                        Cancel
                      </button>
                      <button className="profile-save-btn" onClick={handleUpdateAccelerator}>
                        Save
                      </button>
                    </div>
                  </div>
                </div>
              ) : (
                <div 
                  key={accelerator.slug} 
                  className={`accelerator-card-item ${!accelerator.is_active && canEdit ? 'inactive-accelerator' : ''}`}
                  onClick={() => handleAcceleratorClick(accelerator)}
                  style={{ cursor: 'pointer' }}
                >
                  <div className="accelerator-card-header">
                    <div className="accelerator-card-info">
                      <h3>{accelerator.name}</h3>
                      <div className="accelerator-card-meta">
                        {canEdit && (
                          <span className={`status-badge ${accelerator.is_active ? 'active' : 'inactive'}`}>
                            {accelerator.is_active ? 'Active' : 'Inactive'}
                          </span>
                        )}
                        <span className="accelerator-stages-count">
                          {accelerator.stages_count} stages
                        </span>
                      </div>
                    </div>
                    <div className="accelerator-card-actions" onClick={(e) => e.stopPropagation()}>
                      {canEdit && (
                        <>
                          <button 
                            className="accelerator-edit-btn"
                            onClick={(e) => handleEditAcceleratorClick(accelerator, e)}
                            title="Edit Accelerator"
                          >
                            <span className="material-icons-sharp">edit</span>
                          </button>
                          <button 
                            className="accelerator-delete-btn"
                            onClick={(e) => {
                              e.stopPropagation();
                              handleDeleteAccelerator(accelerator.slug);
                            }}
                            title="Delete Accelerator"
                          >
                            <span className="material-icons-sharp">delete</span>
                          </button>
                        </>
                      )}
                      <span className="material-icons-sharp">chevron_right</span>
                    </div>
                  </div>
                  {accelerator.description && (
                    <div className="accelerator-card-body">
                      <p className="accelerator-description-text">{accelerator.description}</p>
                    </div>
                  )}
                </div>
              )
            ))}
          </div>
        )}
      </div>

      {showCropper && tempImage && (
        <ImageRectCropper
          image={tempImage}
          onSave={handleCropSave}
          onCancel={handleCancelCrop}
          aspect={imageType === 'logo' ? 1 : 16/9}
          cropShape={imageType === 'logo' ? 'round' : 'rect'}
          loading={cropperLoading}
        />
      )}
    </>
  );
};

export default University;